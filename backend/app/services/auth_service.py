"""用户认证服务模块。

提供用户注册、登录认证和令牌生成等业务逻辑。
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.user import UserCreate, Token
from app.utils.security import (
    get_password_hash,
    verify_password,
    create_access_token,
)
from app.exceptions import BadRequestError, UnauthorizedError


async def register_user(db: AsyncSession, user_data: UserCreate) -> User:
    """注册新用户。

    检查邮箱是否已被注册，对密码进行哈希处理后创建新用户。

    Args:
        db: 异步数据库会话。
        user_data: 用户注册数据，包含邮箱、密码和显示名称。

    Returns:
        新创建的用户对象。

    Raises:
        BadRequestError: 邮箱已被注册时抛出。
    """
    # 检查邮箱唯一性
    stmt = select(User).where(User.email == user_data.email)
    result = await db.execute(stmt)
    existing_user = result.scalar_one_or_none()
    if existing_user:
        raise BadRequestError(detail="该邮箱已被注册")

    # 创建用户
    user = User(
        email=user_data.email,
        password_hash=get_password_hash(user_data.password),
        display_name=user_data.display_name,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return user


async def authenticate_user(db: AsyncSession, email: str, password: str) -> User:
    """验证用户登录凭证。

    根据邮箱查找用户，校验密码是否正确。

    Args:
        db: 异步数据库会话。
        email: 用户邮箱。
        password: 用户输入的明文密码。

    Returns:
        认证通过的用户对象。

    Raises:
        UnauthorizedError: 邮箱不存在或密码错误时抛出。
    """
    stmt = select(User).where(User.email == email)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise UnauthorizedError(detail="邮箱或密码错误")

    if not verify_password(password, user.password_hash):
        raise UnauthorizedError(detail="邮箱或密码错误")

    if not user.is_active:
        raise UnauthorizedError(detail="账户已被禁用")

    return user


def create_token_for_user(user: User) -> Token:
    """为用户生成 JWT 访问令牌。

    Args:
        user: 已认证的用户对象。

    Returns:
        包含 access_token 和 token_type 的令牌对象。
    """
    access_token = create_access_token(data={"sub": str(user.id), "username": user.display_name})
    return Token(access_token=access_token)
