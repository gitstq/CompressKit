"""
多格式处理器测试 / Multi-format Handler Tests

测试Formatter类的格式检测、解析和输出功能。
Tests Formatter class format detection, parsing, and output functionality.
"""

import json
import pytest

from compresskit.formatters import Formatter


class TestFormatDetection:
    """格式检测测试 / Format detection tests"""

    def test_detect_json_object(self) -> None:
        """测试检测JSON对象 / Test detecting JSON object"""
        f = Formatter(fmt="auto")
        text = '{"key": "value"}'
        assert f.detect_format(text) == Formatter.FORMAT_JSON

    def test_detect_json_array(self) -> None:
        """测试检测JSON数组 / Test detecting JSON array"""
        f = Formatter(fmt="auto")
        text = '[1, 2, 3]'
        assert f.detect_format(text) == Formatter.FORMAT_JSON

    def test_detect_markdown_headings(self) -> None:
        """测试检测Markdown标题 / Test detecting Markdown headings"""
        f = Formatter(fmt="auto")
        text = "# Title\n\n## Subtitle\n\nContent here."
        assert f.detect_format(text) == Formatter.FORMAT_MARKDOWN

    def test_detect_markdown_code_block(self) -> None:
        """测试检测Markdown代码块 / Test detecting Markdown code block"""
        f = Formatter(fmt="auto")
        text = "```python\nprint('hello')\n```\n\nSome text."
        assert f.detect_format(text) == Formatter.FORMAT_MARKDOWN

    def test_detect_markdown_list(self) -> None:
        """测试检测Markdown列表 / Test detecting Markdown list"""
        f = Formatter(fmt="auto")
        text = "# Title\n\n- Item 1\n- Item 2\n- Item 3"
        assert f.detect_format(text) == Formatter.FORMAT_MARKDOWN

    def test_detect_log_format(self) -> None:
        """测试检测日志格式 / Test detecting log format"""
        f = Formatter(fmt="auto")
        text = "2024-01-01 12:00:00 [INFO] System started.\n2024-01-01 12:01:00 [ERROR] Failed."
        assert f.detect_format(text) == Formatter.FORMAT_LOG

    def test_detect_plain_text(self) -> None:
        """测试检测纯文本 / Test detecting plain text"""
        f = Formatter(fmt="auto")
        text = "This is just plain text without any special formatting."
        assert f.detect_format(text) == Formatter.FORMAT_TEXT

    def test_detect_empty_text(self) -> None:
        """测试检测空文本 / Test detecting empty text"""
        f = Formatter(fmt="auto")
        assert f.detect_format("") == Formatter.FORMAT_TEXT

    def test_invalid_json_detected_as_text(self) -> None:
        """测试无效JSON被检测为文本 / Test invalid JSON detected as text"""
        f = Formatter(fmt="auto")
        text = "{not valid json"
        assert f.detect_format(text) == Formatter.FORMAT_TEXT

    def test_explicit_format_override(self) -> None:
        """测试显式格式覆盖 / Test explicit format override"""
        f = Formatter(fmt="json")
        text = "plain text"
        assert f.get_format(text) == "json"


class TestJSONParsing:
    """JSON解析测试 / JSON parsing tests"""

    def test_parse_json_object(self) -> None:
        """测试解析JSON对象 / Test parsing JSON object"""
        f = Formatter(fmt="json")
        text = '{"name": "test", "value": 42}'
        result = f.parse(text)
        assert result["name"] == "test"
        assert result["value"] == 42

    def test_parse_json_array(self) -> None:
        """测试解析JSON数组 / Test parsing JSON array"""
        f = Formatter(fmt="json")
        text = '[1, 2, 3, 4, 5]'
        result = f.parse(text)
        assert result == [1, 2, 3, 4, 5]

    def test_parse_nested_json(self) -> None:
        """测试解析嵌套JSON / Test parsing nested JSON"""
        f = Formatter(fmt="json")
        text = '{"outer": {"inner": "value"}}'
        result = f.parse(text)
        assert result["outer"]["inner"] == "value"

    def test_parse_invalid_json_raises_error(self) -> None:
        """测试解析无效JSON抛出错误 / Test parsing invalid JSON raises error"""
        f = Formatter(fmt="json")
        with pytest.raises(ValueError, match="JSON"):
            f.parse("not json")

    def test_parse_json_with_whitespace(self) -> None:
        """测试解析带空白的JSON / Test parsing JSON with whitespace"""
        f = Formatter(fmt="json")
        text = '  {"key": "value"}  '
        result = f.parse(text)
        assert result["key"] == "value"


class TestMarkdownParsing:
    """Markdown解析测试 / Markdown parsing tests"""

    def test_parse_markdown_sections(self) -> None:
        """测试解析Markdown章节 / Test parsing Markdown sections"""
        f = Formatter(fmt="markdown")
        text = "# Title\n\nContent here.\n\n## Subtitle\n\nMore content."
        result = f.parse(text)
        assert "sections" in result
        assert len(result["sections"]) == 2
        assert result["sections"][0]["heading"] == "Title"
        assert result["sections"][1]["heading"] == "Subtitle"

    def test_parse_markdown_heading_levels(self) -> None:
        """测试解析Markdown标题级别 / Test parsing Markdown heading levels"""
        f = Formatter(fmt="markdown")
        text = "# H1\n\n## H2\n\n### H3"
        result = f.parse(text)
        assert result["sections"][0]["level"] == 1
        assert result["sections"][1]["level"] == 2
        assert result["sections"][2]["level"] == 3

    def test_parse_markdown_content(self) -> None:
        """测试解析Markdown内容 / Test parsing Markdown content"""
        f = Formatter(fmt="markdown")
        text = "# Title\n\nThis is paragraph content."
        result = f.parse(text)
        assert result["sections"][0]["content"] == "This is paragraph content."

    def test_parse_markdown_preserves_raw(self) -> None:
        """测试解析Markdown保留原始文本 / Test parsing Markdown preserves raw text"""
        f = Formatter(fmt="markdown")
        text = "# Title\n\nContent."
        result = f.parse(text)
        assert result["raw"] == text

    def test_parse_empty_markdown(self) -> None:
        """测试解析空Markdown / Test parsing empty Markdown"""
        f = Formatter(fmt="markdown")
        result = f.parse("")
        assert result["sections"] == []
        assert result["raw"] == ""


class TestLogParsing:
    """日志解析测试 / Log parsing tests"""

    def test_parse_log_entries(self) -> None:
        """测试解析日志条目 / Test parsing log entries"""
        f = Formatter(fmt="log")
        text = "2024-01-01 12:00:00 [INFO] Started."
        result = f.parse(text)
        assert "entries" in result
        assert len(result["entries"]) == 1

    def test_parse_log_levels(self) -> None:
        """测试解析日志级别 / Test parsing log levels"""
        f = Formatter(fmt="log")
        text = "2024-01-01 12:00:00 [ERROR] Failed."
        result = f.parse(text)
        assert result["entries"][0]["level"] == "ERROR"

    def test_parse_log_timestamps(self) -> None:
        """测试解析日志时间戳 / Test parsing log timestamps"""
        f = Formatter(fmt="log")
        text = "2024-01-01 12:00:00 [INFO] Message."
        result = f.parse(text)
        assert "2024-01-01" in result["entries"][0]["timestamp"]

    def test_parse_multiple_log_entries(self) -> None:
        """测试解析多条日志 / Test parsing multiple log entries"""
        f = Formatter(fmt="log")
        text = "2024-01-01 12:00:00 [INFO] First.\n2024-01-01 12:01:00 [WARN] Second."
        result = f.parse(text)
        assert len(result["entries"]) == 2

    def test_parse_log_preserves_raw(self) -> None:
        """测试解析日志保留原始文本 / Test parsing log preserves raw text"""
        f = Formatter(fmt="log")
        text = "2024-01-01 12:00:00 [INFO] Test."
        result = f.parse(text)
        assert result["raw"] == text


class TestFormatOutput:
    """格式输出测试 / Format output tests"""

    def test_format_string_output(self) -> None:
        """测试字符串格式输出 / Test string format output"""
        f = Formatter()
        assert f.format_output("hello") == "hello"

    def test_format_dict_output(self) -> None:
        """测试字典格式输出 / Test dict format output"""
        f = Formatter()
        data = {"key": "value"}
        result = f.format_output(data)
        parsed = json.loads(result)
        assert parsed["key"] == "value"

    def test_format_list_output(self) -> None:
        """测试列表格式输出 / Test list format output"""
        f = Formatter()
        data = [1, 2, 3]
        result = f.format_output(data)
        assert json.loads(result) == [1, 2, 3]

    def test_format_number_output(self) -> None:
        """测试数字格式输出 / Test number format output"""
        f = Formatter()
        assert f.format_output(42) == "42"

    def test_format_markdown_output(self) -> None:
        """测试Markdown格式输出 / Test Markdown format output"""
        f = Formatter()
        data = {
            "sections": [
                {"level": 1, "heading": "Title", "content": "Content"},
            ]
        }
        result = f.format_output(data)
        assert "# Title" in result
        assert "Content" in result


class TestJSONCompression:
    """JSON值压缩测试 / JSON value compression tests"""

    def test_compress_json_string(self) -> None:
        """测试压缩JSON字符串值 / Test compressing JSON string value"""
        f = Formatter()
        # 使用None作为compressor参数，字符串应保持不变
        # Using None as compressor, string should remain unchanged
        result = f.compress_json_values("hello")
        assert result == "hello"

    def test_compress_json_dict(self) -> None:
        """测试压缩JSON字典 / Test compressing JSON dict"""
        f = Formatter()
        data = {"key": "value"}
        result = f.compress_json_values(data)
        assert result == {"key": "value"}

    def test_compress_json_nested(self) -> None:
        """测试压缩嵌套JSON / Test compressing nested JSON"""
        f = Formatter()
        data = {"outer": {"inner": "value"}}
        result = f.compress_json_values(data)
        assert result["outer"]["inner"] == "value"

    def test_compress_json_list(self) -> None:
        """测试压缩JSON列表 / Test compressing JSON list"""
        f = Formatter()
        data = ["a", "b", "c"]
        result = f.compress_json_values(data)
        assert result == ["a", "b", "c"]

    def test_compress_json_preserves_non_string(self) -> None:
        """测试压缩JSON保留非字符串值 / Test compressing JSON preserves non-string values"""
        f = Formatter()
        data = {"number": 42, "bool": True, "null": None}
        result = f.compress_json_values(data)
        assert result["number"] == 42
        assert result["bool"] is True
        assert result["null"] is None
