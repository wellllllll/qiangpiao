# 京东抢购脚本 (安卓可运行)

这是一个使用 Python 编写的京东抢购脚本，可以在安卓手机的 [Termux](https://termux.com/) 环境下直接运行，不需要电脑。

## 功能特性

- 支持定时抢购
- 支持有货自动下单
- 支持手机安卓本地运行
- 支持Bark推送通知

## 安卓安装步骤

### 1. 安装 Termux

1. 从 [F-Droid](https://f-droid.org/packages/com.termux/) 下载安装 Termux
2. 打开 Termux，执行以下命令更新包：
```bash
pkg update && pkg upgrade -y
```

### 2. 安装 Python 和 Git

```bash
pkg install python git -y
```

### 3. 克隆本项目

```bash
git clone https://github.com/你的用户名/qiangpiao.git
cd qiangpiao
```

### 4. 安装依赖

```bash
pip install requests
```

## 配置说明

编辑 `config.py` 文件配置你的参数：

```bash
nano config.py
```

需要修改的配置：

| 配置项 | 说明 | 示例 |
|--------|------|------|
| `ITEM_ID` | 商品ID，从商品页URL获取 | `100012043978` |
| `START_TIME` | 抢购开始时间 | `"2026-04-19 10:00:00"` |
| `COOKIE` | 登录后的Cookie，从浏览器复制 | 见下文获取方法 |
| `ADDRESS_ID` | 收货地址ID (可选) | `123456789` |
| `MODE` | `1`=有货就抢, `2`=定时抢购 | `2` |
| `INTERVAL` | 请求间隔 (秒) | `1` |
| `BARK_KEY` | Bark通知密钥 (可选) | 留空不启用 |

## 获取 Cookie

1. 在电脑/手机浏览器打开 [京东](https://www.jd.com/) 并登录
2. 按 `F12` 打开开发者工具
3. 切换到 Network 标签
4. 刷新页面，点击任意一个请求
5. 在 Request Headers 中找到 `Cookie`
6. 复制整个 Cookie 值，粘贴到 `config.py` 的 `COOKIE` 中

**Cookie 有效期较长，但如果失效需要重新获取**

## 获取商品ID

商品URL: `https://item.jd.com/100012043978.html`

商品ID就是数字部分: `100012043978`

## 运行脚本

```bash
python main.py
```

保持 Termux 在后台运行，屏幕保持常亮可以提高成功率。

## 注意事项

1. **请勿用于非法用途**，本项目仅用于学习交流
2. 请求间隔不建议设置小于 `0.5` 秒，容易被风控
3. 建议使用手机的有线充电，防止锁屏掉线
4. Cookie 需要定期更新，如果登录失效请重新获取
5. 抢购成功后请尽快打开京东 APP 完成付款

## 常见问题

**Q: 提示 "请先配置Cookie" 怎么办？**
A: 在 `config.py` 中填写你的 Cookie 信息。

**Q: 一直显示无货怎么办？**
A: 抢购还没开始或者商品真的没货，脚本会一直刷新等待。

**Q: 添加购物车失败？**
A: Cookie 失效了，请重新获取最新的 Cookie。

**Q: 脚本会自动付款吗？**
A: 不会，为了安全考虑只提交订单，需要你手动打开京东去付款。

## 原理说明

脚本通过模拟浏览器请求：
1. 定时检查商品库存
2. 有货时自动添加到购物车
3. 自动提交订单
4. 通知你去付款

整个过程在你的安卓手机本地运行，不需要服务器。

## 开源协议

MIT License
