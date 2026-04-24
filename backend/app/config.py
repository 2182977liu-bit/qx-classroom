from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """应用全局配置，通过环境变量或 .env 文件加载"""

    PROJECT_NAME: str = "青心·课堂"
    DEBUG: bool = False
    DATABASE_URL: str = "postgresql+asyncpg://edu:edu_dev_123@localhost:5432/edu_platform"
    REDIS_URL: str = "redis://localhost:6379/0"
    SECRET_KEY: str = "change-me-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    BACKEND_CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:8080"]
    UPLOAD_DIR: str = "/app/uploads"

    class Config:
        case_sensitive = True
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    """获取全局配置单例（带缓存）"""
    return Settings()
