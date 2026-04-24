"""课堂互动路由模块。

提供提问、投票等课堂互动功能的 API 端点。
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.schemas.interaction import (
    QuestionSubmit,
    QuestionResponse,
    VoteSubmit,
    VoteResult,
    VoteOptionResult,
)
from app.schemas.common import APIResponse
from app.services import interaction_service
from app.exceptions import NotFoundError, ForbiddenError

router = APIRouter()


@router.post("/{room_id}/questions", response_model=APIResponse[QuestionResponse], summary="提交匿名提问")
async def submit_question(
    room_id: str,
    question_data: QuestionSubmit,
    db: AsyncSession = Depends(get_db),
):
    """学生提交匿名课堂提问。

    无需登录认证。系统自动生成匿名显示名称（如"学生1"）。
    提问需教师审核后才会展示。
    """
    interaction = await interaction_service.submit_question(db, room_id, question_data.content)
    return APIResponse(data=QuestionResponse.model_validate(interaction))


@router.get("/{room_id}/questions", response_model=APIResponse[list[QuestionResponse]], summary="获取课堂提问列表")
async def get_room_questions(
    room_id: str,
    status: str | None = Query(None, description="按状态筛选：pending/approved/rejected/displayed"),
    db: AsyncSession = Depends(get_db),
):
    """获取教室内的提问列表。

    支持按状态筛选。无需登录认证。
    """
    questions = await interaction_service.get_room_questions(db, room_id, status)
    return APIResponse(data=[QuestionResponse.model_validate(q) for q in questions])


@router.patch(
    "/{room_id}/questions/{question_id}/approve",
    response_model=APIResponse[QuestionResponse],
    summary="批准提问",
)
async def approve_question(
    room_id: str,
    question_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """教师批准学生的提问。

    批准后提问将在教师端可见，可进一步选择展示在大屏上。
    需要教师身份登录。
    """
    interaction = await interaction_service.approve_question(db, question_id)
    return APIResponse(data=QuestionResponse.model_validate(interaction))


@router.patch(
    "/{room_id}/questions/{question_id}/reject",
    response_model=APIResponse[QuestionResponse],
    summary="拒绝提问",
)
async def reject_question(
    room_id: str,
    question_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """教师拒绝学生的提问。

    拒绝后提问将不会展示。需要教师身份登录。
    """
    interaction = await interaction_service.reject_question(db, question_id)
    return APIResponse(data=QuestionResponse.model_validate(interaction))


@router.patch(
    "/{room_id}/questions/{question_id}/display",
    response_model=APIResponse[QuestionResponse],
    summary="展示提问",
)
async def display_question(
    room_id: str,
    question_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """教师将提问展示在教室大屏上。

    展示后所有学生都能看到该提问。需要教师身份登录。
    """
    interaction = await interaction_service.display_question(db, question_id)
    return APIResponse(data=QuestionResponse.model_validate(interaction))


@router.post("/{room_id}/votes", response_model=APIResponse[QuestionResponse], summary="提交投票")
async def submit_vote(
    room_id: str,
    vote_data: VoteSubmit,
    db: AsyncSession = Depends(get_db),
):
    """学生提交课堂投票。

    无需登录认证。学生选择一个投票选项进行投票。
    """
    interaction = await interaction_service.submit_vote(
        db,
        room_id,
        vote_data.vote_option,
        str(vote_data.vote_id) if vote_data.vote_id else None,
    )
    return APIResponse(data=QuestionResponse.model_validate(interaction))


@router.get(
    "/{room_id}/votes/{vote_id}/results",
    response_model=APIResponse[VoteResult],
    summary="获取投票结果",
)
async def get_vote_results(
    room_id: str,
    vote_id: str,
    db: AsyncSession = Depends(get_db),
):
    """获取课堂投票的实时统计结果。

    返回各选项的票数和总投票数。无需登录认证。
    """
    result = await interaction_service.get_vote_results(db, room_id, vote_id)

    options = [VoteOptionResult(option=item["option"], count=item["count"]) for item in result["options"]]

    return APIResponse(data=VoteResult(
        vote_id=result["vote_id"],
        options=options,
        total_votes=result["total_votes"],
    ))
