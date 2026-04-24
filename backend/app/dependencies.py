from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from app.config import get_settings
from app.database import AsyncSessionLocal
from sqlalchemy.ext.asyncio import AsyncSession
from app.exceptions import UnauthorizedError

settings = get_settings()
security = HTTPBearer()

# JWT 算法和密钥
ALGORITHM = "HS256"


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> dict:
    """
    从 Authorization 请求头中解析 JWT Token，获取当前用户信息。

    返回用户信息字典，包含 user_id、username 等字段。
    Token 无效或过期时抛出 UnauthorizedError。
    """
    token = credentials.credentials

    try:
        # 解码 JWT Token
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])

        # 从 payload 中提取用户标识
        user_id: str | None = payload.get("sub")
        username: str | None = payload.get("username")

        if user_id is None:
            raise UnauthorizedError(detail="无效的认证令牌：缺少用户标识")

        return {
            "user_id": user_id,
            "username": username,
        }

    except JWTError as e:
        raise UnauthorizedError(detail=f"认证令牌无效或已过期: {e}")


async def get_current_user_optional(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        HTTPBearer(auto_error=False)
    ),
) -> dict | None:
    """
    可选的用户认证依赖，未提供 Token 时返回 None 而非抛出异常。
    适用于部分接口既支持登录用户也支持匿名访问的场景。
    """
    if credentials is None:
        return None

    try:
        return await get_current_user(credentials)
    except UnauthorizedError:
        return None


async def get_db_session() -> AsyncSession:
    """获取数据库会话的依赖注入函数"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
