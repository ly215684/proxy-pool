# 从geonode.com获取代理

import requests
from typing import List, Dict
from .base_fetcher import BaseFetcher


class GeonodeFetcher(BaseFetcher):
    """从geonode.com获取免费HTTP、HTTPS和SOCKS代理"""
    
    def fetch(self):
        """爬取HTTP、HTTPS和SOCKS代理，以生成器形式返回
        
        Yields:
            Dict[str, str]: 代理字典
        """
        # Geonode API URL
        url = "https://proxylist.geonode.com/api/proxy-list?limit=500&page=1&sort_by=lastChecked&sort_type=desc"
        response = self._get(url)
        
        if response:
            try:
                data = response.json()
                for proxy_data in data.get("data", []):
                    ip = proxy_data.get("ip")
                    port = proxy_data.get("port")
                    protocol = proxy_data.get("protocols", ["http"])[0].lower()
                    
                    # 验证代理格式
                    if ip and port and protocol:
                        proxy = {
                            "ip": ip,
                            "port": port,
                            "protocol": protocol,
                            "fail_count": 0,
                            "last_verify": None,
                            "is_valid": False
                        }
                        yield proxy
            except Exception as e:
                print(f"解析geonode API响应失败: {e}")
