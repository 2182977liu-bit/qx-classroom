"""通用响应 Schema。

定义 API 统一响应格式和分页响应结构。
"""

from pydantic import BaseModel
from typing import TypeVar, Generic, Optional, List

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    """API 统一响应格式。

    Attributes:
        code: 响应状态码，默认 200。
        message: 响应消息，默认 "success"。
        data: 响应数据，泛型类型，可选。
    """

    code: int = 200
    message: str = "success"
    data: Optional[T] = None


class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应格式。

    Attributes:
        items: 当前页的数据列表。
        total: 总记录数。
        page: 当前页码。
        page_size: 每页记录数。
        pages: 总页数。
    """

    items: List[T]
    total: int
    page: int
    page_size: int
    pages: int
