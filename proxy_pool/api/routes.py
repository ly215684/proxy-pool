# Flask API路由模块

from flask import Blueprint, jsonify, request
from ..fetcher.proxy_fetcher import ProxyFetcher
from ..validator.proxy_validator import ProxyValidator
from ..db.mongodb import db_client
from ..settings import (HTTP_TEST_URL, HTTPS_TEST_URL, VERIFY_TIMEOUT, 
                         MAX_FAIL_COUNT, FETCH_INTERVAL, VERIFY_INTERVAL, 
                         POOL_SIZE_MIN, VERIFY_THREADS, QUEUE_MAX_SIZE, 
                         QUEUE_FULL_STRATEGY, QUEUE_WAIT_TIMEOUT)


# 创建API蓝图
api_bp = Blueprint("api", __name__)


@api_bp.route("/", methods=["GET"])
def index():
    """API首页，返回API说明"""
    return jsonify({
        "message": "Proxy Pool API",
        "endpoints": {
            "/get": "获取单个代理",
            "/get/<int:count>": "获取多个代理",
            "/get/<protocol>": "获取指定协议的代理",
            "/get/<protocol>/<int:count>": "获取指定协议的多个代理",
            "/count": "获取代理池统计信息",
            "/fetch": "手动触发代理爬取",
            "/verify": "手动触发代理验证"
        }
    })


@api_bp.route("/get", methods=["GET"])
def get_proxy():
    """获取单个代理"""
    # 获取查询参数
    protocol = request.args.get("protocol", "").lower()
    
    # 获取代理
    proxies = db_client.get_valid_proxies(protocol, limit=1)
    
    if proxies:
        proxy = proxies[0]
        # 移除内部字段
        proxy.pop("_id", None)
        proxy.pop("create_time", None)
        return jsonify(proxy)
    else:
        return jsonify({"error": "No valid proxies available"}), 404


@api_bp.route("/get/<int:count>", methods=["GET"])
def get_proxies(count):
    """获取多个代理"""
    # 获取查询参数
    protocol = request.args.get("protocol", "").lower()
    
    # 限制最大返回数量
    count = min(count, 100)
    
    # 获取代理
    proxies = db_client.get_valid_proxies(protocol, limit=count)
    
    # 移除内部字段
    for proxy in proxies:
        proxy.pop("_id", None)
        proxy.pop("create_time", None)
    
    return jsonify(proxies)


@api_bp.route("/get/<protocol>", methods=["GET"])
def get_proxy_by_protocol(protocol):
    """获取指定协议的单个代理"""
    return get_proxy()


@api_bp.route("/get/<protocol>/<int:count>", methods=["GET"])
def get_proxies_by_protocol(protocol, count):
    """获取指定协议的多个代理"""
    return get_proxies(count)


@api_bp.route("/count", methods=["GET"])
def get_count():
    """获取代理池统计信息"""
    # 统计所有代理
    total = db_client.count_proxies()
    
    # 统计可用代理
    valid = db_client.count_proxies(is_valid=True)
    
    # 按协议统计
    protocols = ["http", "https", "socks4", "socks5"]
    protocol_counts = {}
    
    for protocol in protocols:
        protocol_counts[protocol] = {
            "total": db_client.count_proxies(protocol=protocol),
            "valid": db_client.count_proxies(protocol=protocol, is_valid=True)
        }
    
    return jsonify({
        "total": total,
        "valid": valid,
        "invalid": total - valid,
        "by_protocol": protocol_counts
    })


@api_bp.route("/fetch", methods=["GET"])
def fetch_proxies():
    """手动触发代理爬取"""
    import time
    import queue
    import threading
    
    fetcher = ProxyFetcher()
    validator = ProxyValidator()
    
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] API手动触发代理爬取任务开始")
    
    # 获取查询参数
    source = request.args.get("source", "")
    
    # 创建队列和结果队列
    proxy_queue = queue.Queue(maxsize=QUEUE_MAX_SIZE)
    result_queue = queue.Queue()
    
    # 爬取并将代理放入队列
    fetched_count = 0
    added_to_queue_count = 0
    
    if source:
        # 按指定源爬取
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 按指定源 {source} 爬取代理")
        proxy_generator = fetcher.fetch_by_source(source)
    else:
        # 爬取所有源
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 爬取所有代理源")
        proxy_generator = fetcher.fetch_all()
    
    # 直接迭代生成器，逐个处理代理
    for proxy in proxy_generator:
        fetched_count += 1
        try:
            if QUEUE_FULL_STRATEGY == "drop_new":
                # 队列满时丢弃新代理
                proxy_queue.put(proxy, block=False)
            elif QUEUE_FULL_STRATEGY == "wait":
                # 队列满时等待
                proxy_queue.put(proxy, block=True, timeout=QUEUE_WAIT_TIMEOUT)
            elif QUEUE_FULL_STRATEGY == "drop_old":
                # 队列满时丢弃最旧代理
                if proxy_queue.full():
                    # 移除最旧的代理
                    try:
                        old_proxy = proxy_queue.get_nowait()
                        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] API代理队列已满，移除最旧代理: {old_proxy['ip']}:{old_proxy['port']}")
                    except queue.Empty:
                        pass  # 理论上不会发生
                # 放入新代理
                proxy_queue.put_nowait(proxy)
            else:
                # 默认策略：丢弃新代理
                proxy_queue.put(proxy, block=False)
        except queue.Full:
            # 队列已满，根据策略处理
            if QUEUE_FULL_STRATEGY in ["drop_new", "wait"]:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] API代理队列已满，跳过代理: {proxy['ip']}:{proxy['port']}")
            continue
    
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 爬取完成，共获取 {fetched_count} 个代理")
    
    # 启动验证工作线程
    threads = []
    for _ in range(VERIFY_THREADS):
        thread = threading.Thread(target=_api_verify_worker, args=(validator, proxy_queue, result_queue))
        thread.daemon = True
        thread.start()
        threads.append(thread)
    
    # 等待所有代理处理完成
    proxy_queue.join()
    
    # 收集验证结果
    verified_proxies = []
    while not result_queue.empty():
        verified_proxies.append(result_queue.get())
    
    valid_proxies = [p for p in verified_proxies if p.get('is_valid', False)]
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 验证完成，可用代理 {len(valid_proxies)} 个")
    
    # 只保存验证通过的代理到数据库
    success_count = db_client.add_proxies(valid_proxies)
    
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] API手动触发代理爬取任务结束")
    return jsonify({
        "message": "Proxy fetch completed",
        "fetched": fetched_count,
        "verified": len(verified_proxies),
        "valid": len(valid_proxies),
        "added": success_count
    })


@api_bp.route("/verify", methods=["GET"])
def verify_proxies():
    """手动触发代理验证"""
    import time
    import queue
    import threading
    
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] API手动触发代理验证任务开始")
    
    # 获取所有代理
    all_proxies = db_client.get_proxies()
    
    if not all_proxies:
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] API手动触发代理验证任务结束：没有代理需要验证")
        return jsonify({"message": "No proxies to verify"}), 404
    
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 开始验证 {len(all_proxies)} 个代理")
    validator = ProxyValidator()
    
    # 创建队列和结果队列
    proxy_queue = queue.Queue(maxsize=QUEUE_MAX_SIZE)
    result_queue = queue.Queue()
    
    # 将代理放入队列
    for proxy in all_proxies:
        try:
            if QUEUE_FULL_STRATEGY == "drop_new":
                # 队列满时丢弃新代理
                proxy_queue.put(proxy, block=False)
            elif QUEUE_FULL_STRATEGY == "wait":
                # 队列满时等待
                proxy_queue.put(proxy, block=True, timeout=QUEUE_WAIT_TIMEOUT)
            elif QUEUE_FULL_STRATEGY == "drop_old":
                # 队列满时丢弃最旧代理
                if proxy_queue.full():
                    # 移除最旧的代理
                    try:
                        old_proxy = proxy_queue.get_nowait()
                        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] API代理队列已满，移除最旧代理: {old_proxy['ip']}:{old_proxy['port']}")
                    except queue.Empty:
                        pass  # 理论上不会发生
                # 放入新代理
                proxy_queue.put_nowait(proxy)
            else:
                # 默认策略：丢弃新代理
                proxy_queue.put(proxy, block=False)
        except queue.Full:
            # 队列已满，根据策略处理
            if QUEUE_FULL_STRATEGY in ["drop_new", "wait"]:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] API代理队列已满，跳过代理: {proxy['ip']}:{proxy['port']}")
            continue
    
    # 启动验证工作线程
    threads = []
    for _ in range(VERIFY_THREADS):
        thread = threading.Thread(target=_api_verify_worker, args=(validator, proxy_queue, result_queue))
        thread.daemon = True
        thread.start()
        threads.append(thread)
    
    # 等待所有代理处理完成
    proxy_queue.join()
    
    # 收集验证结果
    verified_proxies = []
    while not result_queue.empty():
        verified_proxies.append(result_queue.get())
    
    # 分离有效和无效代理
    valid_proxies = [p for p in verified_proxies if p.get('is_valid', False)]
    invalid_proxies = [p for p in verified_proxies if not p.get('is_valid', False)]
    
    # 更新数据库中的有效代理
    success_count = db_client.update_proxies(valid_proxies)
    
    # 直接删除所有验证失败的代理
    deleted_count = db_client.delete_invalid_proxies()
    
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] API手动触发代理验证任务结束")
    return jsonify({
        "message": "Proxy verify completed",
        "total": len(all_proxies),
        "valid": len(valid_proxies),
        "invalid": len(invalid_proxies),
        "updated": success_count,
        "deleted": deleted_count
    })


@api_bp.route("/delete", methods=["GET"])
def delete_proxy():
    """删除指定代理"""
    # 获取查询参数
    ip = request.args.get("ip", "")
    port = request.args.get("port", "")
    
    if not ip or not port:
        return jsonify({"error": "IP and port are required"}), 400
    
    # 删除代理
    deleted = db_client.delete_proxy(ip, port)
    
    if deleted:
        return jsonify({"message": "Proxy deleted successfully"})
    else:
        return jsonify({"error": "Proxy not found"}), 404
