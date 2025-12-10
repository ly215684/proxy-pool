# 代理验证模块

import requests
import threading
from typing import List, Dict
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from ..settings import HTTP_TEST_URL, HTTPS_TEST_URL, VERIFY_TIMEOUT, VERIFY_THREADS, MAX_FAIL_COUNT
from ..utils.log_config import logger, console
from rich.progress import Progress, TaskID


class ProxyValidator:
    """代理验证器，用于验证代理的可用性"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def verify_proxy(self, proxy: Dict[str, str]) -> Dict[str, str]:
        """验证单个代理的可用性
        Args:
            proxy: 代理字典，包含ip、port、protocol等信息
        Returns:
            Dict[str, str]: 更新后的代理字典，包含验证结果
        """
        ip = proxy.get("ip")
        port = proxy.get("port")
        protocol = proxy.get("protocol", "http")
        
        # 初始化fail_count如果不存在
        if "fail_count" not in proxy:
            proxy["fail_count"] = 0
        
        if not ip or not port:
            proxy["is_valid"] = False
            proxy["fail_count"] += 1
            proxy["last_verify"] = datetime.now()
            return proxy
            
        # 构建代理URL，不拼接协议
        proxy_url = f"{ip}:{port}"
        # 只设置对应协议的代理
        proxies = {
            protocol: proxy_url
        }
        # 选择测试URL
        if protocol in ["https"]:
            test_url = HTTPS_TEST_URL
        else:
            test_url = HTTP_TEST_URL
            
        # 初始化验证结果
        is_valid = False
        retry_count = 0
        
        # 根据MAX_FAIL_COUNT设置最多重试次数
        max_retry = MAX_FAIL_COUNT
        
        while retry_count < max_retry and not is_valid:
            try:
                # 发送测试请求
                response = self.session.get(test_url, proxies=proxies, timeout=VERIFY_TIMEOUT)
                # 验证响应
                if response.status_code == 200 and ip in response.text:
                    is_valid = True
                    break
                else:
                    retry_count += 1
                    logger.debug(f"代理验证失败 (状态码/响应不匹配): {ip}:{port}, 重试 {retry_count}/{max_retry}")
            except requests.RequestException as e:
                retry_count += 1
                logger.debug(f"代理验证失败 (网络错误): {ip}:{port}, 错误: {e}, 重试 {retry_count}/{max_retry}")
        
        # 更新代理状态
        if is_valid:
            proxy["is_valid"] = True
            proxy["fail_count"] = 0
            logger.debug(f"代理验证成功: {ip}:{port}")
        else:
            proxy["is_valid"] = False
            proxy["fail_count"] += 1
            logger.debug(f"代理验证失败 (达到最大重试次数): {ip}:{port}, 当前失败计数: {proxy['fail_count']}")
        
        # 更新最后验证时间
        proxy["last_verify"] = datetime.now()
        
        return proxy
    
    def verify_proxies(self, proxies: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """批量验证代理
        
        Args:
            proxies: 代理列表
            
        Returns:
            List[Dict[str, str]]: 更新后的代理列表，包含验证结果
        """
        verified_proxies = []
        total = len(proxies)
        
        # 使用rich显示验证进度
        with Progress(console=console) as progress:
            task = progress.add_task("🔍 正在验证代理", total=total)
            
            # 使用线程池进行并发验证
            with ThreadPoolExecutor(max_workers=VERIFY_THREADS) as executor:
                # 遍历验证结果，实时更新进度
                for result in executor.map(self.verify_proxy, proxies):
                    verified_proxies.append(result)
                    # 实时更新进度条
                    progress.update(task, advance=1)
                    # 每验证10个代理更新一次描述信息
                    if len(verified_proxies) % 10 == 0 or len(verified_proxies) == total:
                        progress.update(task, description=f"🔍 正在验证代理 [{len(verified_proxies)}/{total}]")
            
            # 最终更新为完成状态
            progress.update(task, completed=total, description=f"✅ 验证完成 [{total}/{total}]")
        
        return verified_proxies
    
    def filter_valid_proxies(self, proxies: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """过滤出可用的代理
        
        Args:
            proxies: 代理列表
            
        Returns:
            List[Dict[str, str]]: 可用的代理列表
        """
        return [proxy for proxy in proxies if proxy.get("is_valid", False)]
