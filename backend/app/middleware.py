import time
import logging
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from app.config import get_settings

logger = logging.getLogger("qx-classroom")
settings = get_settings()


class CORSMiddleware(BaseHTTPMiddleware):
    """跨域资源共享中间件"""

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)

        origin = request.headers.get("origin", "")
        allowed_origins = settings.BACKEND_CORS_ORIGINS

        # 如果请求来源在允许列表中，设置 CORS 响应头
        if origin in allowed_origins:
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Access-Control-Allow-Credentials"] = "true"
            response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH"
            response.headers["Access-Control-Allow-Headers"] = (
                "Authorization, Content-Type, X-Requested-With, Accept"
            )

        return response


class LoggingMiddleware(BaseHTTPMiddleware):
    """请求日志中间件，记录每个请求的方法、路径和耗时"""

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()

        # 记录请求开始
        logger.info(
            "请求开始: %s %s",
            request.method,
            request.url.path,
        )

        response = await call_next(request)

        # 计算请求耗时
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(round(process_time, 4))

        # 记录请求完成
        logger.info(
            "请求完成: %s %s -> %d (%.4fs)",
            request.method,
            request.url.path,
            response.status_code,
            process_time,
        )

        return response
