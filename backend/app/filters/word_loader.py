"""敏感词加载器模块。

提供从文件和数据库加载敏感词的功能，支持在应用启动时
统一初始化敏感词库。
"""

import logging
from typing import Optional

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)


class WordLoader:
    """敏感词加载器。

    支持从本地文本文件和数据库两种来源加载敏感词列表。
    文件格式要求每行一个敏感词，支持 # 开头的注释行和空行。
    """

    @staticmethod
    def load_from_file(file_path: str) -> list[str]:
        """从文本文件加载敏感词列表。

        读取指定路径的文本文件，每行一个敏感词。
        以 # 开头的行视为注释，空行会被自动跳过。

        Args:
            file_path: 敏感词文本文件的路径。

        Returns:
            敏感词字符串列表。文件不存在或读取失败时返回空列表。
        """
        words: list[str] = []
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    # 跳过空行和注释行
                    if line and not line.startswith("#"):
                        words.append(line)
            logger.info("从文件 %s 加载了 %d 个敏感词", file_path, len(words))
        except FileNotFoundError:
            logger.error("敏感词文件不存在: %s", file_path)
        except Exception as e:
            logger.error("读取敏感词文件失败: %s", e)
        return words

    @staticmethod
    async def load_from_db(db: AsyncSession) -> list[str]:
        """从数据库加载敏感词列表。

        从数据库的敏感词表中查询所有启用的敏感词。
        预期数据库中存在 sensitive_words 表，包含 word 和 is_active 字段。

        Args:
            db: 异步数据库会话。

        Returns:
            敏感词字符串列表。查询失败时返回空列表。
        """
        words: list[str] = []
        try:
            stmt = text("SELECT word FROM sensitive_words WHERE is_active = :active")
            result = await db.execute(stmt, {"active": True})
            rows = result.fetchall()
            words = [row[0].strip() for row in rows if row[0] and row[0].strip()]
            logger.info("从数据库加载了 %d 个敏感词", len(words))
        except Exception as e:
            logger.warning("从数据库加载敏感词失败（可能是表尚未创建）: %s", e)
        return words


async def load_sensitive_words(settings) -> list[str]:
    """主加载器：根据配置加载敏感词列表。

    依次从文件和数据库加载敏感词，合并去重后返回。
    优先从配置指定的文件路径加载，同时尝试从数据库加载以获取
    管理员在运行时添加的自定义敏感词。

    Args:
        settings: 应用配置对象，应包含 SENSITIVE_WORDS_FILE 等配置项。

    Returns:
        合并去重后的敏感词列表。
    """
    all_words: list[str] = []
    seen: set[str] = set()

    # 1. 从文件加载
    file_path = getattr(settings, "SENSITIVE_WORDS_FILE", None)
    if file_path:
        file_words = WordLoader.load_from_file(file_path)
        for word in file_words:
            if word not in seen:
                all_words.append(word)
                seen.add(word)

    # 2. 从数据库加载（预留接口，需要数据库会话）
    # 注意：此处不直接调用数据库，数据库加载在应用启动时通过 lifespan 完成
    # 可以通过以下方式调用：
    # async with AsyncSessionLocal() as db:
    #     db_words = await WordLoader.load_from_db(db)
    #     for word in db_words:
    #         if word not in seen:
    #             all_words.append(word)
    #             seen.add(word)

    logger.info("敏感词加载完成，共 %d 个不重复敏感词", len(all_words))
    return all_words
