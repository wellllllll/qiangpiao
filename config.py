"""
配置文件
用户需要修改这里的配置
"""

# 商品ID - 在京东商品页面URL中获取
# 例如: https://item.jd.com/100012043978.html -> 商品ID是 100012043978
ITEM_ID = "100012043978"

# 抢购开始时间 (格式: "YYYY-MM-DD HH:MM:SS")
# 如果设置为 None 则立即开始抢购
START_TIME = "2026-04-19 10:00:00"

# 请求间隔 (秒) - 建议设置 0.5-3 秒，避免请求过快被封
INTERVAL = 1

# 最大重试次数
MAX_RETRIES = 1000

# 是否开启通知 (目前支持 Bark 通知，留空则不开启)
# https://bark.day.app/
BARK_KEY = ""

# ==================== Cookie 配置 ====================
# 需要从浏览器登录京东后复制 Cookie
# Chrome 开发者工具 -> Network -> 任意请求 -> Request Headers -> Cookie
COOKIE = """
# 在这里粘贴你的 Cookie
"""

# ==================== 收货地址 ====================
# 获取地址ID方法: 登录京东 -> 我的收货地址 -> 编辑地址 -> URL中获取地址ID
# 例如: https://member.jd.com/member/address/edit.html?addressId=123456789 -> addressId就是
ADDRESS_ID = ""

# ==================== 抢购模式 ====================
# 1: 有货就下单
# 2: 指定时间开始抢购
MODE = 2
