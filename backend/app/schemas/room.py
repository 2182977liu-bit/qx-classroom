"""教室相关 Schema。

定义教室创建、加入、响应和带互动信息的响应数据验证结构。
"""

import uuid
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

from app.schemas.interaction import QuestionResponse


class RoomCreate(BaseModel):
    """创建教室请求。

    Attributes:
        title: 教室标题。
        subject: 学科/主题，可选。
        max_students: 最大学生人数，默认 50。
    """

    title: str = Field(..., min_length=1, max_length=200, description="教室标题")
    subject: Optional[str] = Field(None, max_length=100, description="学科/主题")
    max_students: int = Field(default=50, ge=1, le=500, description="最大学生人数")


class RoomResponse(BaseModel):
    """教室信息响应。

    Attributes:
        id: 教室唯一标识。
        room_code: 6位房间码。
        title: 教室标题。
        subject: 学科/主题。
        status: 教室状态。
        max_students: 最大学生人数。
        student_count: 当前学生人数。
        teacher_name: 教师显示名称。
        created_at: 教室创建时间。
        closed_at: 教室关闭时间，可选。
    """

    id: uuid.UUID
    room_code: str
    title: str
    subject: Optional[str] = None
    status: str
    max_students: int
    student_count: int = 0
    teacher_name: Optional[str] = None
    created_at: datetime
    closed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class RoomJoin(BaseModel):
    """加入教室请求。

    Attributes:
        room_code: 6位房间码。
    """

    room_code: str = Field(..., min_length=6, max_length=6, description="6位房间码")


class RoomWithInteractions(RoomResponse):
    """带互动信息的教室响应。

    继承教室基本信息，附加互动列表。

    Attributes:
        interactions: 教室内的互动列表。
    """

    interactions: List[QuestionResponse] = Field(default_factory=list, description="教室内的互动列表")
