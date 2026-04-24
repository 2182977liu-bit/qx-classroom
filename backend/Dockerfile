# ============================================
# 多阶段构建 Dockerfile - 青心·课堂后端服务
# ============================================

# ---------- 基础阶段 ----------
FROM python:3.12-slim AS base

# 设置环境变量，避免 Python 生成 .pyc 文件，并启用无缓冲输出
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 安装系统依赖：编译扩展和 PostgreSQL 客户端库
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 创建工作目录
WORKDIR /app

# 先复制依赖文件，利用 Docker 层缓存
COPY requirements/base.txt .

# 安装基础 Python 依赖
RUN pip install --no-cache-dir -r base.txt

# ---------- 开发阶段 ----------
FROM base AS development

# 安装开发依赖（包含测试、代码检查工具）
COPY requirements/dev.txt .
RUN pip install --no-cache-dir -r dev.txt

# 暴露开发服务器端口
EXPOSE 8000

# 开发环境使用 uvicorn 热重载
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# ---------- 生产阶段 ----------
FROM base AS production

# 安装生产依赖（包含 gunicorn）
COPY requirements/prod.txt .
RUN pip install --no-cache-dir -r prod.txt

# 创建非 root 用户，提升安全性
RUN groupadd -r appuser && useradd -r -g appuser -d /app -s /sbin/nologin appuser

# 复制项目代码
COPY . .

# 创建上传目录并设置权限
RUN mkdir -p /app/uploads && chown -R appuser:appuser /app

# 切换到非 root 用户
USER appuser

# 暴露生产端口
EXPOSE 8000

# 使用 gunicorn + uvicorn workers 启动生产服务
CMD ["gunicorn", "app.main:app", \
     "-k", "uvicorn.workers.UvicornWorker", \
     "-w", "4", \
     "-b", "0.0.0.0:8000", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]
