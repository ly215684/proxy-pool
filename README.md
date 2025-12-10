# Proxy Pool - 代理IP池

一个基于Python3+MongoDB+Flask的免费代理IP池项目，支持HTTP、HTTPS、SOCKS4、SOCKS5等多种代理协议。

## 功能特点

- **多源代理爬取**：支持从多个免费代理源自动爬取代理
- **自动验证**：定期验证代理的可用性，确保代理质量
- **多种协议支持**：支持HTTP、HTTPS、SOCKS4、SOCKS5代理
- **API接口**：提供简洁的RESTful API接口获取代理
- **定时任务**：自动执行代理爬取和验证任务
- **灵活配置**：支持通过配置文件自定义参数
- **高并发**：使用线程池提高爬取和验证效率

## 技术栈

- **Python 3.8+**：项目开发语言
- **Flask**：提供API接口服务
- **MongoDB**：存储代理数据
- **Requests**：发送HTTP请求
- **BeautifulSoup4**：解析HTML内容
- **Schedule**：实现定时任务

## 安装和配置

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置MongoDB

确保已安装并启动MongoDB服务，默认连接地址为`mongodb://localhost:27017/proxy_pool`。

### 3. 修改配置

编辑`proxy_pool/settings.py`文件，根据需要调整配置参数：

```python
# Flask API 配置
HOST = "0.0.0.0"
PORT = 5000
DEBUG = True

# MongoDB 配置
MONGO_URI = "mongodb://localhost:27017/proxy_pool"

# 代理验证配置
HTTP_TEST_URL = "http://ifconfig.me/ip"
HTTPS_TEST_URL = "https://ifconfig.me/ip"
VERIFY_TIMEOUT = 5

# 定时任务配置
FETCH_INTERVAL = 300  # 代理爬取间隔（秒）
VERIFY_INTERVAL = 600  # 代理验证间隔（秒）
```

## 使用方法

### 启动服务

#### 方法1：使用命令行参数

```bash
# 只启动API服务器
python main.py --server

# 只启动定时任务
python main.py --cron

# 同时启动API服务器和定时任务
python main.py --all
```

#### 方法2：使用启动脚本

```bash
python start.py
```

### API接口

启动服务后，可通过以下API接口获取代理：

#### 获取单个代理
```
GET /get
GET /get?protocol=http
```

#### 获取多个代理
```
GET /get/10
GET /get/10?protocol=https
```

#### 获取指定协议的代理
```
GET /get/http
GET /get/https
GET /get/socks4
GET /get/socks5
```

#### 获取指定协议的多个代理
```
GET /get/http/5
GET /get/https/5
```

#### 获取代理池统计信息
```
GET /count
```

#### 手动触发代理爬取
```
GET /fetch
GET /fetch?source=free_proxy_list
```

#### 手动触发代理验证
```
GET /verify
```

## 项目结构

```
proxy_pool/
├── api/                 # API接口模块
│   └── routes.py        # API路由定义
├── db/                  # 数据库模块
│   └── mongodb.py       # MongoDB操作
├── fetcher/             # 代理爬取模块
│   ├── base_fetcher.py  # 爬取器基类
│   ├── proxy_fetcher.py # 爬取器管理
│   └── *.py             # 各种代理源爬取器
├── scheduler/           # 定时任务模块
│   └── proxy_scheduler.py # 任务调度器
├── validator/           # 代理验证模块
│   └── proxy_validator.py # 代理验证器
├── utils/               # 工具模块
├── app.py               # Flask应用
└── settings.py          # 配置文件
```

## 代理源

项目支持以下代理源：

1. [free-proxy-list](https://github.com/proxifly/free-proxy-list)
2. [SOCKS-List](https://github.com/TheSpeedX/PROXY-List)
3. [monosans/proxy-list](https://github.com/monosans/proxy-list)
4. [proxy5.net](https://proxy5.net/)
5. [openproxylist.xyz](https://api.openproxylist.xyz/)
6. [fineproxy.org](https://fineproxy.org/)
7. [proxyscrape.com](https://api.proxyscrape.com/)
8. [freeproxy.world](https://www.freeproxy.world/)

## 扩展代理源

要添加新的代理源，只需在`fetcher`目录下创建一个新的爬取器类，继承`BaseFetcher`基类并实现`fetch`方法。

示例：

```python
from .base_fetcher import BaseFetcher
from typing import List, Dict


class MyProxyFetcher(BaseFetcher):
    """自定义代理爬取器"""
    
    def fetch(self) -> List[Dict[str, str]]:
        """爬取代理"""
        proxies = []
        # 实现爬取逻辑
        return proxies
```

然后在`proxy_fetcher.py`中注册新的爬取器。

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！
