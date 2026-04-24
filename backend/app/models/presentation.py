"""课件模型。

定义课件（演示文稿）的数据结构，教师可以上传和管理课件。
"""

import uuid
from sqlalchemy import String, Integer, Boolean, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base, TimestampMixin


class Presentation(TimestampMixin, Base):
    """课件模型。

    表示教师上传的演示文稿课件。课件按年级和学科分类，
    可以设置为公开或私有。教师可以在教室内展示课件。

    Attributes:
        id: 课件唯一标识，UUID 格式。
        title: 课件标题。
        description: 课件描述，可选。
        grade: 适用年级，如 "小学4年级"、"初中1年级"。
        subject: 学科分类，如 "身体认知"、"青春期"、"防性侵"。
        file_path: 课件文件存储路径，可选。
        slide_count: 课件幻灯片页数，默认 0。
        is_public: 是否公开，默认 True。
        created_by: 创建者（教师）ID，外键关联 users 表。
        created_at: 课件创建时间。
        updated_at: 课件更新时间。
    """

    __tablename__ = "presentations"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=lambda: uuid.uuid4(),
    )
    title: Mapped[str] = mapped_column(
        String(200),
        comment="课件标题",
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="课件描述",
    )
    grade: Mapped[str] = mapped_column(
        String(20),
        comment="适用年级，如 小学4年级、初中1年级",
    )
    subject: Mapped[str] = mapped_column(
        String(100),
        comment="学科分类，如 身体认知、青春期、防性侵",
    )
    file_path: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="课件文件存储路径",
    )
    slide_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        server_default="0",
        comment="幻灯片页数",
    )
    is_public: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default="true",
        comment="是否公开",
    )
    created_by: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id"),
        comment="创建者（教师）ID",
    )
