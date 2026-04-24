"""互动相关 Schema。

定义提问、投票的提交和响应数据验证结构。
"""

import uuid
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class QuestionSubmit(BaseModel):
    """提问提交请求。

    Attributes:
        content: 提问内容文本。
    """

    content: str = Field(..., min_length=1, max_length=2000, description="提问内容")


class QuestionResponse(BaseModel):
    """提问/互动响应。

    Attributes:
        id: 互动唯一标识。
        content: 互动内容。
        type: 互动类型。
        status: 互动状态。
        display_name: 匿名显示名称。
        created_at: 互动创建时间。
    """

    id: uuid.UUID
    content: str
    type: str
    status: str
    display_name: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class VoteSubmit(BaseModel):
    """投票提交请求。

    Attributes:
        vote_option: 所选投票选项。
        vote_id: 投票 ID，可选（用于关联已有投票）。
    """

    vote_option: str = Field(..., min_length=1, max_length=50, description="所选投票选项")
    vote_id: Optional[uuid.UUID] = Field(None, description="投票 ID，用于关联已有投票")


class VoteOptionResult(BaseModel):
    """单个投票选项的结果。

    Attributes:
        option: 投票选项名称。
        count: 该选项的投票数。
    """

    option: str
    count: int = 0


class VoteResult(BaseModel):
    """投票结果响应。

    Attributes:
        vote_id: 投票唯一标识。
        options: 各投票选项及其计数。
        total_votes: 总投票数。
    """

    vote_id: uuid.UUID
    options: List[VoteOptionResult] = Field(default_factory=list, description="各投票选项及计数")
    total_votes: int = 0
