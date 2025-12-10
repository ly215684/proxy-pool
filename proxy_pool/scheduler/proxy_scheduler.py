# 定时任务模块

from apscheduler.schedulers.background import BackgroundScheduler
import threading
import time
import queue
from typing import Optional
from rich.live import Live
from rich.panel import Panel
from ..fetcher.proxy_fetcher import ProxyFetcher
from ..validator.proxy_validator import ProxyValidator
from ..db.mongodb import db_client
from ..settings import CHECK_POOL_SIZE_INTERVAL,FETCH_INTERVAL, VERIFY_INTERVAL, POOL_SIZE_MIN, MAX_FAIL_COUNT, VERIFY_THREADS, QUEUE_MAX_SIZE, QUEUE_FULL_STRATEGY, QUEUE_WAIT_TIMEOUT
from ..utils.log_config import logger, console


class ProxyScheduler:
    """代理定时任务调度器，用于自动爬取和验证代理"""
    
    def __init__(self):
        # 创建爬取器实例，不再传递全局代理参数，让每个爬取器使用自己的代理配置
        self.fetcher = ProxyFetcher()
        self.validator = ProxyValidator()
        self.running = False
        # 创建APScheduler实例
        self.scheduler = BackgroundScheduler()
        # 创建代理队列，用于存储待验证的代理
        self.proxy_queue = queue.Queue(maxsize=QUEUE_MAX_SIZE)  # 队列最大容量
        # 验证线程池
        self.verify_threads = []
        # 验证计数
        self.verified_count = 0
        # 爬取总数计数
        self.total_fetched_count = 0
        # 显示线程
        self.display_thread = None
    
    def _verify_worker(self):
        """验证工作线程，从队列中取出代理进行验证"""
        while self.running:
            try:
                # 从队列中获取代理，设置超时时间
                proxy = self.proxy_queue.get(timeout=1)
                try:
                    # 验证单个代理
                    verified_proxy = self.validator.verify_proxy(proxy)
                    # 如果代理有效，保存到数据库
                    if verified_proxy['is_valid']:
                        success_count = db_client.add_proxies([verified_proxy])
                        if success_count > 0:
                            logger.info(f"成功保存验证通过的代理: {proxy['ip']}:{proxy['port']}")
                except Exception as e:
                    logger.error(f"验证代理 {proxy['ip']}:{proxy['port']} 失败: {e}")
                finally:
                    # 标记任务完成
                    self.proxy_queue.task_done()
                    # 更新已验证计数
                    self.verified_count += 1
            except queue.Empty:
                # 队列为空，继续循环
                continue
            except Exception as e:
                logger.error(f"验证工作线程出错: {e}")
                continue
    
    def _display_worker(self):
        """显示工作线程，动态显示队列情况和已验证代理数"""
        console.print("📊 显示工作线程已启动", style="cyan")
        
        try:
            # 使用Live组件实现动态更新，直接输出到控制台而不经过日志系统
            with Live(console=console, refresh_per_second=2) as live:
                while self.running:
                    queue_size = self.proxy_queue.qsize()
                    verified_count = self.verified_count
                    
                    # 构建面板内容
                    content = f"""
队列状态: [{queue_size}/{QUEUE_MAX_SIZE}] ({queue_size/QUEUE_MAX_SIZE*100:.1f}%)
已验证代理数: {verified_count}
当前爬取总数: {self.total_fetched_count}
验证线程数: {len(self.verify_threads)} 个
"""
                    
                    # 创建面板并更新
                    panel = Panel(content, title="代理池状态", border_style="blue")
                    live.update(panel)
                    
                    time.sleep(0.5)
        except Exception as e:
            console.print(f"❌ 显示工作线程出错: {e}", style="red")
            import traceback
            traceback.print_exc()
        finally:
            console.print("📊 显示工作线程已结束", style="cyan")
    
    def _fetch_worker(self):
        """爬取工作线程，爬取代理并放入队列进行验证"""
        logger.info("爬取工作线程开始执行")
        
        try:
            # 爬取所有代理源（生成器形式）
            fetched_count = 0
            new_proxies_count = 0
            
            # 直接迭代生成器，边爬取边放入队列
            for proxy in self.fetcher.fetch_all():
                fetched_count += 1
                self.total_fetched_count += 1
                
                # 检查代理是否已存在于数据库中且格式有效
                if proxy.get("ip") and proxy.get("port"):
                    if not db_client.exists_proxy(proxy["ip"], proxy["port"]):
                        # 将新代理放入队列进行验证
                        try:
                            if QUEUE_FULL_STRATEGY == "wait":
                                # 等待队列有空间
                                self.proxy_queue.put(proxy, timeout=QUEUE_WAIT_TIMEOUT)
                                new_proxies_count += 1
                            elif QUEUE_FULL_STRATEGY == "drop_newest":
                                # 如果队列满了，删除最旧的代理
                                if self.proxy_queue.full():
                                    self.proxy_queue.get()
                                self.proxy_queue.put(proxy)
                                new_proxies_count += 1
                            else:
                                # 默认策略：非阻塞放入，队列满了就丢弃
                                self.proxy_queue.put_nowait(proxy)
                                new_proxies_count += 1
                        except queue.Full:
                            logger.warning("代理队列已满，丢弃新爬取的代理")
            
            logger.info(f"爬取到 {fetched_count} 个代理，其中 {new_proxies_count} 个新代理已放入验证队列")
        except Exception as e:
            logger.error(f"爬取工作线程出错: {e}", exc_info=True)
        finally:
            logger.info("爬取工作线程执行结束")
    
    def fetch_proxies(self):
        """爬取代理任务"""
        logger.info("开始执行代理爬取任务")
        
        # 创建并启动爬取线程
        fetch_thread = threading.Thread(target=self._fetch_worker)
        fetch_thread.daemon = True
        fetch_thread.start()
        
        # 等待爬取线程完成
        fetch_thread.join()
        
        logger.info("代理爬取任务结束")
    
    def verify_proxies(self):
        """验证代理任务 - 验证数据库中已有的代理"""
        logger.info("开始执行数据库代理验证任务")
        
        # 获取所有代理
        all_proxies = db_client.get_proxies()
        total_count = len(all_proxies)
        
        if total_count > 0:
            logger.info(f"开始验证数据库中的 {total_count} 个代理")
            
            # 验证所有代理
            verified_proxies = self.validator.verify_proxies(all_proxies)
            
            # 分离需要更新和需要删除的代理
            update_proxies = []  # 需要更新的代理（包括验证成功和失败但未达到最大失败次数的）
            delete_proxies = []  # 需要删除的代理（验证失败且达到最大失败次数）
            
            for proxy in verified_proxies:
                if proxy['is_valid']:
                    # 验证成功，更新代理信息
                    update_proxies.append(proxy)
                else:
                    # 验证失败，检查失败次数
                    fail_count = proxy.get('fail_count', 0)
                    if fail_count >= MAX_FAIL_COUNT:
                        # 失败次数达到上限，标记为删除
                        delete_proxies.append(proxy)
                    else:
                        # 失败次数未达到上限，仅更新代理信息
                        update_proxies.append(proxy)
            
            # 更新数据库中需要更新的代理
            success_count = db_client.update_proxies(update_proxies)
            logger.info(f"成功更新 {success_count} 个代理信息")
            
            # 删除验证失败且达到最大失败次数的代理
            deleted_count = 0
            for proxy in delete_proxies:
                if db_client.delete_proxy(proxy['ip'], proxy['port']):
                    deleted_count += 1
            logger.info(f"删除了 {deleted_count} 个连续失败 {MAX_FAIL_COUNT} 次的代理")
            
            # 统计可用代理数量
            valid_count = db_client.count_proxies(is_valid=True)
            logger.info(f"当前可用代理数量: {valid_count}")
            
            # 如果可用代理数量低于最小值，立即触发爬取
            if valid_count < POOL_SIZE_MIN:
                logger.info(f"可用代理数量低于最小值 {POOL_SIZE_MIN}，立即触发爬取")
                self.fetch_proxies()
        else:
            logger.info("代理池为空，立即触发爬取")
            self.fetch_proxies()
        
        logger.info("数据库代理验证任务结束")
    
    def check_pool_size(self):
        """检查代理池大小，如果低于最小值则触发爬取"""
        valid_count = db_client.count_proxies(is_valid=True)
        if valid_count < POOL_SIZE_MIN:
            logger.info(f"代理池大小检查：可用代理 {valid_count} 个，低于最小值 {POOL_SIZE_MIN}，触发爬取")
            self.fetch_proxies()
    
    def start(self):
        """启动定时任务"""
        if self.running:
            console.print("[yellow]定时任务已经在运行中[/yellow]")
            return
        
        self.running = True
        
        # 创建验证工作线程
        logger.info(f"启动 {VERIFY_THREADS} 个验证工作线程")
        console.print(f"[green]启动 {VERIFY_THREADS} 个验证工作线程[/green]")
        
        for _ in range(VERIFY_THREADS):
            verify_thread = threading.Thread(target=self._verify_worker)
            verify_thread.daemon = True
            verify_thread.start()
            self.verify_threads.append(verify_thread)
        
        # 启动显示线程（设置为非守护线程，确保退出时能正确清理Live组件）
        self.display_thread = threading.Thread(target=self._display_worker)
        self.display_thread.daemon = False
        self.display_thread.start()
        
        # 设置定时任务 - 使用APScheduler
        self.scheduler.add_job(self.fetch_proxies, 'interval', seconds=FETCH_INTERVAL, id='fetch_proxies')
        self.scheduler.add_job(self.verify_proxies, 'interval', seconds=VERIFY_INTERVAL, id='verify_proxies')
        self.scheduler.add_job(self.check_pool_size, 'interval', seconds=CHECK_POOL_SIZE_INTERVAL, id='check_pool_size')  # 每5分钟检查一次代理池大小
        
        # 立即执行一次爬取
        self.fetch_proxies()
        
        # 启动APScheduler
        self.scheduler.start()
        
        logger.info("代理定时任务已启动")
        console.print("[bold green]代理定时任务已启动[/bold green]")
        console.print(f"- [blue]代理爬取间隔[/blue]：{FETCH_INTERVAL} 秒")
        console.print(f"- [blue]数据库代理验证间隔[/blue]：{VERIFY_INTERVAL} 秒")
        console.print(f"- [blue]代理池最小数量[/blue]：{POOL_SIZE_MIN} 个")
        console.print(f"- [blue]验证工作线程数[/blue]：{VERIFY_THREADS} 个")
    
    def stop(self):
        """停止定时任务"""
        if not self.running:
            console.print("[yellow]定时任务已经停止[/yellow]")
            return
        
        self.running = False
        
        # 停止APScheduler
        self.scheduler.shutdown()
        
        # 等待所有验证工作线程完成
        for thread in self.verify_threads:
            if thread.is_alive():
                thread.join(timeout=1)
        self.verify_threads.clear()
        
        # 等待显示线程完成
        if self.display_thread:
            self.display_thread.join(timeout=1)
            self.display_thread = None
        
        # 清空队列
        while not self.proxy_queue.empty():
            try:
                self.proxy_queue.get_nowait()
                self.proxy_queue.task_done()
            except queue.Empty:
                break
        
        logger.info("代理定时任务已停止")
        console.print("[bold red]代理定时任务已停止[/bold red]")
    

    
    def status(self) -> str:
        """获取定时任务状态"""
        return "运行中" if self.running else "已停止"


# 创建全局调度器实例（仅用于API接口调用，不自动启动）
scheduler = None

def get_scheduler():
    """获取调度器实例，单例模式"""
    global scheduler
    if scheduler is None:
        scheduler = ProxyScheduler()
    return scheduler
