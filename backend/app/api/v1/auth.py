"""用户认证路由模块。

提供用户注册和登录的 API 端点。
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.user import UserCreate, UserLogin, UserResponse, Token
from app.schemas.common import APIResponse
from app.services import auth_service

router = APIRouter()


@router.post("/register", response_model=APIResponse[UserResponse], summary="用户注册")
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
):
    """注册新用户。

    接收邮箱、密码和显示名称，创建新用户账户。
    邮箱必须唯一，密码至少6位。
    """
    user = await auth_service.register_user(db, user_data)
    return APIResponse(data=UserResponse.model_validate(user))


@router.post("/login", response_model=APIResponse[Token], summary="用户登录")
async def login(
    user_data: UserLogin,
    db: AsyncSession = Depends(get_db),
):
    """用户登录。

    接收邮箱和密码，验证通过后返回 JWT 访问令牌。
    """
    user = await auth_service.authenticate_user(db, user_data.email, user_data.password)
    token = auth_service.create_token_for_user(user)
    return APIResponse(data=token)
