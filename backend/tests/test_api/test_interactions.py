"""课堂互动 API 测试模块。

测试提问提交、审核、投票等互动功能的接口。
"""

import uuid

import pytest
from httpx import AsyncClient

BASE_URL = "/api/v1/rooms"


@pytest.mark.asyncio
async def test_submit_question(client: AsyncClient, test_room):
    """测试学生成功提交匿名提问。"""
    payload = {
        "content": "老师，请问这个问题怎么理解？",
    }
    response = await client.post(
        f"{BASE_URL}/{test_room.id}/questions",
        json=payload,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["data"]["content"] == "老师，请问这个问题怎么理解？"
    assert data["data"]["type"] == "question"
    assert data["data"]["status"] == "pending"
    assert data["data"]["display_name"] is not None


@pytest.mark.asyncio
async def test_submit_question_closed_room(client: AsyncClient, db_session, test_room):
    """测试向已关闭教室提交提问时返回错误。"""
    test_room.status = "closed"
    await db_session.flush()

    payload = {
        "content": "这个问题能问吗？",
    }
    response = await client.post(
        f"{BASE_URL}/{test_room.id}/questions",
        json=payload,
    )

    assert response.status_code == 400
    data = response.json()
    assert "已关闭" in data["detail"]


@pytest.mark.asyncio
async def test_get_questions(client: AsyncClient, test_room_with_question):
    """测试获取教室的提问列表。"""
    room, question = test_room_with_question

    response = await client.get(
        f"{BASE_URL}/{room.id}/questions",
    )

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert isinstance(data["data"], list)
    assert len(data["data"]) >= 1


@pytest.mark.asyncio
async def test_get_questions_by_status(client: AsyncClient, test_room_with_question):
    """测试按状态筛选提问列表。"""
    room, question = test_room_with_question

    response = await client.get(
        f"{BASE_URL}/{room.id}/questions",
        params={"status": "pending"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    for item in data["data"]:
        assert item["status"] == "pending"


@pytest.mark.asyncio
async def test_approve_question(client: AsyncClient, auth_headers: dict, test_room_with_question):
    """测试教师批准提问。"""
    room, question = test_room_with_question

    response = await client.patch(
        f"{BASE_URL}/{room.id}/questions/{question.id}/approve",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["data"]["status"] == "approved"


@pytest.mark.asyncio
async def test_reject_question(client: AsyncClient, auth_headers: dict, test_room_with_question):
    """测试教师拒绝提问。"""
    room, question = test_room_with_question

    response = await client.patch(
        f"{BASE_URL}/{room.id}/questions/{question.id}/reject",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["data"]["status"] == "rejected"


@pytest.mark.asyncio
async def test_submit_vote(client: AsyncClient, test_room):
    """测试学生成功提交投票。"""
    payload = {
        "vote_option": "选项A",
    }
    response = await client.post(
        f"{BASE_URL}/{test_room.id}/votes",
        json=payload,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["data"]["type"] == "vote"
    assert data["data"]["status"] == "approved"


@pytest.mark.asyncio
async def test_vote_results(client: AsyncClient, db_session, test_room):
    """测试获取投票结果。"""
    from app.models.interaction import Interaction

    # 创建一个投票记录作为投票主题
    vote_id = uuid.uuid4()
    vote = Interaction(
        id=vote_id,
        room_id=test_room.id,
        content="",
        type="vote",
        status="approved",
        vote_option="选项A",
    )
    db_session.add(vote)

    # 创建多个投票记录
    for option in ["选项A", "选项A", "选项B"]:
        vote_record = Interaction(
            id=uuid.uuid4(),
            room_id=test_room.id,
            content=str(vote_id),
            type="vote",
            status="approved",
            vote_option=option,
        )
        db_session.add(vote_record)

    await db_session.flush()

    response = await client.get(
        f"{BASE_URL}/{test_room.id}/votes/{vote_id}/results",
    )

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["data"]["vote_id"] == str(vote_id)
    assert data["data"]["total_votes"] == 3

    # 验证各选项的票数
    options_map = {item["option"]: item["count"] for item in data["data"]["options"]}
    assert options_map.get("选项A", 0) == 2
    assert options_map.get("选项B", 0) == 1
