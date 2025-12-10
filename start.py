# 启动脚本，使用两个线程分别运行API服务器和爬取进程

from proxy_pool.app import create_app
from proxy_pool.scheduler.proxy_scheduler import ProxyScheduler
import threading
import time
from proxy_pool.utils.log_config import logger, console


def run_api():
    """运行API服务器"""
    try:
        from proxy_pool.settings import HOST, PORT, DEBUG
        app = create_app()
        
        logger.info(f"📡 Flask API服务器正在启动... (http://{HOST}:{PORT})")
        console.print(f"📡 Flask API服务器正在启动... (http://{HOST}:{PORT})")
        
        # 启动服务器
        console.print(f"✅ Flask API服务器启动成功！(http://{HOST}:{PORT})")
        console.print(f"💡 服务器配置: DEBUG={DEBUG}, HOST={HOST}, PORT={PORT}")
        console.print(f"📢 API服务器已准备好接受请求")
        
        app.run(host=HOST, port=PORT, debug=DEBUG)
    except Exception as e:
        logger.error(f"❌ Flask API服务器启动失败: {e}")
        console.print(f"❌ Flask API服务器启动失败: {e}")
        import traceback
        traceback.print_exc()


def run_scheduler():
    """运行爬取调度器"""
    try:
        logger.info("正在启动代理爬取调度器...")
        console.print("🕒 正在启动代理爬取调度器...", style="blue")
        # 创建调度器实例
        local_scheduler = ProxyScheduler()
        local_scheduler.start()
        logger.info("代理爬取调度器启动成功")
        console.print("✅ 代理爬取调度器启动成功", style="green")
        # 保持线程运行
        while True:
            time.sleep(1)
    except Exception as e:
        logger.error(f"代理爬取调度器启动失败: {e}")
        console.print(f"❌ 代理爬取调度器启动失败: {e}", style="red")
        import traceback
        traceback.print_exc()


def main():
    """主函数"""
    console.print("========================================", style="bold white")
    console.print("         Proxy Pool 启动中...          ", style="bold white")
    console.print("========================================", style="bold white")
    
    # 创建并启动爬取调度器线程
    scheduler_thread = threading.Thread(target=run_scheduler, name="Scheduler-Thread")
    scheduler_thread.daemon = True  # 设置为守护线程，主程序退出时自动终止
    scheduler_thread.start()
    
    # 等待调度器线程启动
    time.sleep(1)
    
    # 检查调度器线程是否正常运行
    if not scheduler_thread.is_alive():
        logger.error("爬取调度器线程启动失败")
        console.print("❌ 爬取调度器线程启动失败", style="red")
        return
    else:
        logger.info("爬取调度器线程启动成功")
        console.print("✅ 爬取调度器线程启动成功", style="green")
    
    # 创建并启动API服务器线程
    console.print("========================================", style="bold white")
    console.print("         正在启动API服务器...          ", style="bold white")
    console.print("========================================", style="bold white")
    
    api_thread = threading.Thread(target=run_api, name="API-Thread")
    api_thread.daemon = True  # 设置为守护线程，主程序退出时自动终止
    api_thread.start()
    
    # 等待API服务器线程启动
    time.sleep(1)
    
    # 检查API服务器线程是否正常运行
    if not api_thread.is_alive():
        logger.error("API服务器线程启动失败")
        console.print("❌ API服务器线程启动失败", style="red")
    else:
        logger.info("API服务器线程启动成功")
        console.print("✅ API服务器线程启动成功", style="green")
    
    # 主线程保持运行，用于显示动态面板
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        console.print("\n========================================", style="bold white")
        console.print("         Proxy Pool 正在停止...        ", style="bold white")
        console.print("========================================", style="bold white")
    finally:
        logger.info("Proxy Pool 已停止！")
        console.print("========================================", style="bold white")
        console.print("         Proxy Pool 已停止！           ", style="bold white")
        console.print("========================================", style="bold white")


if __name__ == "__main__":
    main()
