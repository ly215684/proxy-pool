# MongoDB数据库操作模块

from pymongo import MongoClient
from pymongo.collection import Collection
from typing import List, Dict, Optional
from datetime import datetime
from ..settings import MONGO_URI, MONGO_DB, MONGO_COLLECTION
from ..utils.log_config import logger, console


class MongoDBClient:
    """MongoDB客户端，用于管理数据库连接和代理数据的CRUD操作"""
    
    def __init__(self):
        self.client = None
        self.db = None
        self.collection = None
        self.connect()
    
    def connect(self):
        """连接到MongoDB数据库"""
        try:
            self.client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
            # 尝试获取服务器信息以验证连接
            self.client.server_info()
            self.db = self.client[MONGO_DB]
            self.collection = self.db[MONGO_COLLECTION]
            
            # 创建索引以提高查询性能
            self.collection.create_index([("ip", 1), ("port", 1)], unique=True)
            self.collection.create_index([("protocol", 1)])
            self.collection.create_index([("is_valid", 1)])
            self.collection.create_index([("last_verify", -1)])
            
            logger.info("成功连接到MongoDB数据库")
            console.print("[green]✅ 成功连接到MongoDB数据库[/green]")
        except Exception as e:
            logger.error(f"连接MongoDB数据库失败: {e}")
            console.print(f"[red]❌ 连接MongoDB数据库失败: {e}[/red]")
    
    def add_proxy(self, proxy: Dict[str, str]) -> bool:
        """添加单个代理到数据库
        
        Args:
            proxy: 代理字典
            
        Returns:
            bool: 添加是否成功
        """
        try:
            # 设置默认值
            proxy.setdefault("fail_count", 0)
            proxy.setdefault("last_verify", datetime.now())
            proxy.setdefault("is_valid", False)
            proxy.setdefault("create_time", datetime.now())
            
            # 使用upsert更新或插入代理
            self.collection.update_one(
                {"ip": proxy["ip"], "port": proxy["port"]},  # 查询条件
                {"$set": proxy},  # 更新内容
                upsert=True  # 如果不存在则插入
            )
            return True
        except Exception as e:
            logger.error(f"添加代理失败: {e}")
            return False
    
    def add_proxies(self, proxies: List[Dict[str, str]]) -> int:
        """批量添加代理到数据库
        
        Args:
            proxies: 代理列表
            
        Returns:
            int: 成功添加的代理数量
        """
        success_count = 0
        for proxy in proxies:
            if self.add_proxy(proxy):
                success_count += 1
        return success_count
    
    def update_proxy(self, proxy: Dict[str, str]) -> bool:
        """更新代理信息
        
        Args:
            proxy: 代理字典
            
        Returns:
            bool: 更新是否成功
        """
        try:
            if "ip" not in proxy or "port" not in proxy:
                return False
            
            # 更新代理信息
            self.collection.update_one(
                {"ip": proxy["ip"], "port": proxy["port"]},  # 查询条件
                {"$set": proxy}  # 更新内容
            )
            return True
        except Exception as e:
            logger.error(f"更新代理失败: {e}")
            return False
    
    def update_proxies(self, proxies: List[Dict[str, str]]) -> int:
        """批量更新代理信息
        
        Args:
            proxies: 代理列表
            
        Returns:
            int: 成功更新的代理数量
        """
        success_count = 0
        for proxy in proxies:
            if self.update_proxy(proxy):
                success_count += 1
        return success_count
    
    def get_proxy(self, ip: str, port: str) -> Optional[Dict[str, str]]:
        """根据IP和端口获取代理
        
        Args:
            ip: 代理IP
            port: 代理端口
            
        Returns:
            Optional[Dict[str, str]]: 代理字典，如果不存在则返回None
        """
        try:
            return self.collection.find_one({"ip": ip, "port": port})
        except Exception as e:
            logger.error(f"获取代理失败: {e}")
            return None
    
    def exists_proxy(self, ip: str, port: str) -> bool:
        """检查代理是否存在
        
        Args:
            ip: 代理IP
            port: 代理端口
            
        Returns:
            bool: 代理是否存在
        """
        try:
            return self.collection.find_one({"ip": ip, "port": port}) is not None
        except Exception as e:
            logger.error(f"检查代理是否存在失败: {e}")
            return False
    
    def get_proxies(self, **kwargs) -> List[Dict[str, str]]:
        """根据条件获取代理列表
        
        Args:
            **kwargs: 查询条件，支持limit参数
            
        Returns:
            List[Dict[str, str]]: 代理列表
        """
        try:
            # 分离limit参数和其他查询条件
            limit = kwargs.pop('limit', 0)
            query = kwargs
            
            cursor = self.collection.find(query)
            if limit > 0:
                cursor = cursor.limit(limit)
                
            return list(cursor)
        except Exception as e:
            logger.error(f"获取代理列表失败: {e}")
            return []
    
    def get_valid_proxies(self, protocol: Optional[str] = None, limit: int = 0) -> List[Dict[str, str]]:
        """获取可用的代理列表
        
        Args:
            protocol: 代理协议，可选，如"http"、"https"、"socks4"、"socks5"
            limit: 返回的代理数量限制，0表示返回所有
            
        Returns:
            List[Dict[str, str]]: 可用的代理列表
        """
        try:
            query = {"is_valid": True}
            if protocol:
                query["protocol"] = protocol
            
            cursor = self.collection.find(query).sort("last_verify", -1)
            
            if limit > 0:
                cursor = cursor.limit(limit)
            
            return list(cursor)
        except Exception as e:
            print(f"获取可用代理失败: {e}")
            return []
    
    def delete_proxy(self, ip: str, port: str) -> bool:
        """根据IP和端口删除代理
        
        Args:
            ip: 代理IP
            port: 代理端口
            
        Returns:
            bool: 删除是否成功
        """
        try:
            result = self.collection.delete_one({"ip": ip, "port": port})
            return result.deleted_count > 0
        except Exception as e:
            print(f"删除代理失败: {e}")
            return False
    
    def delete_invalid_proxies(self) -> int:
        """删除所有验证失败的代理（is_valid: False）
        
        Returns:
            int: 删除的代理数量
        """
        try:
            # 删除所有验证失败的代理
            result = self.collection.delete_many({"is_valid": False})
            return result.deleted_count
        except Exception as e:
            print(f"删除不可用代理失败: {e}")
            return 0
    
    def count_proxies(self, **kwargs) -> int:
        """统计代理数量
        
        Args:
            **kwargs: 查询条件
            
        Returns:
            int: 代理数量
        """
        try:
            return self.collection.count_documents(kwargs)
        except Exception as e:
            print(f"统计代理数量失败: {e}")
            return 0
    
    def close(self):
        """关闭数据库连接"""
        if self.client:
            self.client.close()
            print("已关闭MongoDB数据库连接")


# 创建全局MongoDB客户端实例
db_client = MongoDBClient()
