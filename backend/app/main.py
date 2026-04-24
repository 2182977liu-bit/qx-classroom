"""青心·课堂 - FastAPI 应用入口"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import get_settings
from app.api.v1.router import api_router
from app.websocket.handlers import handle_room_websocket
from app.database import engine
from app.exceptions import global_exception_handler
from app.filters.sensitive_filter import sensitive_filter
from app.filters.word_loader import load_sensitive_words
from fastapi import WebSocket, WebSocketDisconnect, Query

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时：加载敏感词库
    load_sensitive_words(settings)
    yield
    # 关闭时：清理资源
    await engine.dispose()

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="青心·课堂 - 专为中小学教师设计的课堂教学公益平台 API",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局异常处理
app.add_exception_handler(Exception, global_exception_handler)

# 注册 API 路由
app.include_router(api_router, prefix="/api/v1")

# WebSocket 端点
@app.websocket("/ws/room/{room_id}")
async def room_websocket(websocket: WebSocket, room_id: str, token: str = Query(default="")):
    """课堂房间 WebSocket 端点"""
    await handle_room_websocket(websocket, room_id, token)

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "ok", "service": settings.PROJECT_NAME}
