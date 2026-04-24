"""互动服务模块。

提供课堂提问、投票等互动功能的业务逻辑，包括匿名提问、教师审核和投票统计。
"""

from uuid import UUID
from datetime import datetime, timezone

from sqlalchemy import select, func, case
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.interaction import Interaction
from app.models.room import Room
from app.schemas.interaction import QuestionSubmit, VoteSubmit
from app.exceptions import NotFoundError, BadRequestError


async def _generate_anonymous_name(db: AsyncSession, room_id: UUID) -> str:
    """为教室内的提问生成匿名显示名称。

    根据该教室已有的互动记录数量，生成类似 "学生1"、"学生2" 的名称。

    Args:
        db: 异步数据库会话。
        room_id: 教室 UUID。

    Returns:
        匿名显示名称字符串。
    """
    stmt = (
        select(func.count())
        .where(Interaction.room_id == room_id)
    )
    result = await db.execute(stmt)
    count = result.scalar() or 0
    return f"学生{count + 1}"


async def submit_question(
    db: AsyncSession,
    room_id: str,
    content: str,
) -> Interaction:
    """提交匿名课堂提问。

    自动生成匿名显示名称，创建状态为 pending 的提问记录。

    Args:
        db: 异步数据库会话。
        room_id: 教室 UUID。
        content: 提问内容文本。

    Returns:
        新创建的互动（提问）对象。

    Raises:
        NotFoundError: 教室不存在时抛出。
        BadRequestError: 教室已关闭时抛出。
    """
    room_uuid = UUID(room_id)

    # 验证教室存在且活跃
    room_stmt = select(Room).where(Room.id == room_uuid)
    room_result = await db.execute(room_stmt)
    room = room_result.scalar_one_or_none()
    if not room:
        raise NotFoundError(detail="教室不存在")
    if room.status == "closed":
        raise BadRequestError(detail="教室已关闭，无法提交提问")

    display_name = await _generate_anonymous_name(db, room_uuid)

    interaction = Interaction(
        room_id=room_uuid,
        content=content,
        type="question",
        status="pending",
        display_name=display_name,
    )
    db.add(interaction)
    await db.flush()
    await db.refresh(interaction)
    return interaction


async def get_room_questions(
    db: AsyncSession,
    room_id: str,
    status: str | None = None,
) -> list[Interaction]:
    """获取教室内的提问列表。

    Args:
        db: 异步数据库会话。
        room_id: 教室 UUID。
        status: 互动状态筛选条件，可选。支持 pending、approved、rejected、displayed。

    Returns:
        互动（提问）对象列表，按创建时间倒序排列。
    """
    query = (
        select(Interaction)
        .where(
            Interaction.room_id == UUID(room_id),
            Interaction.type == "question",
        )
        .order_by(Interaction.created_at.desc())
    )

    if status:
        query = query.where(Interaction.status == status)

    result = await db.execute(query)
    return list(result.scalars().all())


async def approve_question(db: AsyncSession, question_id: str) -> Interaction:
    """批准提问。

    将提问状态设为 approved。

    Args:
        db: 异步数据库会话。
        question_id: 互动（提问）UUID。

    Returns:
        状态已更新的互动对象。

    Raises:
        NotFoundError: 提问不存在时抛出。
    """
    interaction = await _get_interaction_by_id(db, question_id)
    if not interaction:
        raise NotFoundError(detail="提问不存在")

    interaction.status = "approved"
    await db.flush()
    await db.refresh(interaction)
    return interaction


async def reject_question(db: AsyncSession, question_id: str) -> Interaction:
    """拒绝提问。

    将提问状态设为 rejected。

    Args:
        db: 异步数据库会话。
        question_id: 互动（提问）UUID。

    Returns:
        状态已更新的互动对象。

    Raises:
        NotFoundError: 提问不存在时抛出。
    """
    interaction = await _get_interaction_by_id(db, question_id)
    if not interaction:
        raise NotFoundError(detail="提问不存在")

    interaction.status = "rejected"
    await db.flush()
    await db.refresh(interaction)
    return interaction


async def display_question(db: AsyncSession, question_id: str) -> Interaction:
    """将提问展示在教室大屏上。

    将提问状态设为 displayed。

    Args:
        db: 异步数据库会话。
        question_id: 互动（提问）UUID。

    Returns:
        状态已更新的互动对象。

    Raises:
        NotFoundError: 提问不存在时抛出。
    """
    interaction = await _get_interaction_by_id(db, question_id)
    if not interaction:
        raise NotFoundError(detail="提问不存在")

    interaction.status = "displayed"
    await db.flush()
    await db.refresh(interaction)
    return interaction


async def submit_vote(
    db: AsyncSession,
    room_id: str,
    vote_option: str,
    vote_id: str | None = None,
) -> Interaction:
    """提交课堂投票。

    创建类型为 vote 的互动记录，记录所选选项。

    Args:
        db: 异步数据库会话。
        room_id: 教室 UUID。
        vote_option: 所选投票选项。
        vote_id: 关联的投票 ID，可选。

    Returns:
        新创建的互动（投票）对象。

    Raises:
        NotFoundError: 教室不存在时抛出。
        BadRequestError: 教室已关闭时抛出。
    """
    room_uuid = UUID(room_id)

    # 验证教室存在且活跃
    room_stmt = select(Room).where(Room.id == room_uuid)
    room_result = await db.execute(room_stmt)
    room = room_result.scalar_one_or_none()
    if not room:
        raise NotFoundError(detail="教室不存在")
    if room.status == "closed":
        raise BadRequestError(detail="教室已关闭，无法提交投票")

    interaction = Interaction(
        room_id=room_uuid,
        content=vote_id or "",
        type="vote",
        status="approved",
        vote_option=vote_option,
    )
    db.add(interaction)
    await db.flush()
    await db.refresh(interaction)
    return interaction


async def get_vote_results(db: AsyncSession, room_id: str, vote_id: str) -> dict:
    """获取投票结果统计。

    按投票选项分组统计各选项的票数。

    Args:
        db: 异步数据库会话。
        room_id: 教室 UUID。
        vote_id: 投票 UUID。

    Returns:
        包含 vote_id、options（选项及计数列表）和 total_votes 的字典。

    Raises:
        NotFoundError: 投票不存在时抛出。
    """
    vote_uuid = UUID(vote_id)

    # 验证投票存在
    vote_stmt = select(Interaction).where(Interaction.id == vote_uuid)
    vote_result = await db.execute(vote_stmt)
    vote = vote_result.scalar_one_or_none()
    if not vote:
        raise NotFoundError(detail="投票不存在")

    # 统计各选项的票数
    stmt = (
        select(
            Interaction.vote_option,
            func.count(Interaction.id).label("count"),
        )
        .where(
            Interaction.room_id == UUID(room_id),
            Interaction.type == "vote",
            Interaction.content == vote_id,
        )
        .group_by(Interaction.vote_option)
    )
    result = await db.execute(stmt)
    rows = result.all()

    options = [{"option": row.vote_option, "count": row.count} for row in rows]
    total_votes = sum(item["count"] for item in options)

    return {
        "vote_id": vote_uuid,
        "options": options,
        "total_votes": total_votes,
    }


async def _get_interaction_by_id(
    db: AsyncSession,
    interaction_id: str,
) -> Interaction | None:
    """根据 ID 获取互动记录。

    Args:
        db: 异步数据库会话。
        interaction_id: 互动 UUID。

    Returns:
        互动对象，未找到时返回 None。
    """
    stmt = select(Interaction).where(Interaction.id == UUID(interaction_id))
    result = await db.execute(stmt)
    return result.scalar_one_or_none()
