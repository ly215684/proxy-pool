# 从fineproxy.org获取代理

import requests
from typing import List, Dict
from bs4 import BeautifulSoup
from .base_fetcher import BaseFetcher


class FineProxyFetcher(BaseFetcher):
    """从fineproxy.org获取免费HTTP代理"""
    
    def fetch(self) -> List[Dict[str, str]]:
        """爬取HTTP代理
        
        Returns:
            List[Dict[str, str]]: 代理列表
        """
        proxies = []
        
        # 免费代理页面URL
        url = "https://fineproxy.org/freeproxy"
        response = self._get(url)
        
        if response:
            soup = BeautifulSoup(response.text, "html.parser")
            
            # 查找代理表格
            table = soup.find("table", class_="proxytbl")
            if table:
                rows = table.find_all("tr")[1:]  # 跳过表头
                for row in rows:
                    cells = row.find_all("td")
                    if len(cells) >= 3:
                        ip_port = cells[0].text.strip()
                        protocol = cells[1].text.strip().lower()
                        
                        # 只处理HTTP代理
                        if protocol == "http" and ip_port:
                            proxy = self.parse_proxy(ip_port, "http")
                            if proxy:
                                proxies.append(proxy)
        
        return proxies
