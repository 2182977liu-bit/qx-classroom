"""用户路由模块。

提供获取和更新当前用户信息的 API 端点。
"""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.user import UserResponse
from app.schemas.common import APIResponse
from app.exceptions import NotFoundError

router = APIRouter()


@router.get("/me", response_model=APIResponse[UserResponse], summary="获取当前用户信息")
async def get_me(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取当前登录用户的详细信息。

    需要携带有效的 JWT 令牌。
    """
    user_id = current_user["user_id"]
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise NotFoundError(detail="用户不存在")

    return APIResponse(data=UserResponse.model_validate(user))


@router.put("/me", response_model=APIResponse[UserResponse], summary="更新当前用户信息")
async def update_me(
    display_name: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """更新当前用户的显示名称。

    需要携带有效的 JWT 令牌。
    """
    user_id = current_user["user_id"]
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise NotFoundError(detail="用户不存在")

    user.display_name = display_name
    await db.flush()
    await db.refresh(user)

    return APIResponse(data=UserResponse.model_validate(user))
