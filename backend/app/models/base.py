"""SQLAlchemy 声明式基类和时间戳混入。

提供所有模型的公共基类和自动时间戳管理。
"""

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import func
from datetime import datetime
from typing import Any


class Base(DeclarativeBase):
    """所有 SQLAlchemy 模型的声明式基类。"""
    pass


class TimestampMixin:
    """时间戳混入，为模型提供自动创建和更新时间。

    Attributes:
        created_at: 记录创建时间，数据库自动生成。
        updated_at: 记录更新时间，数据库自动生成，更新时自动刷新。
    """

    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())
