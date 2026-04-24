"""模型包初始化。

导入所有模型，确保 Alembic 能够自动检测并生成迁移脚本。
"""

from app.models.base import Base
from app.models.user import User
from app.models.room import Room
from app.models.presentation import Presentation
from app.models.interaction import Interaction

__all__ = ["Base", "User", "Room", "Presentation", "Interaction"]
