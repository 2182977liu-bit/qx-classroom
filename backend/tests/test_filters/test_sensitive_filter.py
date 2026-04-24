"""敏感词过滤器测试模块。

测试 SensitiveFilter 的检测、替换和动态增删功能。
"""

import pytest

from app.filters.sensitive_filter import SensitiveFilter


@pytest.fixture
def filter_instance():
    """创建一个已加载敏感词的过滤器实例。"""
    sf = SensitiveFilter()
    sf.load_words(word_list=["暴力", "色情", "赌博", "毒品", "敏感词"])
    return sf


class TestContainsSensitiveWord:
    """敏感词检测测试。"""

    def test_contains_sensitive_word(self, filter_instance: SensitiveFilter):
        """测试文本包含敏感词时返回 True。"""
        assert filter_instance.contains("这是一段包含暴力的文本") is True
        assert filter_instance.contains("色情内容") is True
        assert filter_instance.contains("网络赌博") is True

    def test_no_sensitive_words(self, filter_instance: SensitiveFilter):
        """测试文本不包含敏感词时返回 False。"""
        assert filter_instance.contains("这是一段正常的文本") is False
        assert filter_instance.contains("今天天气很好") is False

    def test_empty_text(self, filter_instance: SensitiveFilter):
        """测试空文本返回 False。"""
        assert filter_instance.contains("") is False

    def test_unloaded_filter(self):
        """测试未加载词库的过滤器返回 False。"""
        sf = SensitiveFilter()
        assert sf.contains("暴力") is False


class TestFilterReplacesWords:
    """敏感词替换测试。"""

    def test_filter_replaces_words(self, filter_instance: SensitiveFilter):
        """测试过滤后敏感词被替换为星号。"""
        text = "这是一段包含暴力和色情的文本"
        filtered, had_sensitive = filter_instance.filter(text)

        assert had_sensitive is True
        assert "暴力" not in filtered
        assert "色情" not in filtered
        assert "**" in filtered
        assert "**" in filtered

    def test_filter_preserves_text_length(self, filter_instance: SensitiveFilter):
        """测试替换后文本长度不变。"""
        text = "这段文本包含赌博内容"
        filtered, had_sensitive = filter_instance.filter(text)

        assert len(text) == len(filtered)

    def test_filter_no_sensitive_words(self, filter_instance: SensitiveFilter):
        """测试不含敏感词的文本过滤后不变。"""
        text = "这是一段正常的文本"
        filtered, had_sensitive = filter_instance.filter(text)

        assert had_sensitive is False
        assert filtered == text

    def test_filter_custom_replace_char(self, filter_instance: SensitiveFilter):
        """测试使用自定义替换字符。"""
        text = "包含暴力内容"
        filtered, had_sensitive = filter_instance.filter(text, replace_char="#")

        assert had_sensitive is True
        assert "##" in filtered
        assert "暴力" not in filtered

    def test_filter_empty_text(self, filter_instance: SensitiveFilter):
        """测试过滤空文本。"""
        filtered, had_sensitive = filter_instance.filter("")
        assert had_sensitive is False
        assert filtered == ""


class TestFindAllWords:
    """查找所有敏感词测试。"""

    def test_find_all_words(self, filter_instance: SensitiveFilter):
        """测试查找文本中所有敏感词。"""
        text = "这段文本包含暴力和色情以及赌博"
        found = filter_instance.find_all(text)

        assert "暴力" in found
        assert "色情" in found
        assert "赌博" in found
        assert len(found) == 3

    def test_find_all_no_words(self, filter_instance: SensitiveFilter):
        """测试文本不含敏感词时返回空列表。"""
        text = "正常文本"
        found = filter_instance.find_all(text)

        assert found == []

    def test_find_all_deduplication(self, filter_instance: SensitiveFilter):
        """测试重复出现的敏感词只返回一次。"""
        text = "暴力暴力暴力"
        found = filter_instance.find_all(text)

        assert found == ["暴力"]

    def test_find_all_empty_text(self, filter_instance: SensitiveFilter):
        """测试查找空文本时返回空列表。"""
        found = filter_instance.find_all("")
        assert found == []


class TestDynamicOperations:
    """动态增删敏感词测试。"""

    def test_add_dynamic_word(self, filter_instance: SensitiveFilter):
        """测试动态添加敏感词后能被检测到。"""
        assert filter_instance.contains("新添加的词语") is False

        filter_instance.add_word_dynamic("新添加的词语")

        assert filter_instance.contains("包含新添加的词语的文本") is True

    def test_add_duplicate_dynamic_word(self, filter_instance: SensitiveFilter):
        """测试重复添加同一敏感词不会导致重复。"""
        filter_instance.add_word_dynamic("新词")
        count_before = len(filter_instance._word_set)

        filter_instance.add_word_dynamic("新词")
        count_after = len(filter_instance._word_set)

        assert count_before == count_after

    def test_remove_dynamic_word(self, filter_instance: SensitiveFilter):
        """测试动态移除敏感词后不再被检测到。"""
        assert filter_instance.contains("暴力") is True

        filter_instance.remove_word_dynamic("暴力")

        assert filter_instance.contains("暴力") is False

    def test_remove_nonexistent_word(self, filter_instance: SensitiveFilter):
        """测试移除不存在的敏感词时不报错。"""
        # 移除不存在的词不应抛出异常
        filter_instance.remove_word_dynamic("不存在的词")

    def test_remove_and_re_add_word(self, filter_instance: SensitiveFilter):
        """测试移除后重新添加敏感词能正常工作。"""
        filter_instance.remove_word_dynamic("毒品")
        assert filter_instance.contains("毒品") is False

        filter_instance.add_word_dynamic("毒品")
        assert filter_instance.contains("毒品") is True

    def test_add_empty_word(self, filter_instance: SensitiveFilter):
        """测试添加空字符串时不报错。"""
        filter_instance.add_word_dynamic("")
        filter_instance.add_word_dynamic("   ")

        # 词库大小不应变化
        assert "   " not in filter_instance._word_set
