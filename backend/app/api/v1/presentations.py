"""课件路由模块。

提供课件的创建、列表查询和详情获取等 API 端点。
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.presentation import PresentationCreate, PresentationResponse, PresentationList
from app.schemas.common import APIResponse
from app.services import presentation_service
from app.exceptions import NotFoundError

router = APIRouter()


@router.post("/", response_model=APIResponse[PresentationResponse], summary="创建课件")
async def create_presentation(
    presentation_data: PresentationCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """创建新课件。

    需要教师身份登录。课件按年级和学科分类。
    """
    user_id = current_user["user_id"]
    presentation = await presentation_service.create_presentation(db, presentation_data, user_id)
    return APIResponse(data=await _build_presentation_response(presentation, db))


@router.get("/", response_model=APIResponse[PresentationList], summary="获取课件列表")
async def list_presentations(
    grade: str | None = Query(None, description="按年级筛选，如 小学4年级"),
    subject: str | None = Query(None, description="按学科筛选，如 身体认知"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    db: AsyncSession = Depends(get_db),
):
    """获取公开课件列表，支持按年级和学科筛选，支持分页。

    无需登录认证。
    """
    result = await presentation_service.get_presentations(db, grade, subject, page, page_size)

    items = []
    for presentation in result["items"]:
        response = await _build_presentation_response(presentation, db)
        items.append(response)

    return APIResponse(data=PresentationList(
        items=items,
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        pages=result["pages"],
    ))


@router.get("/{presentation_id}", response_model=APIResponse[PresentationResponse], summary="获取课件详情")
async def get_presentation(
    presentation_id: str,
    db: AsyncSession = Depends(get_db),
):
    """根据课件 ID 获取课件详细信息。

    无需登录认证。
    """
    presentation = await presentation_service.get_presentation_by_id(db, presentation_id)
    if not presentation:
        raise NotFoundError(detail="课件不存在")

    return APIResponse(data=await _build_presentation_response(presentation, db))


async def _build_presentation_response(
    presentation,
    db: AsyncSession,
) -> PresentationResponse:
    """构建课件响应对象，包含创建者名称。"""
    # 查询创建者名称
    created_by_name = None
    stmt = select(User.display_name).where(User.id == presentation.created_by)
    result = await db.execute(stmt)
    created_by_name = result.scalar_one_or_none()

    return PresentationResponse(
        id=presentation.id,
        title=presentation.title,
        description=presentation.description,
        grade=presentation.grade,
        subject=presentation.subject,
        file_path=presentation.file_path,
        slide_count=presentation.slide_count,
        is_public=presentation.is_public,
        created_by_name=created_by_name,
        created_at=presentation.created_at,
    )
