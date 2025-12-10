# 从GitHub上的free-proxy-list获取代理

import requests
from typing import List, Dict
from .base_fetcher import BaseFetcher


class FreeProxyListFetcher(BaseFetcher):
    """从GitHub上的free-proxy-list获取代理"""
    
    def fetch(self) -> List[Dict[str, str]]:
        """爬取HTTP和HTTPS代理
        
        Returns:
            List[Dict[str, str]]: 代理列表
        """
        proxies = []
        
        # HTTP代理源
        http_url = "https://raw.githubusercontent.com/proxifly/free-proxy-list/main/http.txt"
        http_response = self._get(http_url)
        if http_response:
            for line in http_response.text.strip().split('\n'):
                if line and not line.startswith('#'):
                    proxy = self.parse_proxy(line, "http")
                    if proxy:
                        proxies.append(proxy)
        
        # HTTPS代理源
        https_url = "https://raw.githubusercontent.com/proxifly/free-proxy-list/main/https.txt"
        https_response = self._get(https_url)
        if https_response:
            for line in https_response.text.strip().split('\n'):
                if line and not line.startswith('#'):
                    proxy = self.parse_proxy(line, "https")
                    if proxy:
                        proxies.append(proxy)
        
        return proxies
