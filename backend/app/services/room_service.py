"""教室服务模块。

提供教室的创建、查询、关闭等业务逻辑，包含"下课即焚"功能。
"""

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.room import Room
from app.models.interaction import Interaction
from app.schemas.room import RoomCreate
from app.utils.security import generate_room_code
from app.exceptions import NotFoundError, ForbiddenError, BadRequestError


async def create_room(db: AsyncSession, teacher_id: str, room_data: RoomCreate) -> Room:
    """创建新教室。

    自动生成6位房间码，关联到指定教师。

    Args:
        db: 异步数据库会话。
        teacher_id: 创建教室的教师 ID。
        room_data: 教室创建数据，包含标题、学科和最大学生人数。

    Returns:
        新创建的教室对象。
    """
    # 生成唯一的房间码
    room_code = await _generate_unique_room_code(db)

    room = Room(
        teacher_id=UUID(teacher_id),
        room_code=room_code,
        title=room_data.title,
        subject=room_data.subject,
        max_students=room_data.max_students,
    )
    db.add(room)
    await db.flush()
    await db.refresh(room)
    return room


async def _generate_unique_room_code(db: AsyncSession) -> str:
    """生成全局唯一的房间码。

    如果生成的房间码与已有房间码冲突，则重新生成。

    Args:
        db: 异步数据库会话。

    Returns:
        唯一的6位房间码。
    """
    max_attempts = 10
    for _ in range(max_attempts):
        code = generate_room_code()
        stmt = select(Room).where(Room.room_code == code)
        result = await db.execute(stmt)
        existing = result.scalar_one_or_none()
        if not existing:
            return code
    raise BadRequestError(detail="无法生成唯一房间码，请稍后重试")


async def get_room_by_code(db: AsyncSession, room_code: str) -> Room | None:
    """根据房间码获取教室。

    Args:
        db: 异步数据库会话。
        room_code: 6位房间码。

    Returns:
        教室对象，未找到时返回 None。
    """
    stmt = select(Room).where(Room.room_code == room_code)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_room_by_id(db: AsyncSession, room_id: str) -> Room | None:
    """根据教室 ID 获取教室。

    Args:
        db: 异步数据库会话。
        room_id: 教室 UUID。

    Returns:
        教室对象，未找到时返回 None。
    """
    stmt = select(Room).where(Room.id == UUID(room_id))
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_teacher_rooms(db: AsyncSession, teacher_id: str) -> list[Room]:
    """获取教师创建的所有教室列表。

    Args:
        db: 异步数据库会话。
        teacher_id: 教师 UUID。

    Returns:
        教室对象列表，按创建时间倒序排列。
    """
    stmt = (
        select(Room)
        .where(Room.teacher_id == UUID(teacher_id))
        .order_by(Room.created_at.desc())
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def close_room(db: AsyncSession, room_id: str, teacher_id: str) -> Room:
    """关闭教室并删除所有互动记录（下课即焚）。

    将教室状态设为 closed，记录关闭时间，并删除该教室下的所有互动数据。

    Args:
        db: 异步数据库会话。
        room_id: 教室 UUID。
        teacher_id: 操作教师 UUID，用于权限校验。

    Returns:
        已关闭的教室对象。

    Raises:
        NotFoundError: 教室不存在时抛出。
        ForbiddenError: 操作者不是教室创建者时抛出。
        BadRequestError: 教室已关闭时抛出。
    """
    room = await get_room_by_id(db, room_id)
    if not room:
        raise NotFoundError(detail="教室不存在")

    if str(room.teacher_id) != teacher_id:
        raise ForbiddenError(detail="只有教室创建者才能关闭教室")

    if room.status == "closed":
        raise BadRequestError(detail="教室已关闭")

    # 设置关闭状态和时间
    room.status = "closed"
    room.closed_at = datetime.now(timezone.utc)

    # 下课即焚：删除该教室的所有互动记录
    stmt = delete(Interaction).where(Interaction.room_id == UUID(room_id))
    await db.execute(stmt)

    await db.flush()
    await db.refresh(room)
    return room


async def get_room_student_count(db: AsyncSession, room_id: str) -> int:
    """获取教室内的学生人数。

    通过统计该教室中不同 display_name 的数量来估算学生人数。

    Args:
        db: 异步数据库会话。
        room_id: 教室 UUID。

    Returns:
        教室内的学生人数。
    """
    stmt = (
        select(func.count(func.distinct(Interaction.display_name)))
        .where(Interaction.room_id == UUID(room_id))
    )
    result = await db.execute(stmt)
    return result.scalar() or 0
