"""
核心压缩引擎模块 / Core Compression Engine Module

实现文本压缩的核心算法，包括空白压缩、重复检测、冗余移除和智能截断。
Implements core text compression algorithms including whitespace compression,
duplicate detection, redundancy removal, and smart truncation.
"""

from __future__ import annotations

import json
import math
import re
from typing import Any, Optional

from compresskit.token_counter import TokenCounter
from compresskit.optimizer import SemanticOptimizer
from compresskit.formatters import Formatter


class CompressKit:
    """核心压缩引擎 / Core Compression Engine

    提供文本压缩的完整功能，支持多种压缩模式和格式。
    Provides complete text compression functionality with multiple modes and formats.

    使用示例 / Usage example:
        >>> ck = CompressKit(mode="medium")
        >>> result = ck.compress("your text here")
        >>> print(result.compressed)
    """

    # 压缩模式配置 / Compression mode configurations
    MODE_CONFIGS: dict[str, dict[str, Any]] = {
        "light": {
            "max_blank_lines": 2,
            "similarity_threshold": 0.85,
            "max_tokens": 8000,
            "remove_fillers": False,
            "smart_truncate": False,
        },
        "medium": {
            "max_blank_lines": 1,
            "similarity_threshold": 0.7,
            "max_tokens": 4000,
            "remove_fillers": True,
            "smart_truncate": True,
        },
        "aggressive": {
            "max_blank_lines": 1,
            "similarity_threshold": 0.5,
            "max_tokens": 2000,
            "remove_fillers": True,
            "smart_truncate": True,
        },
    }

    def __init__(
        self,
        mode: str = "medium",
        input_format: str = "auto",
        preserve_structure: bool = False,
    ) -> None:
        """初始化压缩引擎 / Initialize Compression Engine

        Args:
            mode: 压缩模式 (light/medium/aggressive) / Compression mode
            input_format: 输入格式 (auto/text/json/markdown/log) / Input format
            preserve_structure: 是否保留文档结构 / Whether to preserve document structure
        """
        if mode not in self.MODE_CONFIGS:
            raise ValueError(
                f"无效的压缩模式: {mode}。可选值: {list(self.MODE_CONFIGS.keys())}\n"
                f"Invalid compression mode: {mode}. Available: {list(self.MODE_CONFIGS.keys())}"
            )

        self.mode = mode
        self.config = self.MODE_CONFIGS[mode]
        self.preserve_structure = preserve_structure
        self.input_format = input_format

        # 初始化子模块 / Initialize sub-modules
        self.token_counter = TokenCounter()
        self.optimizer = SemanticOptimizer(mode=mode)
        self.formatter = Formatter(fmt=input_format)

    def compress(self, text: str) -> CompressionResult:
        """压缩文本（主入口） / Compress text (main entry point)

        Args:
            text: 输入文本 / Input text

        Returns:
            压缩结果对象 / Compression result object
        """
        if not text or not text.strip():
            return CompressionResult(
                original=text,
                compressed=text,
                stats={"original_tokens": 0, "compressed_tokens": 0,
                       "token_reduction": 0.0, "original_chars": 0,
                       "compressed_chars": 0, "char_reduction": 0.0,
                       "tokens_saved": 0},
            )

        # 检测格式 / Detect format
        detected_format = self.formatter.get_format(text)

        # 根据格式选择压缩策略 / Select compression strategy based on format
        if detected_format == Formatter.FORMAT_JSON:
            compressed = self._compress_json(text)
        elif detected_format == Formatter.FORMAT_MARKDOWN:
            compressed = self._compress_markdown(text)
        elif detected_format == Formatter.FORMAT_LOG:
            compressed = self._compress_log(text)
        else:
            compressed = self.compress_text(text)

        # 获取统计信息 / Get statistics
        stats = self.token_counter.get_stats(text, compressed)

        return CompressionResult(original=text, compressed=compressed, stats=stats)

    def compress_text(self, text: str) -> str:
        """压缩纯文本 / Compress plain text

        执行完整的压缩管线：
        Executes the full compression pipeline:
        1. 空白压缩 / Whitespace compression
        2. 语义优化（填充词移除）/ Semantic optimization (filler removal)
        3. 重复检测 / Duplicate detection
        4. 智能截断 / Smart truncation

        Args:
            text: 输入文本 / Input text

        Returns:
            压缩后的文本 / Compressed text
        """
        if not text:
            return text

        result = text

        # 步骤1：空白压缩 / Step 1: Whitespace compression
        result = self._compress_whitespace(result)

        # 步骤2：语义优化 / Step 2: Semantic optimization
        if self.config["remove_fillers"]:
            result = self.optimizer.optimize(result)

        # 步骤3：重复检测 / Step 3: Duplicate detection
        result = self._detect_and_remove_duplicates(result)

        # 步骤4：智能截断 / Step 4: Smart truncation
        if self.config["smart_truncate"]:
            result = self._smart_truncate(result)

        return result.strip()

    def _compress_whitespace(self, text: str) -> str:
        """压缩空白字符 / Compress whitespace characters

        - 合并连续空白行（超过max_blank_lines的行→max_blank_lines行）
          Merge consecutive blank lines (>max_blank_lines → max_blank_lines)
        - 去除行尾空白 / Remove trailing whitespace
        - 压缩行内多余空格 / Compress extra spaces within lines

        Args:
            text: 输入文本 / Input text

        Returns:
            压缩后的文本 / Compressed text
        """
        max_blank = self.config["max_blank_lines"]
        lines = text.split("\n")
        result_lines: list[str] = []
        blank_count = 0

        for line in lines:
            stripped = line.rstrip()  # 去除行尾空白 / Remove trailing whitespace

            if not stripped:
                blank_count += 1
                if blank_count <= max_blank:
                    result_lines.append("")
            else:
                blank_count = 0
                # 压缩行内多余空格 / Compress extra spaces within lines
                stripped = re.sub(r" {2,}", " ", stripped)
                result_lines.append(stripped)

        return "\n".join(result_lines)

    def _detect_and_remove_duplicates(self, text: str) -> str:
        """检测并移除重复段落 / Detect and remove duplicate paragraphs

        使用Jaccard相似度检测相似段落，保留首次出现的完整版本，
        后续用简短引用替代。

        Uses Jaccard similarity to detect similar paragraphs, keeps the first
        occurrence complete, replaces subsequent ones with brief references.

        Args:
            text: 输入文本 / Input text

        Returns:
            去重后的文本 / Deduplicated text
        """
        threshold = self.config["similarity_threshold"]
        paragraphs = re.split(r"\n\s*\n", text)
        if len(paragraphs) <= 1:
            return text

        seen_signatures: list[set[str]] = []
        result_paragraphs: list[str] = []

        for para in paragraphs:
            para_stripped = para.strip()
            if not para_stripped:
                result_paragraphs.append(para)
                continue

            # 计算当前段落的词集合 / Compute word set for current paragraph
            current_words = self._tokenize_for_similarity(para_stripped)

            # 检查是否与已见段落相似 / Check similarity with seen paragraphs
            is_duplicate = False
            for seen_words in seen_signatures:
                similarity = self._jaccard_similarity(current_words, seen_words)
                if similarity > threshold:
                    is_duplicate = True
                    break

            if is_duplicate:
                # 用简短引用替代 / Replace with brief reference
                result_paragraphs.append("[...]")
            else:
                seen_signatures.append(current_words)
                result_paragraphs.append(para_stripped)

        return "\n\n".join(result_paragraphs)

    def _tokenize_for_similarity(self, text: str) -> set[str]:
        """为相似度计算进行分词 / Tokenize for similarity computation

        将文本分解为小写词集合，用于Jaccard相似度计算。
        Splits text into lowercase word set for Jaccard similarity computation.

        Args:
            text: 输入文本 / Input text

        Returns:
            词集合 / Word set
        """
        # 移除标点，转小写 / Remove punctuation, lowercase
        cleaned = re.sub(r"[^\w\s\u4e00-\u9fff]", " ", text.lower())
        # 对中文按字符分词，对英文按空格分词 / Split Chinese by char, English by space
        tokens: list[str] = []
        for word in cleaned.split():
            if re.match(r"^[\u4e00-\u9fff]+$", word):
                # 中文：每个字作为一个token / Chinese: each char as a token
                tokens.extend(list(word))
            else:
                # 英文/其他：整个词作为一个token / English/other: whole word as token
                if word.strip():
                    tokens.append(word)
        return set(tokens)

    @staticmethod
    def _jaccard_similarity(set_a: set[str], set_b: set[str]) -> float:
        """计算Jaccard相似度 / Compute Jaccard similarity

        Jaccard(A, B) = |A ∩ B| / |A ∪ B|

        Args:
            set_a: 词集合A / Word set A
            set_b: 词集合B / Word set B

        Returns:
            相似度值 (0.0 ~ 1.0) / Similarity value (0.0 ~ 1.0)
        """
        if not set_a or not set_b:
            return 0.0
        intersection = len(set_a & set_b)
        union = len(set_a | set_b)
        if union == 0:
            return 0.0
        return intersection / union

    def _smart_truncate(self, text: str) -> str:
        """智能截断超长文本 / Smart truncate overly long text

        当文本超过max_tokens时，按段落重要性评分进行截断，
        保留最重要的段落。

        When text exceeds max_tokens, truncates by paragraph importance score,
        keeping the most important paragraphs.

        Args:
            text: 输入文本 / Input text

        Returns:
            截断后的文本 / Truncated text
        """
        max_tokens = self.config["max_tokens"]
        current_tokens = self.token_counter.count(text)

        if current_tokens <= max_tokens:
            return text

        paragraphs = re.split(r"\n\s*\n", text)
        if len(paragraphs) <= 1:
            # 单段落：直接截断 / Single paragraph: truncate directly
            return self._truncate_single_paragraph(text, max_tokens)

        # 为每个段落评分 / Score each paragraph
        scored_paragraphs = []
        for i, para in enumerate(paragraphs):
            score = self._score_paragraph(para, i, len(paragraphs))
            tokens = self.token_counter.count(para)
            scored_paragraphs.append((para, score, tokens, i))

        # 按重要性排序（保留原始顺序信息）/ Sort by importance (keep original order info)
        scored_paragraphs.sort(key=lambda x: (-x[1], x[3]))

        # 贪心选择段落直到达到token限制 / Greedily select paragraphs until token limit
        selected: list[tuple[str, int]] = []
        total_tokens = 0
        for para, score, tokens, idx in scored_paragraphs:
            if total_tokens + tokens <= max_tokens:
                selected.append((para, idx))
                total_tokens += tokens
            if total_tokens >= max_tokens * 0.9:
                break

        # 按原始顺序排列 / Arrange in original order
        selected.sort(key=lambda x: x[1])

        return "\n\n".join(para for para, _ in selected)

    def _score_paragraph(self, paragraph: str, index: int, total: int) -> float:
        """评估段落重要性 / Score paragraph importance

        考虑因素：
        Considerations:
        - 段落长度（适中的最好）/ Paragraph length (moderate is best)
        - 位置（开头和结尾更重要）/ Position (beginning and end are more important)
        - 信息密度（数字、专有名词多的更重要）
          Information density (more numbers, proper nouns = more important)

        Args:
            paragraph: 段落文本 / Paragraph text
            index: 段落索引 / Paragraph index
            total: 总段落数 / Total paragraph count

        Returns:
            重要性评分 / Importance score
        """
        score = 0.0

        # 位置评分 / Position score
        if total > 0:
            position_ratio = index / max(total - 1, 1)
            # 开头和结尾的段落更重要 / Beginning and end paragraphs are more important
            score += 1.0 - abs(position_ratio - 0.1) * 2  # 开头权重 / Beginning weight
            score += 1.0 - abs(position_ratio - 0.9) * 2  # 结尾权重 / End weight

        # 信息密度评分 / Information density score
        # 数字越多信息密度越高 / More numbers = higher information density
        numbers = len(re.findall(r"\d+", paragraph))
        score += numbers * 0.1

        # 关键词评分 / Keyword score
        important_keywords = [
            "conclusion", "result", "summary", "key", "important",
            "结论", "结果", "总结", "关键", "重要", "核心",
        ]
        para_lower = paragraph.lower()
        for keyword in important_keywords:
            if keyword in para_lower:
                score += 0.5

        # 长度评分（适中的长度得分更高）/ Length score (moderate length scores higher)
        word_count = len(paragraph.split())
        if 10 <= word_count <= 100:
            score += 0.3
        elif word_count > 100:
            score += 0.1

        return score

    def _truncate_single_paragraph(self, text: str, max_tokens: int) -> str:
        """截断单个段落 / Truncate a single paragraph

        在句子边界处截断，尽量保持语义完整。
        Truncates at sentence boundaries to preserve semantic completeness.

        Args:
            text: 输入文本 / Input text
            max_tokens: 最大Token数 / Maximum token count

        Returns:
            截断后的文本 / Truncated text
        """
        sentences = re.split(r'(?<=[.!?。！？])\s+', text)
        result: list[str] = []
        total_tokens = 0

        for sentence in sentences:
            sentence_tokens = self.token_counter.count(sentence)
            if total_tokens + sentence_tokens > max_tokens:
                break
            result.append(sentence)
            total_tokens += sentence_tokens

        truncated = " ".join(result)
        if truncated and total_tokens < self.token_counter.count(text):
            truncated += "..."

        return truncated

    def _compress_json(self, text: str) -> str:
        """压缩JSON文本 / Compress JSON text

        递归压缩JSON对象中的字符串值，保留键名结构。
        Recursively compresses string values in JSON, preserving key structure.

        Args:
            text: JSON文本 / JSON text

        Returns:
            压缩后的JSON文本 / Compressed JSON text
        """
        try:
            data = json.loads(text.strip())
        except json.JSONDecodeError as e:
            raise ValueError(f"JSON解析失败 / JSON parse error: {e}") from e

        compressed_data = self._compress_json_recursive(data)
        return json.dumps(compressed_data, ensure_ascii=False, indent=2)

    def _compress_json_recursive(self, obj: Any) -> Any:
        """递归压缩JSON对象 / Recursively compress JSON object

        Args:
            obj: JSON对象 / JSON object

        Returns:
            压缩后的对象 / Compressed object
        """
        if isinstance(obj, str):
            return self.compress_text(obj)
        elif isinstance(obj, dict):
            if self.preserve_structure:
                # 保留键名，压缩值 / Preserve keys, compress values
                return {
                    key: self._compress_json_recursive(value)
                    for key, value in obj.items()
                }
            return {
                key: self._compress_json_recursive(value)
                for key, value in obj.items()
            }
        elif isinstance(obj, list):
            return [self._compress_json_recursive(item) for item in obj]
        return obj

    def _compress_markdown(self, text: str) -> str:
        """压缩Markdown文本 / Compress Markdown text

        保留标题结构，压缩段落内容。
        Preserves heading structure, compresses paragraph content.

        Args:
            text: Markdown文本 / Markdown text

        Returns:
            压缩后的Markdown文本 / Compressed Markdown text
        """
        lines = text.split("\n")
        result_lines: list[str] = []
        in_code_block = False
        current_paragraph: list[str] = []

        for line in lines:
            # 处理代码块 / Handle code blocks
            if line.strip().startswith("```"):
                in_code_block = not in_code_block
                result_lines.append(line)
                # 代码块前的段落进行压缩 / Compress paragraph before code block
                if current_paragraph:
                    compressed_para = self._compress_paragraph_lines(current_paragraph)
                    result_lines.insert(-1, compressed_para)
                    current_paragraph = []
                continue

            if in_code_block:
                # 代码块内容不压缩 / Don't compress code block content
                result_lines.append(line)
                continue

            # 检测标题 / Detect headings
            heading_match = re.match(r"^(#{1,6})\s+(.+)$", line)
            if heading_match:
                # 压缩之前的段落 / Compress previous paragraph
                if current_paragraph:
                    compressed_para = self._compress_paragraph_lines(current_paragraph)
                    result_lines.append(compressed_para)
                    current_paragraph = []

                if self.preserve_structure:
                    # 保留标题结构 / Preserve heading structure
                    result_lines.append(line)
                else:
                    # 压缩标题文本 / Compress heading text
                    level = heading_match.group(1)
                    heading_text = self.compress_text(heading_match.group(2))
                    result_lines.append(f"{level} {heading_text}")
            elif line.strip():
                current_paragraph.append(line)
            else:
                # 空行：压缩之前的段落 / Blank line: compress previous paragraph
                if current_paragraph:
                    compressed_para = self._compress_paragraph_lines(current_paragraph)
                    result_lines.append(compressed_para)
                    current_paragraph = []
                result_lines.append("")

        # 处理最后的段落 / Handle last paragraph
        if current_paragraph:
            compressed_para = self._compress_paragraph_lines(current_paragraph)
            result_lines.append(compressed_para)

        return "\n".join(result_lines)

    def _compress_paragraph_lines(self, lines: list[str]) -> str:
        """压缩段落行列表 / Compress paragraph line list

        Args:
            lines: 段落行列表 / Paragraph line list

        Returns:
            压缩后的段落文本 / Compressed paragraph text
        """
        paragraph = "\n".join(lines)
        return self.compress_text(paragraph)

    def _compress_log(self, text: str) -> str:
        """压缩日志文本 / Compress log text

        保留日志级别和时间戳，压缩日志消息。
        Preserves log level and timestamp, compresses log messages.

        Args:
            text: 日志文本 / Log text

        Returns:
            压缩后的日志文本 / Compressed log text
        """
        lines = text.strip().split("\n")
        result_lines: list[str] = []

        for line in lines:
            if not line.strip():
                continue

            # 尝试分离日志元数据和消息 / Try to separate log metadata and message
            log_match = re.match(
                r"^(\d{4}[-/]\d{2}[-/]\d{2}[\sT]\d{2}:\d{2}:\d{2}(?:\.\d+)?)\s*"
                r"(?:\[|(\w+))\s*(?:(ERROR|WARN(?:ING)?|INFO|DEBUG|CRITICAL|FATAL))\s*(?:\]|\s)"
                r"\s*(.*)$",
                line,
            )

            if log_match:
                timestamp = log_match.group(1)
                level = log_match.group(3)
                message = log_match.group(4)
                compressed_message = self.compress_text(message)
                result_lines.append(f"{timestamp} [{level}] {compressed_message}")
            else:
                # 无法解析的行直接压缩 / Unparseable lines compressed directly
                compressed = self.compress_text(line)
                result_lines.append(compressed)

        return "\n".join(result_lines)


class CompressionResult:
    """压缩结果 / Compression Result

    封装压缩操作的输入、输出和统计信息。
    Encapsulates compression operation input, output, and statistics.
    """

    def __init__(
        self,
        original: str,
        compressed: str,
        stats: dict[str, Any],
    ) -> None:
        """初始化压缩结果 / Initialize Compression Result

        Args:
            original: 原始文本 / Original text
            compressed: 压缩后文本 / Compressed text
            stats: 统计信息 / Statistics
        """
        self.original = original
        self.compressed = compressed
        self.stats = stats

    @property
    def compression_ratio(self) -> float:
        """压缩率（百分比）/ Compression ratio (percentage)"""
        return self.stats.get("token_reduction", 0.0)

    @property
    def tokens_saved(self) -> int:
        """节省的Token数 / Number of tokens saved"""
        return self.stats.get("tokens_saved", 0)

    def __repr__(self) -> str:
        return (
            f"CompressionResult("
            f"tokens_saved={self.tokens_saved}, "
            f"compression_ratio={self.compression_ratio}%)"
        )
