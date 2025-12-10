# 项目配置文件

# Flask API 配置
HOST = "0.0.0.0"
PORT = 5000
DEBUG = False

# MongoDB 配置
MONGO_URI = "mongodb://localhost:27017"

MONGO_DB = "proxy_pool"
MONGO_COLLECTION = "proxies"

# 代理验证配置
HTTP_TEST_URL = "http://ifconfig.me/ip"
HTTPS_TEST_URL = "https://ifconfig.me/ip"
VERIFY_TIMEOUT = 5  # 验证超时时间（秒）
MAX_FAIL_COUNT = 3  # 最大失败次数，超过则移除代理

# 代理池配置
POOL_SIZE_MIN = 100  # 代理池最小数量，低于此值时触发爬取
CHECK_POOL_SIZE_INTERVAL = 60*30  # 检查代理池大小间隔（秒）
# 定时任务配置
FETCH_INTERVAL = 60*60*12  # 代理爬取间隔（秒）
VERIFY_INTERVAL = 10 # 代理验证间隔（秒）

# 代理爬取器配置
# 配置格式: {"name": "爬取器名称", "module": "模块路径", "class": "类名", "params": {额外参数}}
# 可以在params中为每个爬取器单独配置代理: {"proxy": {"ip": "代理IP", "port": "代理端口", "protocol": "http/https/socks4/socks5"}}
# 示例: {"name": "test", "module": "...", "class": "...", "params": {"proxy": {"ip": "127.0.0.1", "port": "1080", "protocol": "socks5"}}}
FETCHERS_CONFIG = [
    # {"name": "socks_list", "module": "proxy_pool.fetcher.socks_list", "class": "SocksListFetcher", "params": {}},
    # {"name": "monosans_proxy", "module": "proxy_pool.fetcher.monosans_proxy", "class": "MonosansProxyFetcher", "params": {}},
    # {"name": "geonode", "module": "proxy_pool.fetcher.geonode", "class": "GeonodeFetcher", "params": {}},
    # {"name": "common", "module": "proxy_pool.fetcher.common_fetcher", "class": "CommonFetcher", "params": {}},
    {"name": "kuaidaili", "module": "proxy_pool.fetcher.kuaidaili_com", "class": "KuaidailiFetcher", "params": {"max_pages": 20, "sleep_time": (3, 8)}},
]

# 线程配置
FETCH_THREADS = 10  # 爬取线程数
VERIFY_THREADS = 20  # 验证线程数

# 队列配置
QUEUE_MAX_SIZE = 10000  # 代理队列最大容量
QUEUE_FULL_STRATEGY = "wait"  # 队列满时的处理策略：drop_new(丢弃新代理), wait(等待), drop_old(丢弃最旧代理)
QUEUE_WAIT_TIMEOUT = 0.5  # 当策略为wait时的超时时间(秒)

# 爬取器代理配置（可选）
# 如果需要让爬取器使用代理进行爬取，可以在此配置
# 格式：{"ip": "代理IP", "port": "代理端口", "protocol": "代理协议(http/https/socks4/socks5)", "username": "用户名（可选）", "password": "密码（可选）"}
# 示例：
# FETCHER_PROXY = {"ip": "127.0.0.1", "port": "1080", "protocol": "socks5"}
FETCHER_PROXY = None  # 默认为None，表示不使用代理

# HTTP代理源
HTTP = []

# HTTPS代理源
HTTPS = [
    "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-https.txt",
    "https://raw.githubusercontent.com/Zaeem20/FREE_PROXIES_LIST/master/https.txt",
    "https://raw.githubusercontent.com/Anonym0usWork1221/Free-Proxies/main/proxy_files/https_proxies.txt",
    "https://raw.githubusercontent.com/officialputuid/KangProxy/KangProxy/https/https.txt",
    "https://raw.githubusercontent.com/ErcinDedeoglu/proxies/main/proxies/https.txt",
    "https://raw.githubusercontent.com/proxifly/free-proxy-list/refs/heads/main/proxies/protocols/https/data.txt"
]

# SOCKS4代理源
SOCKS4 = []

# SOCKS5代理源
SOCKS5 = []
