"""课件 API 测试模块。

测试课件的创建、列表查询和筛选功能。
"""

import pytest
from httpx import AsyncClient

BASE_URL = "/api/v1/presentations"


@pytest.mark.asyncio
async def test_create_presentation(client: AsyncClient, auth_headers: dict):
    """测试教师成功创建课件。"""
    payload = {
        "title": "新课件",
        "description": "这是一个新课件",
        "grade": "小学5年级",
        "subject": "青春期",
        "is_public": True,
    }
    response = await client.post(
        f"{BASE_URL}/",
        json=payload,
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["data"]["title"] == "新课件"
    assert data["data"]["grade"] == "小学5年级"
    assert data["data"]["subject"] == "青春期"
    assert data["data"]["is_public"] is True


@pytest.mark.asyncio
async def test_create_presentation_unauthorized(client: AsyncClient):
    """测试未认证用户创建课件时返回 401。"""
    payload = {
        "title": "未认证课件",
        "grade": "小学4年级",
        "subject": "身体认知",
    }
    response = await client.post(f"{BASE_URL}/", json=payload)

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_list_presentations(client: AsyncClient, test_presentation):
    """测试获取课件列表。"""
    response = await client.get(f"{BASE_URL}/")

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["data"]["total"] >= 1
    assert len(data["data"]["items"]) >= 1


@pytest.mark.asyncio
async def test_filter_by_grade(client: AsyncClient, test_presentation):
    """测试按年级筛选课件。"""
    response = await client.get(
        f"{BASE_URL}/",
        params={"grade": test_presentation.grade},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    # 所有返回的课件都应匹配筛选条件
    for item in data["data"]["items"]:
        assert item["grade"] == test_presentation.grade


@pytest.mark.asyncio
async def test_filter_by_nonexistent_grade(client: AsyncClient, test_presentation):
    """测试按不存在的年级筛选时返回空列表。"""
    response = await client.get(
        f"{BASE_URL}/",
        params={"grade": "不存在的年级"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["data"]["total"] == 0
    assert len(data["data"]["items"]) == 0


@pytest.mark.asyncio
async def test_filter_by_subject(client: AsyncClient, test_presentation):
    """测试按学科筛选课件。"""
    response = await client.get(
        f"{BASE_URL}/",
        params={"subject": test_presentation.subject},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    for item in data["data"]["items"]:
        assert item["subject"] == test_presentation.subject


@pytest.mark.asyncio
async def test_get_presentation_detail(client: AsyncClient, test_presentation):
    """测试获取课件详情。"""
    response = await client.get(f"{BASE_URL}/{test_presentation.id}")

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["data"]["id"] == str(test_presentation.id)
    assert data["data"]["title"] == test_presentation.title


@pytest.mark.asyncio
async def test_get_presentation_not_found(client: AsyncClient):
    """测试获取不存在的课件时返回 404。"""
    import uuid

    fake_id = str(uuid.uuid4())
    response = await client.get(f"{BASE_URL}/{fake_id}")

    assert response.status_code == 404
