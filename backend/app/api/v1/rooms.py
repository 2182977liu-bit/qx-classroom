"""教室路由模块。

提供教室的创建、查询、加入和关闭等 API 端点。
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.schemas.room import RoomCreate, RoomResponse, RoomJoin
from app.schemas.common import APIResponse, PaginatedResponse
from app.services import room_service
from app.models.user import User
from app.models.room import Room
from app.exceptions import NotFoundError, BadRequestError

router = APIRouter()


@router.post("/", response_model=APIResponse[RoomResponse], summary="创建教室")
async def create_room(
    room_data: RoomCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """创建新教室。

    需要教师身份登录。自动生成6位房间码供学生加入。
    """
    teacher_id = current_user["user_id"]
    room = await room_service.create_room(db, teacher_id, room_data)
    return APIResponse(data=_build_room_response(room, db))


@router.get("/", response_model=APIResponse[PaginatedResponse[RoomResponse]], summary="获取我的教室列表")
async def list_my_rooms(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取当前教师创建的所有教室列表，支持分页。

    需要教师身份登录。
    """
    teacher_id = current_user["user_id"]
    rooms = await room_service.get_teacher_rooms(db, teacher_id)

    # 手动分页
    total = len(rooms)
    pages = (total + page_size - 1) // page_size if total > 0 else 0
    start = (page - 1) * page_size
    end = start + page_size
    paginated_rooms = rooms[start:end]

    items = [_build_room_response(room, db) for room in paginated_rooms]

    return APIResponse(data=PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    ))


@router.get("/{room_id}", response_model=APIResponse[RoomResponse], summary="获取教室详情")
async def get_room(
    room_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """根据教室 ID 获取教室详细信息。

    需要登录。
    """
    room = await room_service.get_room_by_id(db, room_id)
    if not room:
        raise NotFoundError(detail="教室不存在")

    return APIResponse(data=await _build_room_response_async(room, db))


@router.post("/{room_id}/close", response_model=APIResponse[RoomResponse], summary="关闭教室")
async def close_room(
    room_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """关闭教室并删除所有互动记录（下课即焚）。

    仅教室创建者可以关闭教室。关闭后学生将无法继续互动。
    """
    teacher_id = current_user["user_id"]
    room = await room_service.close_room(db, room_id, teacher_id)
    return APIResponse(data=await _build_room_response_async(room, db))


@router.post("/join", response_model=APIResponse[RoomResponse], summary="学生加入教室")
async def join_room(
    join_data: RoomJoin,
    db: AsyncSession = Depends(get_db),
):
    """学生通过6位房间码加入教室。

    无需登录认证，学生可匿名加入。
    """
    room = await room_service.get_room_by_code(db, join_data.room_code)
    if not room:
        raise NotFoundError(detail="教室不存在，请检查房间码")

    if room.status == "closed":
        raise BadRequestError(detail="教室已关闭，无法加入")

    return APIResponse(data=await _build_room_response_async(room, db))


def _build_room_response(room: Room, db: AsyncSession) -> RoomResponse:
    """同步构建教室响应对象（用于列表场景，不查询学生人数）。"""
    return RoomResponse(
        id=room.id,
        room_code=room.room_code,
        title=room.title,
        subject=room.subject,
        status=room.status,
        max_students=room.max_students,
        student_count=0,
        teacher_name=None,
        created_at=room.created_at,
        closed_at=room.closed_at,
    )


async def _build_room_response_async(room: Room, db: AsyncSession) -> RoomResponse:
    """异步构建教室响应对象，包含教师名称和学生人数。"""
    from sqlalchemy import select

    # 查询教师名称
    teacher_name = None
    stmt = select(User.display_name).where(User.id == room.teacher_id)
    result = await db.execute(stmt)
    teacher_name = result.scalar_one_or_none()

    # 查询学生人数
    student_count = await room_service.get_room_student_count(db, str(room.id))

    return RoomResponse(
        id=room.id,
        room_code=room.room_code,
        title=room.title,
        subject=room.subject,
        status=room.status,
        max_students=room.max_students,
        student_count=student_count,
        teacher_name=teacher_name,
        created_at=room.created_at,
        closed_at=room.closed_at,
    )
