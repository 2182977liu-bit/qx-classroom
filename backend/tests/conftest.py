"""Pytest 全局测试配置和公共 fixtures。

使用 SQLite 内存数据库进行测试，避免依赖 PostgreSQL。
通过依赖覆盖机制替换应用中的数据库会话。
"""

import asyncio
import uuid
from collections.abc import AsyncGenerator
from unittest.mock import AsyncMock

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.models.base import Base
from app.utils.security import get_password_hash


# ============================================================
# 测试数据库引擎（SQLite 内存数据库）
# ============================================================

TEST_DATABASE_URL = "sqlite+aiosqlite:///"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
)

TestSessionLocal = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# ============================================================
# 数据库会话 fixtures
# ============================================================


@pytest.fixture(autouse=True)
async def setup_database():
    """每个测试前创建所有表，测试后清理所有表。"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
    """覆盖应用中的 get_db 依赖，使用测试数据库会话。"""
    async with TestSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


@pytest.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """提供独立的测试数据库会话。"""
    async with TestSessionLocal() as session:
        yield session


# ============================================================
# 测试客户端 fixtures
# ============================================================


@pytest.fixture
async def app():
    """创建测试用 FastAPI 应用实例，覆盖数据库依赖。"""
    from app.main import app
    from app.database import get_db

    app.dependency_overrides[get_db] = override_get_db
    yield app
    app.dependency_overrides.clear()


@pytest.fixture
async def client(app) -> AsyncGenerator[AsyncClient, None]:
    """创建异步测试客户端。"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


# ============================================================
# 测试用户 fixtures
# ============================================================


@pytest.fixture
async def test_teacher(db_session: AsyncSession):
    """在数据库中创建一个测试教师用户。"""
    from app.models.user import User

    teacher = User(
        id=uuid.uuid4(),
        email="teacher@test.com",
        password_hash=get_password_hash("teacher123"),
        display_name="测试教师",
        role="teacher",
        is_active=True,
    )
    db_session.add(teacher)
    await db_session.flush()
    await db_session.refresh(teacher)
    return teacher


@pytest.fixture
async def test_student(db_session: AsyncSession):
    """在数据库中创建一个测试学生用户。"""
    from app.models.user import User

    student = User(
        id=uuid.uuid4(),
        email="student@test.com",
        password_hash=get_password_hash("student123"),
        display_name="测试学生",
        role="student",
        is_active=True,
    )
    db_session.add(student)
    await db_session.flush()
    await db_session.refresh(student)
    return student


@pytest.fixture
async def auth_token(test_teacher) -> str:
    """获取测试教师的 JWT 认证令牌。"""
    from app.utils.security import create_access_token

    return create_access_token(
        data={"sub": str(test_teacher.id), "username": test_teacher.display_name}
    )


@pytest.fixture
async def auth_headers(auth_token: str) -> dict[str, str]:
    """构建带 Bearer Token 的请求头。"""
    return {"Authorization": f"Bearer {auth_token}"}


# ============================================================
# 测试教室 fixtures
# ============================================================


@pytest.fixture
async def test_room(db_session: AsyncSession, test_teacher):
    """在数据库中创建一个测试教室。"""
    from app.models.room import Room

    room = Room(
        id=uuid.uuid4(),
        teacher_id=test_teacher.id,
        room_code="ABC123",
        title="测试教室",
        subject="数学",
        status="active",
        max_students=50,
    )
    db_session.add(room)
    await db_session.flush()
    await db_session.refresh(room)
    return room


@pytest.fixture
async def test_room_with_question(db_session: AsyncSession, test_room):
    """创建一个包含提问的测试教室。"""
    from app.models.interaction import Interaction

    question = Interaction(
        id=uuid.uuid4(),
        room_id=test_room.id,
        content="这是一个测试提问",
        type="question",
        status="pending",
        display_name="学生1",
    )
    db_session.add(question)
    await db_session.flush()
    await db_session.refresh(question)
    return test_room, question


@pytest.fixture
async def test_presentation(db_session: AsyncSession, test_teacher):
    """在数据库中创建一个测试课件。"""
    from app.models.presentation import Presentation

    presentation = Presentation(
        id=uuid.uuid4(),
        title="测试课件",
        description="这是一个测试课件描述",
        grade="小学4年级",
        subject="身体认知",
        file_path="/uploads/test.pptx",
        slide_count=10,
        is_public=True,
        created_by=test_teacher.id,
    )
    db_session.add(presentation)
    await db_session.flush()
    await db_session.refresh(presentation)
    return presentation
