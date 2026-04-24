"""敏感词过滤器模块。

基于 DFA（确定有限状态自动机）算法实现的高性能敏感词过滤组件。
支持敏感词的加载、检测、替换以及运行时动态增删操作。
适用于教育场景下的内容审核和消息过滤。
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


class SensitiveFilter:
    """基于 DFA 算法的敏感词过滤器。

    使用字典树（Trie）构建 DFA 状态机，实现高效的敏感词匹配。
    支持从文件或列表加载敏感词，并提供运行时动态增删功能。

    Attributes:
        _trie: DFA 状态机的字典树根节点。
        _loaded: 标记敏感词库是否已加载。
        _word_set: 已加载的敏感词集合，用于动态删除时查找。

    Example:
        >>> sf = SensitiveFilter()
        >>> sf.load_words(word_list=["敏感词1", "敏感词2"])
        >>> sf.contains("这是一段包含敏感词1的文本")
        True
        >>> sf.filter("这是一段包含敏感词1的文本")
        ('这是一段包含****的文本', True)
    """

    def __init__(self) -> None:
        """初始化敏感词过滤器，创建空的 DFA 字典树。"""
        self._trie: dict = {}
        self._loaded: bool = False
        self._word_set: set[str] = set()

    def load_words(
        self,
        word_list: list[str] | None = None,
        file_path: str | None = None,
    ) -> None:
        """加载敏感词库。

        可以从列表或文件中加载敏感词，两者可以同时使用。
        文件格式要求每行一个敏感词，支持 # 开头的注释行。

        Args:
            word_list: 敏感词列表，每个元素为一个敏感词。
            file_path: 敏感词文件路径，每行一个敏感词。
        """
        if word_list:
            for word in word_list:
                word = word.strip()
                if word:
                    self._add_word(word)

        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        # 跳过空行和注释行
                        if line and not line.startswith("#"):
                            self._add_word(line)
            except FileNotFoundError:
                logger.error("敏感词文件不存在: %s", file_path)
            except Exception as e:
                logger.error("加载敏感词文件失败: %s", e)

        self._loaded = True
        logger.info("敏感词库加载完成，共 %d 个敏感词", len(self._word_set))

    def _add_word(self, word: str) -> None:
        """将单个敏感词添加到 DFA 字典树中。

        逐字符遍历敏感词，在字典树中创建对应的节点路径，
        最后一个字符节点标记为终止节点。

        Args:
            word: 要添加的敏感词字符串。
        """
        if not word:
            return

        self._word_set.add(word)
        node = self._trie
        for char in word:
            if char not in node:
                node[char] = {}
            node = node[char]
        # 使用特殊键标记词的结尾
        node["_end_"] = True

    def contains(self, text: str) -> bool:
        """检查文本中是否包含敏感词。

        使用 DFA 算法扫描文本，一旦发现任何敏感词立即返回 True。

        Args:
            text: 待检测的文本字符串。

        Returns:
            文本包含敏感词返回 True，否则返回 False。
        """
        if not text or not self._loaded:
            return False

        for i in range(len(text)):
            node = self._trie
            for j in range(i, len(text)):
                char = text[j]
                if char not in node:
                    break
                node = node[char]
                if node.get("_end_"):
                    return True
        return False

    def find_all(self, text: str) -> list[str]:
        """查找文本中包含的所有敏感词。

        使用 DFA 算法扫描文本，收集所有匹配到的敏感词，
        返回去重后的敏感词列表。

        Args:
            text: 待检测的文本字符串。

        Returns:
            文本中找到的所有敏感词列表（已去重）。
        """
        if not text or not self._loaded:
            return []

        found: set[str] = set()
        for i in range(len(text)):
            node = self._trie
            for j in range(i, len(text)):
                char = text[j]
                if char not in node:
                    break
                node = node[char]
                if node.get("_end_"):
                    found.add(text[i : j + 1])
        return list(found)

    def filter(self, text: str, replace_char: str = "*") -> tuple[str, bool]:
        """过滤文本中的敏感词。

        将文本中所有匹配到的敏感词替换为指定字符（默认为 *），
        替换后的字符长度与原敏感词长度一致。

        Args:
            text: 待过滤的文本字符串。
            replace_char: 用于替换敏感词的字符，默认为 '*'。

        Returns:
            元组 (filtered_text, had_sensitive)：
            - filtered_text: 过滤后的文本。
            - had_sensitive: 是否检测到敏感词。
        """
        if not text or not self._loaded:
            return text, False

        text_list = list(text)
        had_sensitive = False

        for i in range(len(text)):
            node = self._trie
            match_end = -1
            for j in range(i, len(text)):
                char = text[j]
                if char not in node:
                    break
                node = node[char]
                if node.get("_end_"):
                    match_end = j

            # 使用最长匹配结果进行替换
            if match_end != -1:
                for k in range(i, match_end + 1):
                    text_list[k] = replace_char
                had_sensitive = True

        return "".join(text_list), had_sensitive

    def add_word_dynamic(self, word: str) -> None:
        """在运行时动态添加敏感词。

        将新敏感词添加到 DFA 字典树中，无需重新加载整个词库。
        如果词已存在则跳过。

        Args:
            word: 要添加的敏感词字符串。
        """
        word = word.strip()
        if word and word not in self._word_set:
            self._add_word(word)
            logger.info("动态添加敏感词: %s", word)

    def remove_word_dynamic(self, word: str) -> None:
        """在运行时动态移除敏感词。

        从 DFA 字典树中移除指定敏感词。
        注意：此方法仅移除词的终止标记，不会删除字典树中的中间节点，
        这是为了避免影响其他共享中间节点的敏感词。

        Args:
            word: 要移除的敏感词字符串。
        """
        word = word.strip()
        if not word or word not in self._word_set:
            return

        # 遍历字典树找到词的终止节点
        node = self._trie
        path: list[tuple[dict, str]] = []  # 记录路径用于可能的清理
        for char in word:
            if char not in node:
                return
            path.append((node, char))
            node = node[char]

        # 移除终止标记
        if "_end_" in node:
            del node["_end_"]
            self._word_set.discard(word)
            logger.info("动态移除敏感词: %s", word)

            # 如果该节点没有其他子节点，尝试向上清理空节点
            if not node:
                for parent_node, char in reversed(path):
                    if not parent_node[char]:
                        del parent_node[char]
                    else:
                        break


# 全局敏感词过滤器单例
sensitive_filter = SensitiveFilter()
