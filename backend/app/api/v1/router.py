"""V1 版本 API 路由聚合模块。

将所有 V1 版本的子路由注册到统一的 API 路由器中。
"""

from fastapi import APIRouter
from app.api.v1 import auth, users, rooms, presentations, interactions

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(users.router, prefix="/users", tags=["用户"])
api_router.include_router(rooms.router, prefix="/rooms", tags=["课堂"])
api_router.include_router(presentations.router, prefix="/presentations", tags=["课件"])
api_router.include_router(interactions.router, prefix="/rooms", tags=["互动"])
