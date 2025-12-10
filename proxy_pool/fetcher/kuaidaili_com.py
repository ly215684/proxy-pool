# 快代理爬取器

import re
import time
import random
import requests
from typing import List, Dict
from .base_fetcher import BaseFetcher
import logging
logger = logging.getLogger(__name__)


class KuaidailiFetcher(BaseFetcher):
    """从快代理获取HTTP和HTTPS代理"""
    
    def __init__(self, max_pages=1, sleep_time=(3, 8), proxy=None):
        """初始化快代理爬取器
        
        Args:
            max_pages: 最大爬取页数
            sleep_time: 每页之间的休眠时间范围（秒）
            proxy: 用于爬取的代理配置
        """
        super().__init__(proxy=proxy)
        self.max_pages = max_pages
        self.sleep_time = sleep_time
        self.base_url = "https://www.kuaidaili.com/free/dps/{}"
    
    def fetch(self):
        """爬取快代理的HTTP和HTTPS代理，以生成器形式返回
        
        Yields:
            Dict[str, str]: 代理字典
        """
        for page in range(1, self.max_pages + 1):
            url = self.base_url.format(page)
            logger.info(f"正在爬取快代理第{page}页: {url}")
            
            response = self._get(url)
            if response:
                # 解析HTML内容，提取代理信息
                proxies = self._parse_page(response.text)
                for proxy in proxies:
                    yield proxy
            
            # 如果不是最后一页，添加随机休眠
            if page < self.max_pages:
                sleep_seconds = random.uniform(self.sleep_time[0], self.sleep_time[1])
                logger.debug(f"休眠 {sleep_seconds:.2f} 秒")
                time.sleep(sleep_seconds)
    
    def _parse_page(self, html_content):
        """解析快代理页面，提取代理信息
        
        Args:
            html_content: 页面HTML内容
            
        Returns:
            List[Dict[str, str]]: 代理列表
        """
        proxies = []
        
        try:
            # 使用正则表达式提取JavaScript中的fpsList变量
            fps_pattern = r'const fpsList = (\[.*?\]);'
            fps_match = re.search(fps_pattern, html_content, re.DOTALL)
            
            if fps_match:
                # 提取JSON字符串
                fps_json = fps_match.group(1)
                
                # 解析JSON
                import json
                fps_list = json.loads(fps_json)
                
                # 遍历列表，提取代理信息
                for proxy_info in fps_list:
                    if 'ip' in proxy_info and 'port' in proxy_info:
                        protocol = proxy_info.get('protocol', 'http').lower()
                        
                        # 只处理HTTP和HTTPS代理
                        if protocol in ['http', 'https']:
                            proxy = self.parse_proxy(f"{proxy_info['ip']}:{proxy_info['port']}", protocol)
                            if proxy:
                                proxies.append(proxy)
                        
        except Exception as e:
            logger.error(f"解析代理信息时出错: {e}")
        
        logger.info(f"从快代理页面提取到 {len(proxies)} 个代理")
        return proxies
