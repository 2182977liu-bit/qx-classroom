"""互动模型。

定义课堂互动的数据结构，包括提问、投票和表情反应。
"""

import uuid
from datetime import datetime
from sqlalchemy import String, Text, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base


class Interaction(Base):
    """互动模型。

    表示学生在课堂中发起的互动行为，包括提问、投票和表情反应。
    教师可以审核互动内容（批准/拒绝），也可以将互动内容展示在教室大屏上。

    Attributes:
        id: 互动唯一标识，UUID 格式。
        room_id: 所属教室 ID，外键关联 rooms 表。
        content: 互动内容文本。
        type: 互动类型：question（提问）/ vote（投票）/ reaction（表情反应）。
        status: 互动状态：pending（待审核）/ approved（已批准）/ rejected（已拒绝）/ displayed（已展示）。
        vote_option: 投票选项，仅投票类型使用，可选。
        display_name: 匿名显示名称，如 "学生A"，可选。
        created_at: 互动创建时间。
    """

    __tablename__ = "interactions"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=lambda: uuid.uuid4(),
    )
    room_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("rooms.id"),
        comment="所属教室 ID",
    )
    content: Mapped[str] = mapped_column(
        Text,
        comment="互动内容文本",
    )
    type: Mapped[str] = mapped_column(
        String(20),
        comment="互动类型：question / vote / reaction",
    )
    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        server_default="pending",
        comment="互动状态：pending / approved / rejected / displayed",
    )
    vote_option: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        comment="投票选项，仅投票类型使用",
    )
    display_name: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        comment="匿名显示名称，如 学生A",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        comment="互动创建时间",
    )
