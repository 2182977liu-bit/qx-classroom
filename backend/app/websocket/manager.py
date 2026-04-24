"""基于房间的 WebSocket 连接管理器。

提供房间级别的 WebSocket 连接管理功能，支持连接注册、断开、
房间广播和单播等操作，并自动处理失效连接的清理。
"""

import logging
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class RoomConnectionManager:
    """房间级 WebSocket 连接管理器。

    维护多个房间的 WebSocket 连接集合，支持按房间进行消息广播。
    每个连接同时记录其所属房间和用户信息，便于消息路由和状态管理。

    Attributes:
        rooms: 房间ID到WebSocket连接集合的映射。
        connection_map: WebSocket到房间ID的反向映射。
        connection_info: WebSocket到用户信息字典的映射。
    """

    def __init__(self) -> None:
        """初始化连接管理器，创建空的房间和连接映射。"""
        self.rooms: dict[str, set[WebSocket]] = {}
        self.connection_map: dict[WebSocket, str] = {}
        self.connection_info: dict[WebSocket, dict] = {}

    async def connect(self, room_id: str, websocket: WebSocket, user_info: dict) -> None:
        """接受 WebSocket 连接并将其注册到指定房间。

        Args:
            room_id: 房间唯一标识。
            websocket: 待注册的 WebSocket 连接对象。
            user_info: 用户信息字典，包含 user_id、username、role 等字段。
        """
        await websocket.accept()
        if room_id not in self.rooms:
            self.rooms[room_id] = set()
        self.rooms[room_id].add(websocket)
        self.connection_map[websocket] = room_id
        self.connection_info[websocket] = user_info
        logger.info(
            "用户 %s (ID: %s) 已连接到房间 %s",
            user_info.get("username", "未知"),
            user_info.get("user_id", "未知"),
            room_id,
        )

    def disconnect(self, websocket: WebSocket) -> None:
        """断开 WebSocket 连接并从房间中移除。

        清理连接在 rooms、connection_map 和 connection_info 中的所有记录。
        如果房间因此变为空房间，则同时移除房间记录。

        Args:
            websocket: 待断开的 WebSocket 连接对象。
        """
        room_id = self.connection_map.pop(websocket, None)
        if room_id and room_id in self.rooms:
            self.rooms[room_id].discard(websocket)
            # 如果房间已无连接，移除房间记录
            if not self.rooms[room_id]:
                del self.rooms[room_id]
                logger.info("房间 %s 已无活跃连接，已清理", room_id)
        self.connection_info.pop(websocket, None)
        logger.info("WebSocket 连接已断开，房间: %s", room_id)

    async def broadcast_to_room(self, room_id: str, message: dict) -> None:
        """向指定房间的所有连接广播消息。

        自动处理发送失败的连接（已断开的连接），将其从房间中移除。

        Args:
            room_id: 目标房间ID。
            message: 要广播的消息字典，将被序列化为 JSON 发送。
        """
        if room_id not in self.rooms:
            return

        dead_connections: list[WebSocket] = []
        for connection in self.rooms[room_id]:
            try:
                await connection.send_json(message)
            except Exception:
                dead_connections.append(connection)

        # 清理失效连接
        for conn in dead_connections:
            logger.warning("检测到失效连接，正在清理")
            self.disconnect(conn)

    async def send_to_connection(self, websocket: WebSocket, message: dict) -> None:
        """向单个 WebSocket 连接发送消息。

        Args:
            websocket: 目标 WebSocket 连接对象。
            message: 要发送的消息字典，将被序列化为 JSON 发送。
        """
        try:
            await websocket.send_json(message)
        except Exception:
            logger.warning("向单个连接发送消息失败，连接可能已断开")
            self.disconnect(websocket)

    def get_room_count(self, room_id: str) -> int:
        """获取指定房间的当前在线连接数。

        Args:
            room_id: 房间ID。

        Returns:
            房间内的活跃连接数量，房间不存在时返回 0。
        """
        return len(self.rooms.get(room_id, set()))

    def get_room_connections(self, room_id: str) -> list[WebSocket]:
        """获取指定房间的所有活跃 WebSocket 连接列表。

        Args:
            room_id: 房间ID。

        Returns:
            房间内的 WebSocket 连接列表，房间不存在时返回空列表。
        """
        return list(self.rooms.get(room_id, set()))


# 全局连接管理器单例
ws_manager = RoomConnectionManager()
