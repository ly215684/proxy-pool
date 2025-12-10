# 通用代理爬取器，从settings中配置的URL获取代理

import re
import logging
from typing import List, Dict
from .base_fetcher import BaseFetcher
from proxy_pool.settings import HTTP, HTTPS, SOCKS4, SOCKS5

logger = logging.getLogger(__name__)


class CommonFetcher(BaseFetcher):
    """通用代理爬取器，从settings中配置的URL获取各种类型的代理"""
    
    def fetch(self):
        """爬取所有配置的代理源，以生成器形式返回代理
        
        Yields:
            Dict[str, str]: 代理字典
        """
        seen = set()  # 用于去重的集合
        total_count = 0
        unique_count = 0
        
        # 爬取HTTP代理
        http_count = 0
        for proxy in self._fetch_proxies_by_type(HTTP, "http"):
            http_count += 1
            total_count += 1
            if self._yield_proxy(proxy, seen):
                unique_count += 1
                yield proxy
        logger.info(f"从HTTP源爬取到 {http_count} 个代理")
        
        # 爬取HTTPS代理
        https_count = 0
        for proxy in self._fetch_proxies_by_type(HTTPS, "https"):
            https_count += 1
            total_count += 1
            if self._yield_proxy(proxy, seen):
                unique_count += 1
                yield proxy
        logger.info(f"从HTTPS源爬取到 {https_count} 个代理")
        
        # 爬取SOCKS4代理
        socks4_count = 0
        for proxy in self._fetch_proxies_by_type(SOCKS4, "socks4"):
            socks4_count += 1
            total_count += 1
            if self._yield_proxy(proxy, seen):
                unique_count += 1
                yield proxy
        logger.info(f"从SOCKS4源爬取到 {socks4_count} 个代理")
        
        # 爬取SOCKS5代理
        socks5_count = 0
        for proxy in self._fetch_proxies_by_type(SOCKS5, "socks5"):
            socks5_count += 1
            total_count += 1
            if self._yield_proxy(proxy, seen):
                unique_count += 1
                yield proxy
        logger.info(f"从SOCKS5源爬取到 {socks5_count} 个代理")
        
        deduplicated_count = total_count - unique_count
        if deduplicated_count > 0:
            logger.info(f"去重后移除了 {deduplicated_count} 个重复代理")
        else:
            logger.info("未发现重复代理")
    
    def _fetch_proxies_by_type(self, urls: List[str], protocol: str):
        """根据代理类型爬取代理，以生成器形式返回代理
        
        Args:
            urls: 代理源URL列表
            protocol: 代理协议类型
            
        Yields:
            Dict[str, str]: 代理字典
        """
        for url in urls:
            try:
                # 最多重试3次
                response = None
                for i in range(3):
                    response = self._get(url)
                    if response:
                        break
                    logger.warning(f"第 {i+1} 次尝试获取 {url} 失败")
                
                if response:
                    for line in response.text.strip().split('\n'):
                        if line and not line.startswith('#'):
                            proxy = self.parse_proxy(line, protocol)
                            if proxy:
                                yield proxy
                else:
                    logger.error(f"无法获取 {url} 的内容")
            except Exception as e:
                logger.error(f"处理 {url} 时发生错误: {str(e)}")
    
    def _yield_proxy(self, proxy: Dict[str, str], seen: set) -> bool:
        """检查代理是否重复，非重复则添加到seen集合
        
        Args:
            proxy: 代理字典
            seen: 已见过的代理集合
            
        Returns:
            bool: True表示代理非重复，可以yield；False表示代理重复
        """
        key = (proxy["ip"], proxy["port"])
        if key not in seen:
            seen.add(key)
            return True
        return False
    
    def parse_proxy(self, proxy_str: str, protocol: str) -> Dict[str, str]:
        """解析代理字符串
        
        Args:
            proxy_str: 代理字符串，支持多种格式
            protocol: 代理协议类型
            
        Returns:
            Dict[str, str]: 代理字典，包含ip、port、protocol等信息
        """
        # 支持多种代理格式：
        # 1. ip:port
        # 2. protocol://ip:port
        # 3. protocol://username:password@ip:port
        
        # 移除协议前缀（如果有）
        proxy_str = re.sub(r'^(http|https|socks4|socks5)://', '', proxy_str)
        
        # 提取用户名和密码（如果有）
        auth_match = re.match(r'^(.*?):(.*?)@(.*)$', proxy_str)
        if auth_match:
            username = auth_match.group(1)
            password = auth_match.group(2)
            proxy_str = auth_match.group(3)
        else:
            username = None
            password = None
        
        # 匹配ip:port格式
        ip_port_match = re.match(r'^\s*(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}):(\d{1,5})\s*$', proxy_str)
        if ip_port_match:
            ip = ip_port_match.group(1)
            port = ip_port_match.group(2)
            proxy = {
                "ip": ip,
                "port": port,
                "protocol": protocol,
                "fail_count": 0,
                "last_verify": None,
                "is_valid": False
            }
            
            # 如果有用户名和密码，添加到代理字典中
            if username and password:
                proxy["username"] = username
                proxy["password"] = password
            
            return proxy
        
        return None
    
    def _remove_duplicates(self, proxies: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """移除重复的代理
        
        Args:
            proxies: 代理列表
            
        Returns:
            List[Dict[str, str]]: 去重后的代理列表
        """
        seen = set()
        unique_proxies = []
        
        for proxy in proxies:
            # 使用ip和port作为唯一标识
            key = (proxy["ip"], proxy["port"])
            if key not in seen:
                seen.add(key)
                unique_proxies.append(proxy)
        
        return unique_proxies
