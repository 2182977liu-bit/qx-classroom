"""用户模型。

定义系统用户的数据结构，包括教师和学生账户。
"""

import uuid
from sqlalchemy import String, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base, TimestampMixin


class User(TimestampMixin, Base):
    """用户模型。

    表示系统中的用户，可以是教师或学生。
    教师可以创建教室、上传课件；学生可以加入教室、参与互动。

    Attributes:
        id: 用户唯一标识，UUID 格式。
        email: 用户邮箱，唯一且已建立索引。
        password_hash: 密码哈希值，存储加密后的密码。
        display_name: 用户显示名称。
        role: 用户角色，默认为 "teacher"。
        is_active: 账户是否激活，默认为 True。
        created_at: 账户创建时间。
        updated_at: 账户更新时间。
    """

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=lambda: uuid.uuid4(),
    )
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        comment="用户邮箱，唯一且已建立索引",
    )
    password_hash: Mapped[str] = mapped_column(
        String(255),
        comment="密码哈希值",
    )
    display_name: Mapped[str] = mapped_column(
        String(100),
        comment="用户显示名称",
    )
    role: Mapped[str] = mapped_column(
        String(20),
        default="teacher",
        server_default="teacher",
        comment="用户角色：teacher / student",
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default="true",
        comment="账户是否激活",
    )
