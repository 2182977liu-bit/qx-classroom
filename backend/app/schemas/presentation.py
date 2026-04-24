"""课件相关 Schema。

定义课件创建、响应和列表的数据验证结构。
"""

import uuid
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

from app.schemas.common import PaginatedResponse


class PresentationCreate(BaseModel):
    """创建课件请求。

    Attributes:
        title: 课件标题。
        description: 课件描述，可选。
        grade: 适用年级。
        subject: 学科分类。
        is_public: 是否公开，默认 True。
    """

    title: str = Field(..., min_length=1, max_length=200, description="课件标题")
    description: Optional[str] = Field(None, description="课件描述")
    grade: str = Field(..., min_length=1, max_length=20, description="适用年级，如 小学4年级")
    subject: str = Field(..., min_length=1, max_length=100, description="学科分类，如 身体认知")
    is_public: bool = Field(default=True, description="是否公开")


class PresentationResponse(BaseModel):
    """课件信息响应。

    Attributes:
        id: 课件唯一标识。
        title: 课件标题。
        description: 课件描述。
        grade: 适用年级。
        subject: 学科分类。
        file_path: 课件文件路径。
        slide_count: 幻灯片页数。
        is_public: 是否公开。
        created_by_name: 创建者显示名称。
        created_at: 课件创建时间。
    """

    id: uuid.UUID
    title: str
    description: Optional[str] = None
    grade: str
    subject: str
    file_path: Optional[str] = None
    slide_count: int = 0
    is_public: bool = True
    created_by_name: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class PresentationList(PaginatedResponse[PresentationResponse]):
    """课件分页列表响应。

    继承分页响应结构，数据类型为课件响应列表。
    """

    pass
