#!/usr/bin/env python
# 直接检查数据库中的代理数量

from proxy_pool.db.mongodb import db_client
from proxy_pool.utils.log_config import console

console.print("🔍 检查数据库中的代理数据...", style="blue")

# 检查代理总数
total_count = db_client.count_proxies()
console.print(f"📊 数据库中代理总数: {total_count}", style="cyan")

# 检查可用代理数量
valid_count = db_client.count_proxies(is_valid=True)
console.print(f"✅ 可用代理数量: {valid_count}", style="green")

# 检查不可用代理数量
invalid_count = db_client.count_proxies(is_valid=False)
console.print(f"❌ 不可用代理数量: {invalid_count}", style="red")

# 尝试直接使用get_proxies方法
console.print("\n🔄 尝试获取代理...", style="yellow")
try:
    proxies = db_client.get_proxies(limit=10)
    console.print(f"✅ 获取到 {len(proxies)} 个代理")
    
    if proxies:
        console.print("\n📋 部分代理信息:", style="green")
        for i, proxy in enumerate(proxies[:5], 1):
            ip = proxy.get("ip", "未知")
            port = proxy.get("port", "未知")
            is_valid = proxy.get("is_valid", False)
            last_verify = proxy.get("last_verify")
            console.print(f"代理 {i}: {ip}:{port} | 状态: {'可用' if is_valid else '不可用'} | 最后验证: {last_verify}")
except Exception as e:
    console.print(f"❌ 获取代理时出错: {e}", style="red")
    import traceback
    traceback.print_exc()
