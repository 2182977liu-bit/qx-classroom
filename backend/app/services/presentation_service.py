"""课件服务模块。

提供课件的创建、查询和分页列表等业务逻辑。
"""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.presentation import Presentation
from app.models.user import User
from app.schemas.presentation import PresentationCreate
from app.utils.pagination import paginate
from app.exceptions import NotFoundError


async def create_presentation(
    db: AsyncSession,
    presentation_data: PresentationCreate,
    user_id: str,
) -> Presentation:
    """创建新课件。

    将课件关联到指定教师，设置公开状态。

    Args:
        db: 异步数据库会话。
        presentation_data: 课件创建数据，包含标题、描述、年级、学科等。
        user_id: 创建者（教师）ID。

    Returns:
        新创建的课件对象。
    """
    presentation = Presentation(
        title=presentation_data.title,
        description=presentation_data.description,
        grade=presentation_data.grade,
        subject=presentation_data.subject,
        is_public=presentation_data.is_public,
        created_by=UUID(user_id),
    )
    db.add(presentation)
    await db.flush()
    await db.refresh(presentation)
    return presentation


async def get_presentations(
    db: AsyncSession,
    grade: str | None = None,
    subject: str | None = None,
    page: int = 1,
    page_size: int = 10,
) -> dict:
    """获取课件分页列表，支持按年级和学科筛选。

    仅返回公开课件，按创建时间倒序排列。

    Args:
        db: 异步数据库会话。
        grade: 适用年级筛选条件，可选。
        subject: 学科分类筛选条件，可选。
        page: 当前页码，默认 1。
        page_size: 每页记录数，默认 10。

    Returns:
        包含 items、total、page、page_size、pages 的分页字典。
    """
    query = select(Presentation).where(Presentation.is_public == True)  # noqa: E712

    if grade:
        query = query.where(Presentation.grade == grade)
    if subject:
        query = query.where(Presentation.subject == subject)

    query = query.order_by(Presentation.created_at.desc())

    return await paginate(query, page, page_size, db)


async def get_presentation_by_id(
    db: AsyncSession,
    presentation_id: str,
) -> Presentation | None:
    """根据课件 ID 获取课件详情。

    Args:
        db: 异步数据库会话。
        presentation_id: 课件 UUID。

    Returns:
        课件对象，未找到时返回 None。
    """
    stmt = select(Presentation).where(Presentation.id == UUID(presentation_id))
    result = await db.execute(stmt)
    return result.scalar_one_or_none()
