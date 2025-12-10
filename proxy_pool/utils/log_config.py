# 日志配置模块
import logging
import sys
from rich.logging import RichHandler
from rich.console import Console

# 创建控制台对象，用于rich输出
console = Console()

# 自定义过滤器，只允许验证队列进度和爬取开始/结束信息显示在控制台
class ProgressFilter(logging.Filter):
    def filter(self, record):
        message = record.getMessage()
        # 允许验证队列进度信息
        if "队列状态" in message or "已验证代理数" in message:
            return True
        # 允许爬取开始和结束信息
        if "爬取工作线程开始执行" in message or "爬取工作线程执行结束" in message:
            return True
        # 允许爬取任务开始和结束信息
        if "开始执行代理爬取任务" in message or "代理爬取任务结束" in message:
            return True
        # 允许爬取调度器启动和停止信息
        if "正在启动代理爬取调度器" in message or "代理爬取调度器已停止" in message:
            return True
        # 不显示爬取进度信息
        if "总爬取进度" in message or "爬取 " in message and " 个 " in message:
            return False
        # 允许CRITICAL级别日志
        if record.levelno >= logging.CRITICAL:
            return True
        # 默认不显示
        return False

# 配置日志系统
from logging.handlers import TimedRotatingFileHandler
import os

def setup_logging():
    # 创建日志记录器
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    
    # 创建定时轮转文件处理器，按天轮转，保留最近1天的日志
    log_file = 'log.txt'
    file_handler = TimedRotatingFileHandler(
        log_file,               # 日志文件名
        when='D',               # 按天轮转
        interval=1,             # 轮转间隔为1天
        backupCount=0,          # 保留最近1天的日志（0表示只保留当前和昨天的日志）
        encoding='utf-8',       # 编码格式
        delay=False,            # 立即创建文件
        utc=False               # 使用本地时间
    )
    file_handler.setLevel(logging.INFO)
    
    # 创建rich处理器，用于控制台输出（只显示进度相关信息）
    rich_handler = RichHandler(console=console, show_time=False, show_level=False, show_path=False)
    rich_handler.setLevel(logging.INFO)  # 接收INFO及以上级别日志
    rich_handler.addFilter(ProgressFilter())  # 添加过滤器，只显示进度相关信息
    
    # 定义日志格式
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    
    # 清除现有的处理器
    if logger.handlers:
        logger.handlers.clear()
    
    # 添加处理器
    logger.addHandler(file_handler)
    logger.addHandler(rich_handler)
    
    # 禁止urllib3等库的警告信息输出到控制台
    for lib in ['urllib3', 'werkzeug']:
        lib_logger = logging.getLogger(lib)
        lib_logger.setLevel(logging.WARNING)
        lib_logger.propagate = True
    
    return logger

# 获取日志记录器
logger = setup_logging()
