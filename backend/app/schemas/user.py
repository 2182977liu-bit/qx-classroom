"""用户相关 Schema。

定义用户注册、登录、响应和令牌的数据验证结构。
"""

import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    """用户注册请求。

    Attributes:
        email: 用户邮箱地址。
        password: 用户密码。
        display_name: 用户显示名称。
    """

    email: EmailStr = Field(..., description="用户邮箱地址")
    password: str = Field(..., min_length=6, max_length=128, description="用户密码，至少6位")
    display_name: str = Field(..., min_length=1, max_length=100, description="用户显示名称")


class UserLogin(BaseModel):
    """用户登录请求。

    Attributes:
        email: 用户邮箱地址。
        password: 用户密码。
    """

    email: EmailStr = Field(..., description="用户邮箱地址")
    password: str = Field(..., description="用户密码")


class UserResponse(BaseModel):
    """用户信息响应。

    Attributes:
        id: 用户唯一标识。
        email: 用户邮箱。
        display_name: 用户显示名称。
        role: 用户角色。
        is_active: 账户是否激活。
        created_at: 账户创建时间。
    """

    id: uuid.UUID
    email: str
    display_name: str
    role: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    """认证令牌响应。

    Attributes:
        access_token: JWT 访问令牌。
        token_type: 令牌类型，默认 "bearer"。
    """

    access_token: str = Field(..., description="JWT 访问令牌")
    token_type: str = Field(default="bearer", description="令牌类型")
