# 从monosans/proxy-list获取代理

import requests
from typing import List, Dict
from .base_fetcher import BaseFetcher


class MonosansProxyFetcher(BaseFetcher):
    """从monosans/proxy-list获取HTTP、HTTPS和SOCKS代理"""
    
    def fetch(self):
        """爬取各种类型的代理，以生成器形式返回
        
        Yields:
            Dict[str, str]: 代理字典
        """
        # HTTP代理
        http_url = "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt"
        http_response = self._get(http_url)
        if http_response:
            for line in http_response.text.strip().split('\n'):
                if line and not line.startswith('#'):
                    proxy = self.parse_proxy(line, "http")
                    if proxy:
                        yield proxy
        
        # HTTPS代理（已移除，源已失效）
        # https_url = "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/https.txt"
        # https_response = self._get(https_url)
        # if https_response:
        #     for line in https_response.text.strip().split('\n'):
        #         if line and not line.startswith('#'):
        #             proxy = self.parse_proxy(line, "https")
        #             if proxy:
        #                 yield proxy
        
        # SOCKS4代理
        socks4_url = "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks4.txt"
        socks4_response = self._get(socks4_url)
        if socks4_response:
            for line in socks4_response.text.strip().split('\n'):
                if line and not line.startswith('#'):
                    proxy = self.parse_proxy(line, "socks4")
                    if proxy:
                        yield proxy
        
        # SOCKS5代理
        socks5_url = "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks5.txt"
        socks5_response = self._get(socks5_url)
        if socks5_response:
            for line in socks5_response.text.strip().split('\n'):
                if line and not line.startswith('#'):
                    proxy = self.parse_proxy(line, "socks5")
                    if proxy:
                        yield proxy
