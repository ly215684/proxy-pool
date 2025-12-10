# 基础代理爬取类

import requests
from abc import ABC, abstractmethod
from typing import List, Dict


class BaseFetcher(ABC):
    """代理爬取器基类，定义爬取器的通用接口"""
    
    def __init__(self, proxy=None):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.proxy = proxy
        # 如果提供了代理，配置代理
        if self.proxy:
            protocol = self.proxy.get('protocol', 'http')
            proxy_url = f"{protocol}://{self.proxy['ip']}:{self.proxy['port']}"
            self.session.proxies = {
                'http': proxy_url,
                'https': proxy_url
            }
    
    @abstractmethod
    def fetch(self):
        """爬取代理的抽象方法，子类必须实现为生成器
        
        Yields:
            Dict[str, str]: 代理字典，包含ip、port、protocol等信息
        """
        pass
    
    def _get(self, url: str, **kwargs) -> requests.Response:
        """发送GET请求的封装方法
        
        Args:
            url: 请求URL
            **kwargs: 其他请求参数
            
        Returns:
            requests.Response: 请求响应
        """
        try:
            response = self.session.get(url, timeout=10, **kwargs)
            response.raise_for_status()
            return response
        except requests.RequestException as e:
            print(f"GET请求失败: {url}, 错误: {e}")
            return None
    
    def _post(self, url: str, **kwargs) -> requests.Response:
        """发送POST请求的封装方法
        
        Args:
            url: 请求URL
            **kwargs: 其他请求参数
            
        Returns:
            requests.Response: 请求响应
        """
        try:
            response = self.session.post(url, timeout=10, **kwargs)
            response.raise_for_status()
            return response
        except requests.RequestException as e:
            print(f"POST请求失败: {url}, 错误: {e}")
            return None
    
    def parse_proxy(self, proxy_str: str, protocol: str = "http") -> Dict[str, str]:
        """解析代理字符串为代理字典
        
        Args:
            proxy_str: 代理字符串，格式为ip:port
            protocol: 代理协议，默认为http
            
        Returns:
            Dict[str, str]: 代理字典，包含ip、port、protocol等信息
        """
        try:
            ip, port = proxy_str.split(":")
            return {
                "ip": ip.strip(),
                "port": port.strip(),
                "protocol": protocol.lower(),
                "fail_count": 0,
                "last_verify": None,
                "is_valid": False
            }
        except Exception as e:
            print(f"解析代理失败: {proxy_str}, 错误: {e}")
            return None
