"""
Token计数器测试 / Token Counter Tests

测试TokenCounter类的计数功能，包括精确计数和估算计数。
Tests TokenCounter class counting functionality including precise and estimation modes.
"""

import pytest

from compresskit.token_counter import TokenCounter


class TestTokenCounterInit:
    """TokenCounter初始化测试 / TokenCounter initialization tests"""

    def test_default_init(self) -> None:
        """测试默认初始化 / Test default initialization"""
        tc = TokenCounter()
        assert tc.use_tiktoken is True

    def test_init_without_tiktoken(self) -> None:
        """测试不使用tiktoken初始化 / Test initialization without tiktoken"""
        tc = TokenCounter(use_tiktoken=False)
        assert tc.use_tiktoken is False
        assert tc.is_tiktoken_available is False

    def test_tiktoken_availability_check(self) -> None:
        """测试tiktoken可用性检查 / Test tiktoken availability check"""
        tc = TokenCounter(use_tiktoken=True)
        # 在没有安装tiktoken的环境中应该返回False
        # Should return False in environments without tiktoken
        is_available = tc.is_tiktoken_available
        assert isinstance(is_available, bool)


class TestTokenCounting:
    """Token计数测试 / Token counting tests"""

    def test_empty_text(self) -> None:
        """测试空文本计数 / Test empty text counting"""
        tc = TokenCounter(use_tiktoken=False)
        assert tc.count("") == 0

    def test_english_text_count(self) -> None:
        """测试英文文本计数 / Test English text counting"""
        tc = TokenCounter(use_tiktoken=False)
        text = "Hello world, this is a test."
        count = tc.count(text)
        assert count > 0
        # 英文约4字符/token / English ~4 chars/token
        assert count < len(text)

    def test_chinese_text_count(self) -> None:
        """测试中文文本计数 / Test Chinese text counting"""
        tc = TokenCounter(use_tiktoken=False)
        text = "这是一个中文测试文本。"
        count = tc.count(text)
        assert count > 0
        # 中文约1.5字符/token / Chinese ~1.5 chars/token
        assert count >= len(text) // 3

    def test_mixed_text_count(self) -> None:
        """测试中英混合文本计数 / Test mixed Chinese-English text counting"""
        tc = TokenCounter(use_tiktoken=False)
        text = "Hello世界，this is 混合文本。"
        count = tc.count(text)
        assert count > 0

    def test_code_text_count(self) -> None:
        """测试代码文本计数 / Test code text counting"""
        tc = TokenCounter(use_tiktoken=False)
        text = "def hello_world():\n    print('Hello, World!')\n    return True"
        count = tc.count(text)
        assert count > 0


class TestBatchCounting:
    """批量计数测试 / Batch counting tests"""

    def test_batch_count_empty(self) -> None:
        """测试空列表批量计数 / Test empty list batch counting"""
        tc = TokenCounter(use_tiktoken=False)
        assert tc.count_batch([]) == []

    def test_batch_count_multiple(self) -> None:
        """测试多条文本批量计数 / Test multiple texts batch counting"""
        tc = TokenCounter(use_tiktoken=False)
        texts = ["Hello", "World", "Test"]
        counts = tc.count_batch(texts)
        assert len(counts) == 3
        assert all(c > 0 for c in counts)

    def test_batch_count_with_empty_string(self) -> None:
        """测试包含空字符串的批量计数 / Test batch counting with empty string"""
        tc = TokenCounter(use_tiktoken=False)
        texts = ["Hello", "", "World"]
        counts = tc.count_batch(texts)
        assert counts[0] > 0
        assert counts[1] == 0
        assert counts[2] > 0

    def test_batch_count_consistency(self) -> None:
        """测试批量计数与单独计数一致性 / Test batch count consistency with individual count"""
        tc = TokenCounter(use_tiktoken=False)
        texts = ["First text", "Second text", "Third text"]
        batch_counts = tc.count_batch(texts)
        individual_counts = [tc.count(t) for t in texts]
        assert batch_counts == individual_counts

    def test_batch_count_large_input(self) -> None:
        """测试大批量计数 / Test large batch counting"""
        tc = TokenCounter(use_tiktoken=False)
        texts = [f"Text number {i} for testing." for i in range(1000)]
        counts = tc.count_batch(texts)
        assert len(counts) == 1000
        assert all(c > 0 for c in counts)


class TestTokenStats:
    """Token统计测试 / Token statistics tests"""

    def test_stats_with_compression(self) -> None:
        """测试有压缩时的统计 / Test stats with compression"""
        tc = TokenCounter(use_tiktoken=False)
        original = "Basically, this is a test with some filler words."
        compressed = "This is a test with some filler words."
        stats = tc.get_stats(original, compressed)
        assert stats["original_tokens"] > 0
        assert stats["compressed_tokens"] > 0
        assert stats["tokens_saved"] >= 0

    def test_stats_no_compression(self) -> None:
        """测试无压缩时的统计 / Test stats without compression"""
        tc = TokenCounter(use_tiktoken=False)
        text = "Same text."
        stats = tc.get_stats(text, text)
        assert stats["token_reduction"] == 0.0
        assert stats["tokens_saved"] == 0

    def test_stats_empty_texts(self) -> None:
        """测试空文本统计 / Test empty text stats"""
        tc = TokenCounter(use_tiktoken=False)
        stats = tc.get_stats("", "")
        assert stats["original_tokens"] == 0
        assert stats["compressed_tokens"] == 0
        assert stats["token_reduction"] == 0.0

    def test_stats_keys(self) -> None:
        """测试统计信息键 / Test stats keys"""
        tc = TokenCounter(use_tiktoken=False)
        stats = tc.get_stats("hello", "hi")
        expected_keys = {
            "original_tokens", "compressed_tokens", "token_reduction",
            "original_chars", "compressed_chars", "char_reduction", "tokens_saved",
        }
        assert set(stats.keys()) == expected_keys

    def test_stats_char_reduction(self) -> None:
        """测试字符压缩率 / Test character reduction"""
        tc = TokenCounter(use_tiktoken=False)
        original = "Hello World, this is a longer text."
        compressed = "Hello World."
        stats = tc.get_stats(original, compressed)
        assert stats["char_reduction"] > 0
        assert stats["original_chars"] > stats["compressed_chars"]


class TestLanguageDetection:
    """语言检测测试 / Language detection tests"""

    def test_english_dominant(self) -> None:
        """测试英文为主文本 / Test English-dominant text"""
        tc = TokenCounter(use_tiktoken=False)
        text = "This is a purely English text with no Chinese characters."
        count = tc.count(text)
        # 应该使用英文系数 / Should use English ratio
        assert count > 0

    def test_chinese_dominant(self) -> None:
        """测试中文为主文本 / Test Chinese-dominant text"""
        tc = TokenCounter(use_tiktoken=False)
        text = "这是一段纯中文的测试文本，不包含任何英文字符。"
        count = tc.count(text)
        # 应该使用中文系数 / Should use Chinese ratio
        assert count > 0

    def test_special_characters_handling(self) -> None:
        """测试特殊字符处理 / Test special characters handling"""
        tc = TokenCounter(use_tiktoken=False)
        text = "!@#$%^&*()_+-=[]{}|;':\",./<>?"
        count = tc.count(text)
        assert count > 0

    def test_numbers_handling(self) -> None:
        """测试数字处理 / Test numbers handling"""
        tc = TokenCounter(use_tiktoken=False)
        text = "1234567890 42 3.14159"
        count = tc.count(text)
        assert count > 0

    def test_whitespace_handling(self) -> None:
        """测试空白字符处理 / Test whitespace handling"""
        tc = TokenCounter(use_tiktoken=False)
        text = "hello   \n\n\t  world"
        count = tc.count(text)
        # 空白应该减少token估算 / Whitespace should reduce token estimate
        assert count > 0
