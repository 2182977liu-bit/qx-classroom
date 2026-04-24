"""用户认证 API 测试模块。

测试用户注册和登录接口的正确性。
"""

import pytest
from httpx import AsyncClient


BASE_URL = "/api/v1/auth"


@pytest.mark.asyncio
async def test_register_success(client: AsyncClient):
    """测试成功注册新用户。"""
    payload = {
        "email": "newuser@test.com",
        "password": "password123",
        "display_name": "新用户",
    }
    response = await client.post(f"{BASE_URL}/register", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert data["data"]["email"] == "newuser@test.com"
    assert data["data"]["display_name"] == "新用户"
    assert data["data"]["role"] == "teacher"
    assert data["data"]["is_active"] is True
    assert "id" in data["data"]


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient, test_teacher):
    """测试使用已注册邮箱注册时返回错误。"""
    payload = {
        "email": test_teacher.email,
        "password": "password123",
        "display_name": "重复用户",
    }
    response = await client.post(f"{BASE_URL}/register", json=payload)

    assert response.status_code == 400
    data = response.json()
    assert "已被注册" in data["detail"]


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, test_teacher):
    """测试使用正确凭证登录成功。"""
    payload = {
        "email": test_teacher.email,
        "password": "teacher123",
    }
    response = await client.post(f"{BASE_URL}/login", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert "access_token" in data["data"]
    assert data["data"]["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient, test_teacher):
    """测试使用错误密码登录时返回认证错误。"""
    payload = {
        "email": test_teacher.email,
        "password": "wrongpassword",
    }
    response = await client.post(f"{BASE_URL}/login", json=payload)

    assert response.status_code == 401
    data = response.json()
    assert "邮箱或密码错误" in data["detail"]


@pytest.mark.asyncio
async def test_login_nonexistent_email(client: AsyncClient):
    """测试使用不存在的邮箱登录时返回认证错误。"""
    payload = {
        "email": "nonexistent@test.com",
        "password": "password123",
    }
    response = await client.post(f"{BASE_URL}/login", json=payload)

    assert response.status_code == 401
    data = response.json()
    assert "邮箱或密码错误" in data["detail"]


@pytest.mark.asyncio
async def test_register_short_password(client: AsyncClient):
    """测试使用过短密码注册时返回验证错误。"""
    payload = {
        "email": "short@test.com",
        "password": "12345",
        "display_name": "短密码用户",
    }
    response = await client.post(f"{BASE_URL}/register", json=payload)

    assert response.status_code == 422
