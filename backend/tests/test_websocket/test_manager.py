"""WebSocket 连接管理器测试模块。

测试 RoomConnectionManager 的连接注册、广播和断开功能。
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.websocket.manager import RoomConnectionManager


@pytest.fixture
def manager():
    """创建一个新的连接管理器实例。"""
    return RoomConnectionManager()


@pytest.fixture
def mock_websocket():
    """创建一个模拟的 WebSocket 连接。"""
    ws = MagicMock()
    ws.accept = AsyncMock()
    ws.send_json = AsyncMock()
    return ws


@pytest.mark.asyncio
async def test_connect_and_count(manager: RoomConnectionManager, mock_websocket):
    """测试连接注册后房间连接数正确增加。"""
    room_id = "room-001"
    user_info = {"user_id": "user-1", "username": "教师A", "role": "teacher"}

    await manager.connect(room_id, mock_websocket, user_info)

    assert manager.get_room_count(room_id) == 1
    assert room_id in manager.rooms
    assert mock_websocket in manager.rooms[room_id]


@pytest.mark.asyncio
async def test_connect_multiple_users(manager: RoomConnectionManager):
    """测试多个用户连接到同一房间后连接数正确。"""
    room_id = "room-002"

    for i in range(5):
        ws = MagicMock()
        ws.accept = AsyncMock()
        ws.send_json = AsyncMock()
        user_info = {"user_id": f"user-{i}", "username": f"用户{i}", "role": "student"}
        await manager.connect(room_id, ws, user_info)

    assert manager.get_room_count(room_id) == 5


@pytest.mark.asyncio
async def test_broadcast_to_room(manager: RoomConnectionManager):
    """测试向房间内所有连接广播消息。"""
    room_id = "room-003"
    message = {"type": "test", "payload": {"data": "hello"}}

    # 创建 3 个模拟连接
    websockets = []
    for i in range(3):
        ws = MagicMock()
        ws.accept = AsyncMock()
        ws.send_json = AsyncMock()
        user_info = {"user_id": f"user-{i}", "username": f"用户{i}", "role": "student"}
        await manager.connect(room_id, ws, user_info)
        websockets.append(ws)

    # 广播消息
    await manager.broadcast_to_room(room_id, message)

    # 验证每个连接都收到了消息
    for ws in websockets:
        ws.send_json.assert_called_once_with(message)


@pytest.mark.asyncio
async def test_broadcast_to_empty_room(manager: RoomConnectionManager):
    """测试向空房间广播消息时不报错。"""
    room_id = "empty-room"
    message = {"type": "test", "payload": {}}

    # 空房间广播不应抛出异常
    await manager.broadcast_to_room(room_id, message)


@pytest.mark.asyncio
async def test_broadcast_removes_dead_connections(manager: RoomConnectionManager):
    """测试广播时自动清理已断开的连接。"""
    room_id = "room-004"
    message = {"type": "test", "payload": {}}

    # 创建一个正常连接和一个异常连接
    good_ws = MagicMock()
    good_ws.accept = AsyncMock()
    good_ws.send_json = AsyncMock()

    bad_ws = MagicMock()
    bad_ws.accept = AsyncMock()
    bad_ws.send_json = AsyncMock(side_effect=Exception("连接已断开"))

    await manager.connect(room_id, good_ws, {"user_id": "user-1", "username": "用户1", "role": "student"})
    await manager.connect(room_id, bad_ws, {"user_id": "user-2", "username": "用户2", "role": "student"})

    assert manager.get_room_count(room_id) == 2

    # 广播消息，异常连接应被清理
    await manager.broadcast_to_room(room_id, message)

    assert manager.get_room_count(room_id) == 1
    assert good_ws in manager.rooms[room_id]
    assert bad_ws not in manager.rooms[room_id]


@pytest.mark.asyncio
async def test_disconnect(manager: RoomConnectionManager, mock_websocket):
    """测试断开连接后房间连接数正确减少。"""
    room_id = "room-005"
    user_info = {"user_id": "user-1", "username": "用户1", "role": "student"}

    await manager.connect(room_id, mock_websocket, user_info)
    assert manager.get_room_count(room_id) == 1

    # 断开连接
    manager.disconnect(mock_websocket)
    assert manager.get_room_count(room_id) == 0
    # 空房间应被清理
    assert room_id not in manager.rooms


@pytest.mark.asyncio
async def test_disconnect_removes_empty_room(manager: RoomConnectionManager):
    """测试最后一个连接断开后房间记录被清理。"""
    room_id = "room-006"

    ws = MagicMock()
    ws.accept = AsyncMock()
    ws.send_json = AsyncMock()
    await manager.connect(room_id, ws, {"user_id": "user-1", "username": "用户1", "role": "student"})

    assert room_id in manager.rooms

    manager.disconnect(ws)

    assert room_id not in manager.rooms
    assert manager.get_room_count(room_id) == 0


@pytest.mark.asyncio
async def test_disconnect_nonexistent_connection(manager: RoomConnectionManager):
    """测试断开未注册的连接时不报错。"""
    ws = MagicMock()
    # 断开未注册的连接不应抛出异常
    manager.disconnect(ws)


@pytest.mark.asyncio
async def test_get_room_connections(manager: RoomConnectionManager):
    """测试获取房间内所有连接列表。"""
    room_id = "room-007"

    ws1 = MagicMock()
    ws1.accept = AsyncMock()
    ws1.send_json = AsyncMock()
    ws2 = MagicMock()
    ws2.accept = AsyncMock()
    ws2.send_json = AsyncMock()

    await manager.connect(room_id, ws1, {"user_id": "user-1", "username": "用户1", "role": "student"})
    await manager.connect(room_id, ws2, {"user_id": "user-2", "username": "用户2", "role": "student"})

    connections = manager.get_room_connections(room_id)
    assert len(connections) == 2
    assert ws1 in connections
    assert ws2 in connections


@pytest.mark.asyncio
async def test_send_to_connection(manager: RoomConnectionManager, mock_websocket):
    """测试向单个连接发送消息。"""
    room_id = "room-008"
    user_info = {"user_id": "user-1", "username": "用户1", "role": "teacher"}

    await manager.connect(room_id, mock_websocket, user_info)

    message = {"type": "private", "payload": {"msg": "hello"}}
    await manager.send_to_connection(mock_websocket, message)

    mock_websocket.send_json.assert_called_once_with(message)
