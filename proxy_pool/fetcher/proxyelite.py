# 从proxyelite.info获取代理

import requests
from typing import List, Dict
from bs4 import BeautifulSoup
from .base_fetcher import BaseFetcher


class ProxyeliteFetcher(BaseFetcher):
    """从proxyelite.info获取免费HTTP、HTTPS和SOCKS代理"""
    
    def fetch(self) -> List[Dict[str, str]]:
        """爬取HTTP、HTTPS和SOCKS代理
        
        Returns:
            List[Dict[str, str]]: 代理列表
        """
        proxies = []
        
        # 免费代理页面URL
        url = "https://proxyelite.info/en/free-proxy-list"
        response = self._get(url)
        
        if response:
            soup = BeautifulSoup(response.text, "html.parser")
            
            # 查找代理表格
            table = soup.find("table", class_="table-proxy")
            if table:
                rows = table.find_all("tr")[1:]  # 跳过表头
                for row in rows:
                    cells = row.find_all("td")
                    if len(cells) >= 5:
                        ip = cells[0].text.strip()
                        port = cells[1].text.strip()
                        protocol = cells[2].text.strip().lower()
                        
                        # 转换协议名称
                        if "socks4" in protocol:
                            protocol = "socks4"
                        elif "socks5" in protocol:
                            protocol = "socks5"
                        elif "https" in protocol:
                            protocol = "https"
                        else:
                            protocol = "http"
                        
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
