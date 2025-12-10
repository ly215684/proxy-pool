# 从freeproxy.world获取代理

import requests
from typing import List, Dict
from bs4 import BeautifulSoup
from .base_fetcher import BaseFetcher


class FreeProxyWorldFetcher(BaseFetcher):
    """从freeproxy.world获取免费HTTP和HTTPS代理"""
    
    def fetch(self) -> List[Dict[str, str]]:
        """爬取HTTP和HTTPS代理
        
        Returns:
            List[Dict[str, str]]: 代理列表
        """
        proxies = []
        
        # 免费代理页面URL
        url = "https://www.freeproxy.world/"
        response = self._get(url)
        
        if response:
            soup = BeautifulSoup(response.text, "html.parser")
            
            # 查找代理表格
            table = soup.find("table", class_="table table-striped table-bordered")
            if table:
                rows = table.find_all("tr")[1:]  # 跳过表头
                for row in rows:
                    cells = row.find_all("td")
                    if len(cells) >= 5:
                        ip = cells[0].text.strip()
                        port = cells[1].text.strip()
                        protocol = cells[4].text.strip().lower()
                        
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
                            proxies.append(proxy)
        
        return proxies
