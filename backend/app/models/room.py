"""教室模型。

定义教室的数据结构，教师通过教室管理学生和课件。
"""

import uuid
from datetime import datetime
from sqlalchemy import String, Integer, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base, TimestampMixin


class Room(TimestampMixin, Base):
    """教室模型。

    表示一个在线教室，由教师创建。学生通过6位房间码加入教室，
    教师可以在教室内展示课件并管理学生互动。

    Attributes:
        id: 教室唯一标识，UUID 格式。
        teacher_id: 创建教室的教师 ID，外键关联 users 表。
        room_code: 6位房间码，唯一且已建立索引，用于学生加入。
        title: 教室标题。
        subject: 学科/主题，可选。
        status: 教室状态：active（活跃）/ closed（已关闭）。
        max_students: 最大学生人数，默认 50。
        created_at: 教室创建时间。
        updated_at: 教室更新时间。
        closed_at: 教室关闭时间，可选。
    """

    __tablename__ = "rooms"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=lambda: uuid.uuid4(),
    )
    teacher_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id"),
        comment="创建教室的教师 ID",
    )
    room_code: Mapped[str] = mapped_column(
        String(6),
        unique=True,
        index=True,
        comment="6位房间码，用于学生加入教室",
    )
    title: Mapped[str] = mapped_column(
        String(200),
        comment="教室标题",
    )
    subject: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        comment="学科/主题",
    )
    status: Mapped[str] = mapped_column(
        String(20),
        default="active",
        server_default="active",
        comment="教室状态：active / closed",
    )
    max_students: Mapped[int] = mapped_column(
        Integer,
        default=50,
        server_default="50",
        comment="最大学生人数",
    )
    closed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="教室关闭时间",
    )
