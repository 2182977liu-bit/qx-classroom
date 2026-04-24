"""教室 API 测试模块。

测试教室的创建、查询、加入和关闭等接口。
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.interaction import Interaction
from app.models.room import Room

BASE_URL = "/api/v1/rooms"


@pytest.mark.asyncio
async def test_create_room(client: AsyncClient, auth_headers: dict):
    """测试教师成功创建教室。"""
    payload = {
        "title": "新教室",
        "subject": "语文",
        "max_students": 30,
    }
    response = await client.post(
        f"{BASE_URL}/",
        json=payload,
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["data"]["title"] == "新教室"
    assert data["data"]["subject"] == "语文"
    assert data["data"]["status"] == "active"
    assert data["data"]["max_students"] == 30
    assert "room_code" in data["data"]
    assert len(data["data"]["room_code"]) == 6


@pytest.mark.asyncio
async def test_create_room_unauthorized(client: AsyncClient):
    """测试未认证用户创建教室时返回 401。"""
    payload = {
        "title": "未认证教室",
    }
    response = await client.post(f"{BASE_URL}/", json=payload)

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_rooms(client: AsyncClient, auth_headers: dict, test_room):
    """测试获取教师的教室列表。"""
    response = await client.get(
        f"{BASE_URL}/",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["data"]["total"] >= 1
    assert len(data["data"]["items"]) >= 1


@pytest.mark.asyncio
async def test_get_room_detail(client: AsyncClient, auth_headers: dict, test_room):
    """测试获取教室详情。"""
    response = await client.get(
        f"{BASE_URL}/{test_room.id}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["data"]["id"] == str(test_room.id)
    assert data["data"]["title"] == test_room.title
    assert data["data"]["room_code"] == test_room.room_code


@pytest.mark.asyncio
async def test_get_room_not_found(client: AsyncClient, auth_headers: dict):
    """测试获取不存在的教室时返回 404。"""
    import uuid

    fake_id = str(uuid.uuid4())
    response = await client.get(
        f"{BASE_URL}/{fake_id}",
        headers=auth_headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_close_room(client: AsyncClient, auth_headers: dict, test_room, test_room_with_question):
    """测试关闭教室后互动记录被删除（下课即焚）。"""
    room, question = test_room_with_question

    # 先确认互动存在
    response = await client.get(
        f"{BASE_URL}/{room.id}/questions",
        headers=auth_headers,
    )
    assert response.status_code == 200
    questions_before = response.json()["data"]
    assert len(questions_before) >= 1

    # 关闭教室
    response = await client.post(
        f"{BASE_URL}/{room.id}/close",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["status"] == "closed"
    assert data["data"]["closed_at"] is not None

    # 验证互动记录已被删除
    response = await client.get(
        f"{BASE_URL}/{room.id}/questions",
        headers=auth_headers,
    )
    assert response.status_code == 200
    questions_after = response.json()["data"]
    assert len(questions_after) == 0


@pytest.mark.asyncio
async def test_join_room(client: AsyncClient, test_room):
    """测试学生通过房间码加入教室。"""
    payload = {
        "room_code": test_room.room_code,
    }
    response = await client.post(
        f"{BASE_URL}/join",
        json=payload,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["data"]["room_code"] == test_room.room_code
    assert data["data"]["title"] == test_room.title


@pytest.mark.asyncio
async def test_join_room_invalid_code(client: AsyncClient):
    """测试使用无效房间码加入教室时返回 404。"""
    payload = {
        "room_code": "ZZZZZZ",
    }
    response = await client.post(
        f"{BASE_URL}/join",
        json=payload,
    )

    assert response.status_code == 404
    data = response.json()
    assert "不存在" in data["detail"]


@pytest.mark.asyncio
async def test_join_closed_room(client: AsyncClient, db_session: AsyncSession, test_room):
    """测试加入已关闭的教室时返回错误。"""
    # 关闭教室
    test_room.status = "closed"
    await db_session.flush()

    payload = {
        "room_code": test_room.room_code,
    }
    response = await client.post(
        f"{BASE_URL}/join",
        json=payload,
    )

    assert response.status_code == 400
    data = response.json()
    assert "已关闭" in data["detail"]
