"""WebSocket 消息处理器。

处理 WebSocket 连接的完整生命周期，包括认证、注册、消息路由和断开清理。
支持心跳保活、课件翻页、提问、投票、表情反应和聊天消息等功能。
"""

import json
import logging

from fastapi import WebSocket, WebSocketDisconnect

from app.websocket.events import WSEventType, WSMessage
from app.websocket.manager import ws_manager
from app.websocket.auth import verify_ws_token
from app.filters.sensitive_filter import sensitive_filter

logger = logging.getLogger(__name__)


async def handle_room_websocket(
    websocket: WebSocket,
    room_id: str,
    token: str,
    db,
) -> None:
    """处理房间 WebSocket 连接的主处理器。

    完整的 WebSocket 生命周期管理：
    1. 验证 JWT 令牌，获取用户信息
    2. 接受连接并注册到房间
    3. 广播用户加入事件和在线人数
    4. 进入消息循环，按事件类型路由处理
    5. 连接断开时清理资源并广播离开事件

    Args:
        websocket: WebSocket 连接对象。
        room_id: 房间唯一标识。
        token: 客户端提供的 JWT 认证令牌。
        db: 异步数据库会话。
    """
    # 1. 验证令牌，获取用户信息
    user_info = await verify_ws_token(token)
    if user_info is None:
        await websocket.close(code=4001, reason="认证失败：无效的令牌")
        return

    # 构建连接用户信息
    connection_user_info = {
        "user_id": user_info.get("sub"),
        "username": user_info.get("username", "匿名用户"),
        "role": user_info.get("role", "student"),
    }

    # 2. 接受连接并注册到房间
    await ws_manager.connect(room_id, websocket, connection_user_info)

    # 3. 广播用户加入事件和在线人数
    online_count = ws_manager.get_room_count(room_id)
    join_message = WSMessage(
        type=WSEventType.USER_JOINED,
        payload={
            "user_id": connection_user_info["user_id"],
            "username": connection_user_info["username"],
            "role": connection_user_info["role"],
            "online_count": online_count,
        },
    ).model_dump()
    await ws_manager.broadcast_to_room(room_id, join_message)

    try:
        # 4. 消息循环
        while True:
            raw_data = await websocket.receive_text()

            try:
                data = json.loads(raw_data)
            except json.JSONDecodeError:
                logger.warning("收到无效的 JSON 消息: %s", raw_data[:100])
                await ws_manager.send_to_connection(
                    websocket,
                    {"type": "error", "payload": {"message": "消息格式无效，请发送 JSON 格式数据"}},
                )
                continue

            event_type = data.get("type", "")
            payload = data.get("payload", {})

            # 5. 按事件类型路由处理
            if event_type == "heartbeat":
                await _handle_heartbeat(websocket)

            elif event_type == "chat_message":
                await _handle_chat_message(websocket, room_id, payload, connection_user_info)

            elif event_type == "slide_change":
                await _handle_slide_change(websocket, room_id, payload, connection_user_info)

            elif event_type == "question_submit":
                await _handle_question_submit(websocket, room_id, payload, connection_user_info)

            elif event_type == "vote_cast":
                await _handle_vote_cast(websocket, room_id, payload, connection_user_info)

            elif event_type == "reaction":
                await _handle_reaction(websocket, room_id, payload, connection_user_info)

            else:
                logger.warning("收到未知事件类型: %s", event_type)
                await ws_manager.send_to_connection(
                    websocket,
                    {"type": "error", "payload": {"message": f"未知的事件类型: {event_type}"}},
                )

    except WebSocketDisconnect:
        logger.info(
            "用户 %s 断开了 WebSocket 连接",
            connection_user_info.get("username", "未知"),
        )
    except Exception as e:
        logger.error("WebSocket 处理异常: %s", e, exc_info=True)
    finally:
        # 6. 断开连接，清理资源并广播离开事件
        ws_manager.disconnect(websocket)
        online_count = ws_manager.get_room_count(room_id)
        leave_message = WSMessage(
            type=WSEventType.USER_LEFT,
            payload={
                "user_id": connection_user_info["user_id"],
                "username": connection_user_info["username"],
                "role": connection_user_info["role"],
                "online_count": online_count,
            },
        ).model_dump()
        await ws_manager.broadcast_to_room(room_id, leave_message)


async def _handle_heartbeat(websocket: WebSocket) -> None:
    """处理心跳消息。

    收到客户端的心跳请求后，立即回复心跳确认消息，
    用于维持连接活跃状态和检测连接是否存活。

    Args:
        websocket: 发送心跳的 WebSocket 连接。
    """
    ack_message = WSMessage(
        type=WSEventType.HEARTBEAT_ACK,
        payload={},
    ).model_dump()
    await ws_manager.send_to_connection(websocket, ack_message)


async def _handle_chat_message(
    websocket: WebSocket,
    room_id: str,
    payload: dict,
    user_info: dict,
) -> None:
    """处理聊天消息。

    对消息内容进行敏感词过滤，如果包含敏感词则拒绝发送并通知发送者，
    否则将消息广播给房间内所有用户。

    Args:
        websocket: 发送消息的 WebSocket 连接。
        room_id: 消息所属的房间ID。
        payload: 消息载荷，应包含 content 字段。
        user_info: 发送者的用户信息。
    """
    content = payload.get("content", "").strip()
    if not content:
        await ws_manager.send_to_connection(
            websocket,
            {"type": "error", "payload": {"message": "消息内容不能为空"}},
        )
        return

    # 敏感词过滤
    filtered_text, had_sensitive = sensitive_filter.filter(content)
    if had_sensitive:
        await ws_manager.send_to_connection(
            websocket,
            {
                "type": "chat_rejected",
                "payload": {
                    "message": "消息包含敏感词，请修改后重新发送",
                    "filtered_content": filtered_text,
                },
            },
        )
        logger.info(
            "用户 %s 发送的消息包含敏感词，已拒绝",
            user_info.get("username", "未知"),
        )
        return

    # 广播聊天消息
    chat_message = {
        "type": "chat_message",
        "payload": {
            "user_id": user_info["user_id"],
            "username": user_info["username"],
            "role": user_info["role"],
            "content": filtered_text,
        },
    }
    await ws_manager.broadcast_to_room(room_id, chat_message)


async def _handle_slide_change(
    websocket: WebSocket,
    room_id: str,
    payload: dict,
    user_info: dict,
) -> None:
    """处理课件翻页事件。

    仅教师角色可以触发翻页操作，翻页消息会广播给房间内所有学生。
    学生发送的翻页请求将被拒绝。

    Args:
        websocket: 发送翻页请求的 WebSocket 连接。
        room_id: 消息所属的房间ID。
        payload: 消息载荷，应包含 slide_index 等字段。
        user_info: 发送者的用户信息。
    """
    if user_info.get("role") != "teacher":
        await ws_manager.send_to_connection(
            websocket,
            {"type": "error", "payload": {"message": "只有教师可以控制课件翻页"}},
        )
        return

    slide_message = WSMessage(
        type=WSEventType.SLIDE_CHANGE,
        payload={
            "slide_index": payload.get("slide_index", 0),
            "total_slides": payload.get("total_slides", 0),
            "teacher_id": user_info["user_id"],
        },
    ).model_dump()
    await ws_manager.broadcast_to_room(room_id, slide_message)


async def _handle_question_submit(
    websocket: WebSocket,
    room_id: str,
    payload: dict,
    user_info: dict,
) -> None:
    """处理提问提交事件。

    学生提交的问题会广播给房间内所有用户（包括教师），
    教师可以在客户端进行审核和展示。

    Args:
        websocket: 发送提问的 WebSocket 连接。
        room_id: 消息所属的房间ID。
        payload: 消息载荷，应包含 question_content 字段。
        user_info: 发送者的用户信息。
    """
    question_content = payload.get("question_content", "").strip()
    if not question_content:
        await ws_manager.send_to_connection(
            websocket,
            {"type": "error", "payload": {"message": "提问内容不能为空"}},
        )
        return

    # 对提问内容也进行敏感词过滤
    filtered_content, had_sensitive = sensitive_filter.filter(question_content)
    if had_sensitive:
        await ws_manager.send_to_connection(
            websocket,
            {
                "type": "error",
                "payload": {"message": "提问内容包含敏感词，请修改后重新发送"},
            },
        )
        return

    question_message = WSMessage(
        type=WSEventType.QUESTION_SUBMITTED,
        payload={
            "question_id": payload.get("question_id"),
            "user_id": user_info["user_id"],
            "username": user_info["username"],
            "question_content": filtered_content,
        },
    ).model_dump()
    await ws_manager.broadcast_to_room(room_id, question_message)


async def _handle_vote_cast(
    websocket: WebSocket,
    room_id: str,
    payload: dict,
    user_info: dict,
) -> None:
    """处理投票事件。

    学生的投票选择会广播给房间内所有用户，教师端可以实时查看投票进度。

    Args:
        websocket: 发送投票的 WebSocket 连接。
        room_id: 消息所属的房间ID。
        payload: 消息载荷，应包含 vote_id、option_index 等字段。
        user_info: 发送者的用户信息。
    """
    vote_message = WSMessage(
        type=WSEventType.VOTE_CAST,
        payload={
            "vote_id": payload.get("vote_id"),
            "user_id": user_info["user_id"],
            "username": user_info["username"],
            "option_index": payload.get("option_index"),
        },
    ).model_dump()
    await ws_manager.broadcast_to_room(room_id, vote_message)


async def _handle_reaction(
    websocket: WebSocket,
    room_id: str,
    payload: dict,
    user_info: dict,
) -> None:
    """处理表情反应事件。

    用户发送的表情反应（如点赞、鼓掌等）会广播给房间内所有用户，
    增强课堂互动氛围。

    Args:
        websocket: 发送表情的 WebSocket 连接。
        room_id: 消息所属的房间ID。
        payload: 消息载荷，应包含 reaction_type 字段。
        user_info: 发送者的用户信息。
    """
    reaction_message = WSMessage(
        type=WSEventType.REACTION,
        payload={
            "user_id": user_info["user_id"],
            "username": user_info["username"],
            "reaction_type": payload.get("reaction_type", "thumbs_up"),
        },
    ).model_dump()
    await ws_manager.broadcast_to_room(room_id, reaction_message)
