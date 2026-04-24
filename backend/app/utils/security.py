"""JWT 令牌和密码哈希工具模块。

提供 JWT 令牌的创建与验证、密码哈希生成与校验、以及房间码生成等功能。
"""

import string
import random
from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
from fastapi import HTTPException, status
from jose import JWTError, jwt
from app.config import get_settings

settings = get_settings()

# JWT 配置
ALGORITHM = "HS256"


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """创建 JWT 访问令牌。

    Args:
        data: 要编码到令牌中的载荷数据，通常包含 sub（用户ID）等字段。
        expires_delta: 令牌有效期，若为 None 则使用配置中的默认值。

    Returns:
        编码后的 JWT 令牌字符串。
    """
    to_encode = data.copy()
    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    expire = datetime.now(timezone.utc) + expires_delta
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> dict[str, Any]:
    """验证并解码 JWT 令牌。

    Args:
        token: 待验证的 JWT 令牌字符串。

    Returns:
        解码后的令牌载荷字典。

    Raises:
        HTTPException: 令牌无效或已过期时抛出 401 异常。
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证令牌或令牌已过期",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_password_hash(password: str) -> str:
    """生成密码的 bcrypt 哈希值。

    Args:
        password: 明文密码。

    Returns:
        bcrypt 哈希后的密码字符串。
    """
    password_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """校验明文密码与哈希密码是否匹配。

    Args:
        plain_password: 用户输入的明文密码。
        hashed_password: 数据库中存储的哈希密码。

    Returns:
        密码匹配返回 True，否则返回 False。
    """
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except Exception:
        return False


def generate_room_code() -> str:
    """生成随机的6位字母数字房间码。

    使用大写字母和数字的组合，确保房间码易于口头传达。

    Returns:
        6位随机字母数字字符串，如 "A3K9X2"。
    """
    characters = string.ascii_uppercase + string.digits
    # 排除容易混淆的字符：0/O、1/I/L
    exclude = {"0", "O", "1", "I", "L"}
    characters = [c for c in characters if c not in exclude]
    return "".join(random.choices(characters, k=6))
