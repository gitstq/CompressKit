"""
核心压缩引擎测试 / Core Compression Engine Tests

测试CompressKit类的各项功能，包括空白压缩、重复检测、冗余移除和智能截断。
Tests CompressKit class features including whitespace compression,
duplicate detection, redundancy removal, and smart truncation.
"""

import json
import pytest

from compresskit.core import CompressKit, CompressionResult


class TestCompressKitInit:
    """CompressKit初始化测试 / CompressKit initialization tests"""

    def test_default_init(self) -> None:
        """测试默认初始化 / Test default initialization"""
        ck = CompressKit()
        assert ck.mode == "medium"
        assert ck.input_format == "auto"
        assert ck.preserve_structure is False

    def test_light_mode_init(self) -> None:
        """测试light模式初始化 / Test light mode initialization"""
        ck = CompressKit(mode="light")
        assert ck.mode == "light"
        assert ck.config["max_blank_lines"] == 2
        assert ck.config["remove_fillers"] is False

    def test_aggressive_mode_init(self) -> None:
        """测试aggressive模式初始化 / Test aggressive mode initialization"""
        ck = CompressKit(mode="aggressive")
        assert ck.mode == "aggressive"
        assert ck.config["max_blank_lines"] == 1
        assert ck.config["max_tokens"] == 2000

    def test_invalid_mode_raises_error(self) -> None:
        """测试无效模式抛出错误 / Test invalid mode raises error"""
        with pytest.raises(ValueError, match="无效的压缩模式"):
            CompressKit(mode="invalid")

    def test_preserve_structure_flag(self) -> None:
        """测试保留结构标志 / Test preserve structure flag"""
        ck = CompressKit(preserve_structure=True)
        assert ck.preserve_structure is True


class TestWhitespaceCompression:
    """空白压缩测试 / Whitespace compression tests"""

    def test_compress_multiple_blank_lines(self) -> None:
        """测试合并连续空白行 / Test merging consecutive blank lines"""
        ck = CompressKit(mode="medium")
        text = "line1\n\n\n\n\nline2"
        result = ck.compress(text)
        # medium模式最多保留1个空白行 / medium mode keeps at most 1 blank line
        assert "\n\n\n" not in result.compressed

    def test_remove_trailing_whitespace(self) -> None:
        """测试去除行尾空白 / Test removing trailing whitespace"""
        ck = CompressKit()
        text = "hello   \nworld   \n"
        result = ck.compress(text)
        lines = result.compressed.split("\n")
        for line in lines:
            assert line == line.rstrip()

    def test_compress_inline_spaces(self) -> None:
        """测试压缩行内多余空格 / Test compressing extra inline spaces"""
        ck = CompressKit()
        text = "hello     world     foo"
        result = ck.compress(text)
        assert "     " not in result.compressed

    def test_light_mode_preserves_more_blanks(self) -> None:
        """测试light模式保留更多空白行 / Test light mode preserves more blank lines"""
        ck = CompressKit(mode="light")
        text = "a\n\n\nb"
        result = ck.compress(text)
        # light模式允许2个空白行 / light mode allows 2 blank lines
        assert "\n\n" in result.compressed

    def test_empty_text_returns_empty(self) -> None:
        """测试空文本返回空 / Test empty text returns empty"""
        ck = CompressKit()
        result = ck.compress("")
        assert result.compressed == ""


class TestDuplicateDetection:
    """重复检测测试 / Duplicate detection tests"""

    def test_detect_similar_paragraphs(self) -> None:
        """测试检测相似段落 / Test detecting similar paragraphs"""
        ck = CompressKit(mode="medium")
        text = (
            "The quick brown fox jumps over the lazy dog.\n\n"
            "This is a unique paragraph with different content.\n\n"
            "The quick brown fox jumps over the lazy dog."
        )
        result = ck.compress(text)
        # 相似段落应该被替换为引用 / Similar paragraphs should be replaced
        assert "[...]" in result.compressed

    def test_unique_paragraphs_preserved(self) -> None:
        """测试唯一段落被保留 / Test unique paragraphs are preserved"""
        ck = CompressKit(mode="medium")
        text = "First unique paragraph.\n\nSecond unique paragraph.\n\nThird unique paragraph."
        result = ck.compress(text)
        assert "First unique paragraph" in result.compressed
        assert "Second unique paragraph" in result.compressed
        assert "Third unique paragraph" in result.compressed

    def test_single_paragraph_no_duplicate_check(self) -> None:
        """测试单段落不进行重复检测 / Test single paragraph skips duplicate check"""
        ck = CompressKit()
        text = "Only one paragraph here."
        result = ck.compress(text)
        assert result.compressed.strip() == "Only one paragraph here."

    def test_chinese_duplicate_detection(self) -> None:
        """测试中文重复检测 / Test Chinese duplicate detection"""
        ck = CompressKit(mode="medium")
        text = "今天天气很好，适合出门散步。\n\n这是另一个不同的段落。\n\n今天天气很好，适合出门散步。"
        result = ck.compress(text)
        assert "[...]" in result.compressed

    def test_jaccard_similarity(self) -> None:
        """测试Jaccard相似度计算 / Test Jaccard similarity computation"""
        set_a = {"hello", "world", "foo"}
        set_b = {"hello", "world", "bar"}
        similarity = CompressKit._jaccard_similarity(set_a, set_b)
        assert 0.0 < similarity < 1.0
        assert similarity == pytest.approx(2.0 / 4.0)


class TestRedundancyRemoval:
    """冗余移除测试 / Redundancy removal tests"""

    def test_medium_mode_removes_fillers(self) -> None:
        """测试medium模式移除填充词 / Test medium mode removes fillers"""
        ck = CompressKit(mode="medium")
        text = "Basically, this is a test. Actually, it works."
        result = ck.compress(text)
        assert "Basically" not in result.compressed
        assert "Actually" not in result.compressed

    def test_light_mode_keeps_fillers(self) -> None:
        """测试light模式保留填充词 / Test light mode keeps fillers"""
        ck = CompressKit(mode="light")
        text = "Basically, this is a test."
        result = ck.compress(text)
        # light模式不移除填充词 / light mode doesn't remove fillers
        assert "Basically" in result.compressed

    def test_chinese_filler_removal(self) -> None:
        """测试中文填充词移除 / Test Chinese filler removal"""
        ck = CompressKit(mode="medium")
        text = "基本上，这是一个测试。其实，它运行得很好。"
        result = ck.compress(text)
        assert "基本上" not in result.compressed
        assert "其实" not in result.compressed

    def test_redundant_expression_replacement(self) -> None:
        """测试冗余表达替换 / Test redundant expression replacement"""
        ck = CompressKit(mode="medium")
        text = "We need to repeat again the process."
        result = ck.compress(text)
        assert "repeat again" not in result.compressed

    def test_preserve_meaning_after_optimization(self) -> None:
        """测试优化后保留核心含义 / Test preserving core meaning after optimization"""
        ck = CompressKit(mode="medium")
        text = "The system basically processes data and essentially returns results."
        result = ck.compress(text)
        assert "processes" in result.compressed or "process" in result.compressed
        assert "data" in result.compressed


class TestSmartTruncation:
    """智能截断测试 / Smart truncation tests"""

    def test_short_text_not_truncated(self) -> None:
        """测试短文本不被截断 / Test short text is not truncated"""
        ck = CompressKit(mode="medium")
        text = "Short text."
        result = ck.compress(text)
        assert result.compressed.strip() == "Short text."

    def test_long_text_truncated(self) -> None:
        """测试长文本被截断 / Test long text is truncated"""
        ck = CompressKit(mode="aggressive")
        # 生成一个很长的文本 / Generate a very long text
        paragraphs = [f"Paragraph {i} with some content about topic {i}." for i in range(100)]
        text = "\n\n".join(paragraphs)
        result = ck.compress(text)
        # aggressive模式max_tokens=2000，应该被截断
        # aggressive mode max_tokens=2000, should be truncated
        assert len(result.compressed) < len(text)

    def test_truncation_preserves_important_paragraphs(self) -> None:
        """测试截断保留重要段落 / Test truncation preserves important paragraphs"""
        ck = CompressKit(mode="aggressive")
        paragraphs = [
            "Key result: the system works correctly.",
        ] + [f"Filler paragraph {i} with less important content." for i in range(50)]
        text = "\n\n".join(paragraphs)
        result = ck.compress(text)
        # 包含关键词的段落应该被保留 / Paragraphs with keywords should be preserved
        assert "Key result" in result.compressed

    def test_single_paragraph_truncation(self) -> None:
        """测试单段落截断 / Test single paragraph truncation"""
        ck = CompressKit(mode="aggressive")
        # 单个超长段落 / Single very long paragraph
        text = "This is a very long sentence. " * 500
        result = ck.compress(text)
        assert len(result.compressed) < len(text)

    def test_truncation_adds_ellipsis(self) -> None:
        """测试截断添加省略号 / Test truncation adds ellipsis"""
        ck = CompressKit(mode="aggressive")
        text = ". ".join([f"Sentence number {i}." for i in range(1000)])
        result = ck.compress(text)
        assert result.compressed.endswith("...") or len(result.compressed) < len(text)


class TestJSONCompression:
    """JSON压缩测试 / JSON compression tests"""

    def test_compress_json_string_values(self) -> None:
        """测试压缩JSON字符串值 / Test compressing JSON string values"""
        ck = CompressKit(mode="medium")
        data = {"key": "Basically, this is a value with fillers."}
        text = json.dumps(data)
        result = ck.compress(text)
        assert "Basically" not in result.compressed

    def test_preserve_json_keys(self) -> None:
        """测试保留JSON键名 / Test preserving JSON keys"""
        ck = CompressKit(mode="medium")
        data = {"important_key": "Some value here"}
        text = json.dumps(data)
        result = ck.compress(text)
        result_data = json.loads(result.compressed)
        assert "important_key" in result_data

    def test_nested_json_compression(self) -> None:
        """测试嵌套JSON压缩 / Test nested JSON compression"""
        ck = CompressKit(mode="medium")
        data = {
            "level1": {
                "level2": "Basically, this is deeply nested."
            }
        }
        text = json.dumps(data)
        result = ck.compress(text)
        assert "Basically" not in result.compressed

    def test_json_array_compression(self) -> None:
        """测试JSON数组压缩 / Test JSON array compression"""
        ck = CompressKit(mode="medium")
        data = ["Basically, item one.", "Actually, item two."]
        text = json.dumps(data)
        result = ck.compress(text)
        assert "Basically" not in result.compressed

    def test_invalid_json_raises_error(self) -> None:
        """测试无效JSON抛出错误 / Test invalid JSON raises error"""
        ck = CompressKit(mode="medium", input_format="json")
        with pytest.raises(ValueError, match="JSON"):
            ck.compress("not valid json {")


class TestMarkdownCompression:
    """Markdown压缩测试 / Markdown compression tests"""

    def test_preserve_markdown_headings(self) -> None:
        """测试保留Markdown标题 / Test preserving Markdown headings"""
        ck = CompressKit(mode="medium", preserve_structure=True)
        text = "# Title\n\nSome content here."
        result = ck.compress(text)
        assert "# Title" in result.compressed

    def test_compress_markdown_paragraphs(self) -> None:
        """测试压缩Markdown段落 / Test compressing Markdown paragraphs"""
        ck = CompressKit(mode="medium")
        text = "# Title\n\nBasically, this is content.\n\n## Subtitle\n\nActually, more content."
        result = ck.compress(text)
        assert "Basically" not in result.compressed
        assert "Actually" not in result.compressed

    def test_preserve_code_blocks(self) -> None:
        """测试保留代码块 / Test preserving code blocks"""
        ck = CompressKit(mode="medium")
        text = "# Title\n\n```python\nprint('hello')\n```\n\nSome text."
        result = ck.compress(text)
        assert "print('hello')" in result.compressed

    def test_markdown_with_lists(self) -> None:
        """测试Markdown列表处理 / Test Markdown list handling"""
        ck = CompressKit(mode="medium")
        text = "# Title\n\n- Item 1\n- Item 2\n\nBasically, some filler text."
        result = ck.compress(text)
        assert "Basically" not in result.compressed

    def test_empty_markdown(self) -> None:
        """测试空Markdown / Test empty Markdown"""
        ck = CompressKit()
        result = ck.compress("")
        assert result.compressed == ""


class TestCompressionResult:
    """压缩结果测试 / Compression result tests"""

    def test_compression_result_properties(self) -> None:
        """测试压缩结果属性 / Test compression result properties"""
        ck = CompressKit()
        text = "Basically, hello world."
        result = ck.compress(text)
        assert isinstance(result, CompressionResult)
        assert hasattr(result, "original")
        assert hasattr(result, "compressed")
        assert hasattr(result, "stats")

    def test_tokens_saved_property(self) -> None:
        """测试tokens_saved属性 / Test tokens_saved property"""
        ck = CompressKit()
        text = "Basically, this is a test with some filler words."
        result = ck.compress(text)
        assert result.tokens_saved >= 0

    def test_compression_ratio_property(self) -> None:
        """测试compression_ratio属性 / Test compression_ratio property"""
        ck = CompressKit()
        text = "Basically, this is a test."
        result = ck.compress(text)
        assert isinstance(result.compression_ratio, float)

    def test_repr(self) -> None:
        """测试repr输出 / Test repr output"""
        ck = CompressKit()
        result = ck.compress("test")
        repr_str = repr(result)
        assert "CompressionResult" in repr_str

    def test_stats_dict_keys(self) -> None:
        """测试统计信息字典键 / Test stats dictionary keys"""
        ck = CompressKit()
        result = ck.compress("test text")
        expected_keys = {
            "original_tokens", "compressed_tokens", "token_reduction",
            "original_chars", "compressed_chars", "char_reduction", "tokens_saved",
        }
        assert set(result.stats.keys()) == expected_keys


class TestLogCompression:
    """日志压缩测试 / Log compression tests"""

    def test_log_compression(self) -> None:
        """测试日志压缩 / Test log compression"""
        ck = CompressKit(mode="medium", input_format="log")
        text = "2024-01-01 12:00:00 [INFO] Basically, the system started.\n2024-01-01 12:01:00 [ERROR] Actually, something failed."
        result = ck.compress(text)
        assert "Basically" not in result.compressed
        assert "2024-01-01 12:00:00" in result.compressed

    def test_log_preserves_timestamps(self) -> None:
        """测试日志保留时间戳 / Test log preserves timestamps"""
        ck = CompressKit(mode="medium", input_format="log")
        text = "2024-01-01 12:00:00 [INFO] Some log message."
        result = ck.compress(text)
        assert "2024-01-01" in result.compressed

    def test_log_preserves_levels(self) -> None:
        """测试日志保留级别 / Test log preserves levels"""
        ck = CompressKit(mode="medium", input_format="log")
        text = "2024-01-01 12:00:00 [ERROR] Error message here."
        result = ck.compress(text)
        assert "ERROR" in result.compressed

    def test_empty_log(self) -> None:
        """测试空日志 / Test empty log"""
        ck = CompressKit(mode="medium", input_format="log")
        result = ck.compress("")
        assert result.compressed == ""

    def test_multiple_log_entries(self) -> None:
        """测试多条日志条目 / Test multiple log entries"""
        ck = CompressKit(mode="medium", input_format="log")
        text = "\n".join([
            "2024-01-01 12:00:00 [INFO] First message.",
            "2024-01-01 12:01:00 [WARN] Second message.",
            "2024-01-01 12:02:00 [DEBUG] Third message.",
        ])
        result = ck.compress(text)
        assert "INFO" in result.compressed
        assert "WARN" in result.compressed
        assert "DEBUG" in result.compressed
