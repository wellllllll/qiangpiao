"""
京东抢票/抢购脚本核心逻辑
支持安卓 Termux 环境运行
"""

import requests
import time
import datetime
import sys
import json
from typing import Optional, Dict

import config


class JDQiangPiao:
    def __init__(self):
        self.session = requests.Session()
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Linux; Android 13; SM-G998U Build/TP1A.220624.014; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/108.0.5359.128 Mobile Safari/537.36 JDAPP-Android/10.1.0",
            "Referer": "https://item.jd.com/",
            "Cookie": self._format_cookie(config.COOKIE),
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }
        self.session.headers.update(self.headers)
        self.item_id = config.ITEM_ID
        self.start_time = config.START_TIME
        self.interval = config.INTERVAL
        self.max_retries = config.MAX_RETRIES
        self.bark_key = config.BARK_KEY
        self.address_id = config.ADDRESS_ID
        self.mode = config.MODE

    def _format_cookie(self, cookie_str: str) -> str:
        """格式化Cookie"""
        return cookie_str.strip().replace('\n', ' ').replace('\r', '')

    def _notify(self, title: str, body: str):
        """发送通知"""
        if not self.bark_key:
            return
        try:
            url = f"https://api.day.app/{self.bark_key}/{title}/{body}"
            requests.get(url, timeout=5)
        except Exception as e:
            print(f"通知发送失败: {e}")

    def get_item_info(self) -> Optional[Dict]:
        """获取商品信息"""
        url = f"https://c0.3.cn/stock?skuId={self.item_id}&area=1_72_2799_0&buyNum=1&ch=1&callback=jQuery"
        try:
            resp = self.session.get(url, timeout=10)
            if resp.status_code == 200:
                # 提取JSON部分
                text = resp.text
                start = text.find('(')
                end = text.rfind(')')
                if start >= 0 and end >= 0:
                    json_str = text[start+1:end]
                    data = json.loads(json_str)
                    return data
            return None
        except Exception as e:
            print(f"获取商品信息失败: {e}")
            return None

    def check_stock(self) -> bool:
        """检查商品是否有货"""
        data = self.get_item_info()
        if not data:
            return False

        try:
            stock_info = data.get('stock', {})
            sku_state = stock_info.get('skuState', 0)
            stock_state = stock_info.get('stockState', 0)

            # skuState = 1 表示商品有效
            # stockState = 1 表示有货
            if sku_state == 1 and stock_state == 1:
                return True
            else:
                return False
        except Exception as e:
            print(f"解析库存信息失败: {e}")
            return False

    def add_cart(self) -> bool:
        """添加到购物车"""
        url = "https://cart.jd.com/cart/addItem.action"
        params = {
            "sku": self.item_id,
            "number": 1,
            "r": time.time()
        }
        try:
            resp = self.session.get(url, params=params, timeout=10)
            if resp.status_code == 200:
                result = resp.json()
                if result.get('success', False):
                    print("✓ 添加购物车成功")
                    return True
                else:
                    print(f"✗ 添加购物车失败: {result.get('message', '未知错误')}")
                    return False
            return False
        except Exception as e:
            print(f"添加购物车异常: {e}")
            return False

    def submit_order(self) -> bool:
        """提交订单"""
        print("尝试提交订单...")
        # 第一步: 获取订单信息
        url = "https://trade.jd.com/shopping/order/getOrderInfo.action"
        params = {
            "rid": int(time.time() * 1000),
            "from": "cart"
        }
        try:
            resp = self.session.get(url, params=params, timeout=10)
            if "提交订单" not in resp.text:
                print("获取订单信息失败，可能需要更新Cookie")
                return False

            # 第二步: 提交订单
            submit_url = "https://trade.jd.com/shopping/order/submitOrder.action"
            data = {
                "overseaBuyFlag": "false",
                "paymentType": "onlinePay",
                "antiFake": "",
                "from": "cart",
            }
            if self.address_id:
                data["addressId"] = self.address_id

            submit_resp = self.session.post(submit_url, data=data, timeout=15)
            result = submit_resp.json() if submit_resp.content else {}

            if result.get('success', False) or 'success' in submit_resp.text:
                msg = f"🎉 抢购成功! 商品ID: {self.item_id}"
                print("\n" + "="*50)
                print(msg)
                print("="*50 + "\n")
                self._notify("京东抢购成功", f"商品 {self.item_id} 已下单，请尽快付款!")
                return True
            else:
                error_msg = result.get('message', '未知错误')
                print(f"✗ 提交订单失败: {error_msg}")
                return False

        except Exception as e:
            print(f"提交订单异常: {e}")
            return False

    def wait_until_start_time(self):
        """等待到开始时间"""
        if not self.start_time or self.mode == 1:
            return

        start_dt = datetime.datetime.strptime(self.start_time, "%Y-%m-%d %H:%M:%S")
        now = datetime.datetime.now()

        if now < start_dt:
            delta = (start_dt - now).total_seconds()
            print(f"距离抢购开始还有 {delta:.0f} 秒，等待中...")

            while datetime.datetime.now() < start_dt:
                # 最后10秒开始频繁检查时间
                remaining = (start_dt - datetime.datetime.now()).total_seconds()
                if remaining > 10:
                    time.sleep(1)
                else:
                    time.sleep(0.1)

            print("⏰ 抢购时间到! 开始抢购...")

    def run(self):
        """运行抢票流程"""
        print("="*50)
        print("京东抢购脚本启动")
        print(f"商品ID: {self.item_id}")
        print(f"抢购模式: {'有货就抢' if self.mode == 1 else '定时抢购'}")
        if self.start_time:
            print(f"开始时间: {self.start_time}")
        print("="*50 + "\n")

        # 检查Cookie是否配置
        if not self.headers['Cookie'] or self.headers['Cookie'] == '# 在这里粘贴你的 Cookie':
            print("❌ 请先在 config.py 中配置你的 Cookie!")
            print("获取方法: 浏览器登录京东 -> F12 -> Network -> 任意请求 -> 复制 Cookie")
            sys.exit(1)

        # 等待到开始时间
        self.wait_until_start_time()

        # 开始抢购循环
        retry_count = 0
        success = False

        while retry_count < self.max_retries and not success:
            retry_count += 1

            print(f"\r[{retry_count}/{self.max_retries}] 检查库存中...", end="", flush=True)

            if self.check_stock():
                print(f"\n✓ 商品 {self.item_id} 有货了!")
                self._notify("京东抢购通知", f"商品 {self.item_id} 已有货，开始下单...")

                # 尝试下单
                success = self.submit_order()
                if success:
                    break

            time.sleep(self.interval)

        if not success:
            print(f"\n⏹ 已达到最大重试次数 {self.max_retries}，抢购结束")
            self._notify("京东抢购结束", f"重试 {retry_count} 次，抢购失败")
        else:
            print("\n✅ 抢购流程结束，恭喜下单成功!")


def main():
    qiangpiao = JDQiangPiao()
    qiangpiao.run()


if __name__ == "__main__":
    main()
