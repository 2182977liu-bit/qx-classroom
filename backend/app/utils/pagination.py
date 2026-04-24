"""分页工具模块。

提供通用的分页查询辅助函数，支持异步 SQLAlchemy 查询。
"""

import math
from typing import Any, Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession


async def paginate(
    query: Any,
    page: int,
    page_size: int,
    db: AsyncSession,
) -> dict[str, Any]:
    """对 SQLAlchemy 查询进行分页处理。

    自动计算总记录数和总页数，返回分页后的数据列表及分页元信息。

    Args:
        query: SQLAlchemy 查询对象（select 语句）。
        page: 当前页码，从 1 开始。
        page_size: 每页记录数。
        db: 异步数据库会话。

    Returns:
        包含以下键的字典：
            - items: 当前页的数据列表。
            - total: 总记录数。
            - page: 当前页码。
            - page_size: 每页记录数。
            - pages: 总页数。
    """
    # 确保页码和每页数量合理
    page = max(1, page)
    page_size = max(1, min(100, page_size))

    # 计算总记录数
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # 计算总页数
    pages = math.ceil(total / page_size) if total > 0 else 0

    # 分页查询
    offset = (page - 1) * page_size
    paginated_query = query.offset(offset).limit(page_size)
    result = await db.execute(paginated_query)
    items = result.scalars().all()

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": pages,
    }
