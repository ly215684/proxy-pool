#!/usr/bin/env python
# 简单启动脚本，避免Flask热重载导致的应用频繁重启

from proxy_pool.scheduler.proxy_scheduler import ProxyScheduler
from proxy_pool.utils.log_config import logger, console
import time

if __name__ == "__main__":
    console.print("=======================================\n", style="bold white")
    console.print("         Proxy Pool 启动中...         \n", style="bold white")
    console.print("=======================================\n", style="bold white")
    
    try:
        # 只运行调度器，不启动API服务器
        scheduler = ProxyScheduler()
        scheduler.start()
        
        console.print("✅ 代理池已启动\n", style="green")
        console.print("📊 监控代理池状态...\n", style="blue")
        
        # 保持主程序运行
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        console.print("\n🛑 正在停止代理池...\n", style="yellow")
        scheduler.stop()
        console.print("✅ 代理池已停止\n", style="green")
    except Exception as e:
        logger.error(f"代理池启动失败: {e}")
        console.print(f"❌ 代理池启动失败: {e}\n", style="red")
        import traceback
        traceback.print_exc()
