# 使用官方Python基础镜像
FROM python:3.13-slim

# 设置工作目录
WORKDIR /app

# 复制项目文件
COPY . /app

# 安装依赖
RUN pip install --no-cache-dir -r requirements.txt

# # 暴露API端口
# EXPOSE 5000

# 设置启动命令
CMD ["python", "start_simple.py"]
# CMD ["python", "start.py"]