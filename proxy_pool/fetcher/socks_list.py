# 从TheSpeed/SOCKS-List获取SOCKS代理

import requests
from typing import List, Dict
from .base_fetcher import BaseFetcher


class SocksListFetcher(BaseFetcher):
    """从TheSpeed/SOCKS-List获取SOCKS4和SOCKS5代理"""
    
    def fetch(self):
        """爬取SOCKS4和SOCKS5代理，以生成器形式返回
        
        Yields:
            Dict[str, str]: 代理字典
        """
        # SOCKS4代理源
        socks4_url = "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks4.txt"
        socks4_response = self._get(socks4_url)
        if socks4_response:
            for line in socks4_response.text.strip().split('\n'):
                if line and not line.startswith('#'):
                    proxy = self.parse_proxy(line, "socks4")
                    if proxy:
                        yield proxy
        
        # SOCKS5代理源
        socks5_url = "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks5.txt"
        socks5_response = self._get(socks5_url)
        if socks5_response:
            for line in socks5_response.text.strip().split('\n'):
                if line and not line.startswith('#'):
                    proxy = self.parse_proxy(line, "socks5")
                    if proxy:
                        yield proxy
