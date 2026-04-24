"""WebSocket 认证模块。

提供 WebSocket 连接的令牌验证和房间权限校验功能，
确保只有经过认证的用户才能建立 WebSocket 连接并加入有效房间。
"""

import logging
from typing import Any

from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.room import Room

logger = logging.getLogger(__name__)

settings = get_settings()
ALGORITHM = "HS256"


async def verify_ws_token(token: str) -> dict[str, Any] | None:
    """验证 WebSocket 连接的 JWT 令牌。

    解码并验证令牌的有效性，返回令牌载荷中的用户信息。
    与 HTTP 接口的令牌验证不同，此方法在验证失败时返回 None
    而非抛出异常，以便 WebSocket 端点自行决定如何处理。

    Args:
        token: 待验证的 JWT 令牌字符串。

    Returns:
        验证成功时返回令牌载荷字典（包含 user_id、username 等），
        验证失败时返回 None。
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError as e:
        logger.warning("WebSocket 令牌验证失败: %s", e)
        return None


async def verify_room_code(room_code: str, db: AsyncSession) -> Room | None:
    """验证房间码并查询对应的房间信息。

    根据房间码在数据库中查找房间，并检查房间状态是否为活跃状态。
    只有活跃的房间才允许 WebSocket 连接。

    Args:
        room_code: 6位房间码字符串。
        db: 异步数据库会话。

    Returns:
        验证成功时返回 Room 模型实例，房间不存在或已关闭时返回 None。
    """
    stmt = select(Room).where(Room.room_code == room_code)
    result = await db.execute(stmt)
    room = result.scalar_one_or_none()

    if room is None:
        logger.warning("房间码 %s 对应的房间不存在", room_code)
        return None

    if room.status != "active":
        logger.warning("房间 %s (码: %s) 状态为 %s，不允许连接", room.id, room_code, room.status)
        return None

    return room
