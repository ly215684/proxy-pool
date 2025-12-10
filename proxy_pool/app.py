# Flask应用主文件

from flask import Flask
from .api.routes import api_bp
from .settings import HOST, PORT, DEBUG


# 创建Flask应用实例
def create_app():
    """创建并配置Flask应用"""
    app = Flask(__name__)
    
    # 注册API蓝图
    app.register_blueprint(api_bp)
    
    return app


# 如果直接运行此文件，启动Flask应用
if __name__ == "__main__":
    app = create_app()
    app.run(host=HOST, port=PORT, debug=DEBUG)
