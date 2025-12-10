# 从openproxylist.xyz获取代理

import requests
from typing import List, Dict
from .base_fetcher import BaseFetcher


class OpenProxyListFetcher(BaseFetcher):
    """从openproxylist.xyz获取HTTP代理"""
    
    def fetch(self) -> List[Dict[str, str]]:
        """爬取HTTP代理
        
        Returns:
            List[Dict[str, str]]: 代理列表
        """
        proxies = []
        
        # HTTP代理源
        http_url = "https://api.openproxylist.xyz/http.txt"
        http_response = self._get(http_url)
        if http_response:
            for line in http_response.text.strip().split('\n'):
                if line and not line.startswith('#'):
                    proxy = self.parse_proxy(line, "http")
                    if proxy:
                        proxies.append(proxy)
        
        return proxies
