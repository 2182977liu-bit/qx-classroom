"""WebSocket 事件类型定义模块。

定义 WebSocket 通信中使用的事件类型枚举和消息结构，
涵盖连接管理、课件演示、课堂互动等场景。
"""

from enum import Enum
from pydantic import BaseModel
from typing import Any


class WSEventType(str, Enum):
    """WebSocket 事件类型枚举。

    定义系统中所有 WebSocket 消息的类型标识，
    按功能分为连接事件、演示事件和互动事件三大类。
    """

    # 连接事件
    USER_JOINED = "user_joined"
    USER_LEFT = "user_left"
    HEARTBEAT = "heartbeat"
    HEARTBEAT_ACK = "heartbeat_ack"
    ONLINE_COUNT = "online_count"

    # 演示事件（教师 -> 学生）
    SLIDE_CHANGE = "slide_change"
    PRESENTATION_START = "presentation_start"
    PRESENTATION_END = "presentation_end"

    # 互动事件
    QUESTION_SUBMITTED = "question_submitted"
    QUESTION_APPROVED = "question_approved"
    QUESTION_REJECTED = "question_rejected"
    QUESTION_DISPLAYED = "question_displayed"
    VOTE_CAST = "vote_cast"
    VOTE_RESULT = "vote_result"
    REACTION = "reaction"


class WSMessage(BaseModel):
    """WebSocket 消息结构。

    统一的消息格式，包含事件类型和载荷数据。

    Attributes:
        type: 事件类型，对应 WSEventType 枚举值。
        payload: 消息载荷，键值对形式的附加数据。
    """

    type: WSEventType
    payload: dict[str, Any] = {}
