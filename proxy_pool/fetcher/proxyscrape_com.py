# 从proxyscrape.com获取代理

import requests
from typing import List, Dict
from .base_fetcher import BaseFetcher


class ProxyScrapeFetcher(BaseFetcher):
    """从proxyscrape.com获取HTTP、HTTPS和SOCKS代理"""
    
    def fetch(self) -> List[Dict[str, str]]:
        """爬取各种类型的代理
        
        Returns:
            List[Dict[str, str]]: 代理列表
        """
        proxies = []
        
        # 支持的代理类型
        proxy_types = [
            ("http", "http"),
            ("https", "https"),
            ("socks4", "socks4"),
            ("socks5", "socks5")
        ]
        
        for protocol, proxy_type in proxy_types:
            # 构建API URL
            url = f"https://api.proxyscrape.com/v2/?request=getproxies&protocol={protocol}&timeout=10000&country=all&ssl=all&anonymity=all"
            response = self._get(url)
            
            if response:
                for line in response.text.strip().split('\n'):
                    if line and not line.startswith('#'):
                        proxy = self.parse_proxy(line, proxy_type)
                        if proxy:
                            proxies.append(proxy)
        
        return proxies
