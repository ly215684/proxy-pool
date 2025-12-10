# 代理爬取器集合

import importlib
from typing import List, Dict
from ..settings import FETCHERS_CONFIG
from .base_fetcher import BaseFetcher
from ..utils.log_config import logger, console
from rich.progress import Progress, TaskID


class ProxyFetcher:
    """代理爬取器集合，管理所有的代理爬取器"""
    
    def __init__(self, proxy=None):
        # 从配置中动态加载所有的代理爬取器
        self.proxy = proxy
        self.fetchers = self._load_fetchers()
    
    def _load_fetchers(self):
        """从配置中动态加载所有的代理爬取器
        
        Returns:
            Dict[str, BaseFetcher]: 爬取器字典
        """
        fetchers = {}
        for fetcher_config in FETCHERS_CONFIG:
            try:
                # 导入模块
                module = importlib.import_module(fetcher_config["module"])
                # 获取类
                fetcher_class = getattr(module, fetcher_config["class"])
                # 实例化类，优先使用爬取器配置中的proxy参数，没有则使用全局默认代理
                fetcher_params = fetcher_config.get("params", {})
                # 从爬取器配置中获取代理参数，如果没有则使用全局代理
                fetcher_proxy = fetcher_params.pop("proxy", self.proxy)
                fetcher_instance = fetcher_class(proxy=fetcher_proxy, **fetcher_params)
                # 添加到字典
                fetchers[fetcher_config["name"]] = fetcher_instance
                print(f"成功加载爬取器: {fetcher_config['name']}")
            except Exception as e:
                print(f"加载爬取器 {fetcher_config['name']} 失败: {e}")
        return fetchers
    
    def fetch_by_source(self, source: str):
        """根据指定的代理源爬取代理，以生成器形式返回
        
        Args:
            source: 代理源名称
            
        Yields:
            Dict[str, str]: 爬取到的代理
        """
        if source in self.fetchers:
            try:
                yield from self.fetchers[source].fetch()
            except Exception as e:
                print(f"爬取代理源 {source} 失败: {e}")
        else:
            print(f"未知的代理源: {source}")
    
    def _is_unique_proxy(self, proxy: Dict[str, str], seen: set) -> bool:
        """检查代理是否重复
        
        Args:
            proxy: 代理字典
            seen: 已见过的代理集合
            
        Returns:
            bool: 是否是唯一代理
        """
        key = (proxy["ip"], proxy["port"])
        if key not in seen:
            seen.add(key)
            return True
        return False
    
    def fetch_all(self):
        """爬取所有配置的代理源，以生成器形式返回去重后的代理
        
        Yields:
            Dict[str, str]: 爬取到的代理
        """
        seen = set()
        total_proxies = 0
        total_unique = 0
        
        for source, fetcher in self.fetchers.items():
            source_count = 0
            source_unique = 0
            
            try:
                for proxy in fetcher.fetch():
                    source_count += 1
                    
                    if self._is_unique_proxy(proxy, seen):
                        source_unique += 1
                        total_unique += 1
                        yield proxy
                    
                # 记录日志，但不显示在控制台（会被日志过滤器过滤掉）
                if source_count > 0:
                    logger.info(f"从 {source} 爬取到 {source_count} 个代理，其中 {source_unique} 个是新代理")
                total_proxies += source_count
            except Exception as e:
                logger.error(f"爬取代理源 {source} 失败: {e}")
        
        deduplicated_count = total_proxies - total_unique
        if deduplicated_count > 0:
            logger.info(f"总共爬取到 {total_proxies} 个代理，去重后得到 {total_unique} 个唯一代理，移除了 {deduplicated_count} 个重复代理")
        else:
            logger.info(f"总共爬取到 {total_proxies} 个唯一代理")
