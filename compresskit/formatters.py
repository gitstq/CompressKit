"""
多格式输入/输出处理模块 / Multi-format Input/Output Handler Module

支持纯文本、JSON、Markdown和日志文件的解析与输出。
Supports parsing and output for plain text, JSON, Markdown, and log files.
"""

from __future__ import annotations

import json
import re
from typing import Any, Optional


class Formatter:
    """多格式处理器 / Multi-format Handler

    自动检测输入格式并选择合适的处理策略。
    Automatically detects input format and selects appropriate processing strategy.
    """

    # 格式类型枚举 / Format type enum
    FORMAT_TEXT = "text"
    FORMAT_JSON = "json"
    FORMAT_MARKDOWN = "markdown"
    FORMAT_LOG = "log"
    FORMAT_AUTO = "auto"

    def __init__(self, fmt: str = "auto") -> None:
        """初始化格式处理器 / Initialize Formatter

        Args:
            fmt: 输入格式 / Input format (auto/text/json/markdown/log)
        """
        self.fmt = fmt.lower()

    def detect_format(self, text: str) -> str:
        """自动检测文本格式 / Auto-detect text format

        Args:
            text: 输入文本 / Input text

        Returns:
            检测到的格式类型 / Detected format type
        """
        text_stripped = text.strip()
        if not text_stripped:
            return self.FORMAT_TEXT

        # 检测JSON格式 / Detect JSON format
        if (text_stripped.startswith("{") and text_stripped.endswith("}")) or \
           (text_stripped.startswith("[") and text_stripped.endswith("]")):
            try:
                json.loads(text_stripped)
                return self.FORMAT_JSON
            except (json.JSONDecodeError, ValueError):
                pass

        # 检测Markdown格式 / Detect Markdown format
        md_indicators = [
            r"^#{1,6}\s+",           # 标题 / Headings
            r"^\*\s+",               # 无序列表（星号）/ Unordered list (asterisk)
            r"^-\s+",                # 无序列表（短横线）/ Unordered list (dash)
            r"^\d+\.\s+",            # 有序列表 / Ordered list
            r"```",                   # 代码块 / Code blocks
            r"\[.+\]\(.+\)",         # 链接 / Links
            r"^\|.+\|$",             # 表格 / Tables
            r"^---+$",               # 分隔线 / Horizontal rules
            r"^\*\*.*\*\*",          # 加粗 / Bold
            r"^> ",                   # 引用 / Blockquotes
        ]
        md_score = 0
        lines = text_stripped.split("\n")[:20]  # 检查前20行 / Check first 20 lines
        for line in lines:
            for pattern in md_indicators:
                if re.search(pattern, line, re.MULTILINE):
                    md_score += 1
                    break
        if md_score >= 2:
            return self.FORMAT_MARKDOWN

        # 检测日志格式 / Detect log format
        log_patterns = [
            r"\d{4}[-/]\d{2}[-/]\d{2}",  # 日期 / Date
            r"\d{2}:\d{2}:\d{2}",          # 时间 / Time
            r"\[(?:ERROR|WARN|INFO|DEBUG)\]",  # 日志级别 / Log level
            r"\[(?:ERROR|WARN|INFO|DEBUG)\]",
            r"Level:\s*(?:ERROR|WARN|INFO|DEBUG)",
            r"(?:ERROR|WARN|INFO|DEBUG)\s*[:=]",
        ]
        log_score = 0
        for line in lines[:10]:
            for pattern in log_patterns:
                if re.search(pattern, line):
                    log_score += 1
                    break
        if log_score >= 2:
            return self.FORMAT_LOG

        return self.FORMAT_TEXT

    def get_format(self, text: str) -> str:
        """获取实际使用的格式 / Get the actual format to use

        Args:
            text: 输入文本 / Input text

        Returns:
            格式类型字符串 / Format type string
        """
        if self.fmt == self.FORMAT_AUTO:
            return self.detect_format(text)
        return self.fmt

    def parse(self, text: str) -> Any:
        """解析输入文本 / Parse input text

        根据检测到的格式，将文本解析为合适的内部表示。
        Parses text into appropriate internal representation based on detected format.

        Args:
            text: 输入文本 / Input text

        Returns:
            解析后的内容 / Parsed content
        """
        fmt = self.get_format(text)

        if fmt == self.FORMAT_JSON:
            return self._parse_json(text)
        elif fmt == self.FORMAT_MARKDOWN:
            return self._parse_markdown(text)
        elif fmt == self.FORMAT_LOG:
            return self._parse_log(text)
        else:
            return text

    def _parse_json(self, text: str) -> Any:
        """解析JSON文本 / Parse JSON text

        Args:
            text: JSON文本 / JSON text

        Returns:
            解析后的Python对象 / Parsed Python object

        Raises:
            ValueError: JSON解析失败 / JSON parse error
        """
        try:
            return json.loads(text.strip())
        except json.JSONDecodeError as e:
            raise ValueError(f"JSON解析失败 / JSON parse error: {e}") from e

    def _parse_markdown(self, text: str) -> dict[str, Any]:
        """解析Markdown文本为结构化数据 / Parse Markdown text to structured data

        Args:
            text: Markdown文本 / Markdown text

        Returns:
            包含标题和段落的字典 / Dictionary with headings and paragraphs
        """
        lines = text.split("\n")
        sections: list[dict[str, Any]] = []
        current_section: Optional[dict[str, Any]] = None
        current_content: list[str] = []

        for line in lines:
            heading_match = re.match(r"^(#{1,6})\s+(.+)$", line)
            if heading_match:
                # 保存上一个section / Save previous section
                if current_section is not None:
                    current_section["content"] = "\n".join(current_content).strip()
                    sections.append(current_section)
                current_section = {
                    "level": len(heading_match.group(1)),
                    "heading": heading_match.group(2).strip(),
                    "content": "",
                }
                current_content = []
            else:
                current_content.append(line)

        # 保存最后一个section / Save last section
        if current_section is not None:
            current_section["content"] = "\n".join(current_content).strip()
            sections.append(current_section)

        return {"sections": sections, "raw": text}

    def _parse_log(self, text: str) -> dict[str, Any]:
        """解析日志文本 / Parse log text

        Args:
            text: 日志文本 / Log text

        Returns:
            包含日志条目的字典 / Dictionary with log entries
        """
        lines = text.strip().split("\n")
        entries: list[dict[str, str]] = []

        for line in lines:
            entry: dict[str, str] = {"raw": line}

            # 尝试提取日志级别 / Try to extract log level
            level_match = re.search(
                r"(?:\[|\b)(ERROR|WARN(?:ING)?|INFO|DEBUG|CRITICAL|FATAL)(?:\]|\b)",
                line,
                re.IGNORECASE,
            )
            if level_match:
                entry["level"] = level_match.group(1).upper()

            # 尝试提取时间戳 / Try to extract timestamp
            time_match = re.search(
                r"\d{4}[-/]\d{2}[-/]\d{2}[\sT]\d{2}:\d{2}:\d{2}(?:\.\d+)?",
                line,
            )
            if time_match:
                entry["timestamp"] = time_match.group(0)

            entries.append(entry)

        return {"entries": entries, "raw": text}

    def format_output(self, data: Any, fmt: Optional[str] = None) -> str:
        """格式化输出 / Format output

        Args:
            data: 要格式化的数据 / Data to format
            fmt: 输出格式 / Output format (None = auto)

        Returns:
            格式化后的文本 / Formatted text
        """
        if isinstance(data, str):
            return data

        if isinstance(data, dict):
            if "sections" in data:
                return self._format_markdown_output(data)
            if "entries" in data:
                return self._format_log_output(data)
            # 普通字典输出为JSON / Plain dict output as JSON
            return json.dumps(data, ensure_ascii=False, indent=2)

        if isinstance(data, list):
            return json.dumps(data, ensure_ascii=False, indent=2)

        return str(data)

    def _format_markdown_output(self, data: dict[str, Any]) -> str:
        """将结构化的Markdown数据格式化为文本 / Format structured Markdown data to text

        Args:
            data: Markdown结构数据 / Markdown structure data

        Returns:
            Markdown文本 / Markdown text
        """
        parts: list[str] = []
        for section in data.get("sections", []):
            level = section.get("level", 1)
            heading = section.get("heading", "")
            content = section.get("content", "")
            parts.append(f"{'#' * level} {heading}")
            if content:
                parts.append(content)
        return "\n\n".join(parts)

    def _format_log_output(self, data: dict[str, Any]) -> str:
        """将结构化的日志数据格式化为文本 / Format structured log data to text

        Args:
            data: 日志结构数据 / Log structure data

        Returns:
            日志文本 / Log text
        """
        parts: list[str] = []
        for entry in data.get("entries", []):
            parts.append(entry.get("raw", ""))
        return "\n".join(parts)

    def compress_json_values(
        self, obj: Any, compressor: Any = None
    ) -> Any:
        """递归压缩JSON对象中的字符串值 / Recursively compress string values in JSON

        Args:
            obj: JSON对象 / JSON object
            compressor: 压缩器实例（延迟导入避免循环引用）
                       Compressor instance (lazy import to avoid circular reference)

        Returns:
            压缩后的JSON对象 / Compressed JSON object
        """
        if isinstance(obj, str):
            if compressor is not None:
                return compressor.compress_text(obj)
            return obj
        elif isinstance(obj, dict):
            return {
                key: self.compress_json_values(value, compressor)
                for key, value in obj.items()
            }
        elif isinstance(obj, list):
            return [
                self.compress_json_values(item, compressor)
                for item in obj
            ]
        return obj
