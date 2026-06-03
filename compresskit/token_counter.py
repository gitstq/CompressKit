"""
Token计数器模块 / Token Counter Module

提供Token数量估算功能，支持精确计数（tiktoken）和估算计数（标准库）。
Provides token count estimation with precise counting (tiktoken) and estimation (stdlib).
"""

from __future__ import annotations

import re
import unicodedata
from typing import Optional


class TokenCounter:
    """Token计数器 / Token Counter

    支持两种模式：
    Supports two modes:
    1. 精确模式：使用tiktoken库（需安装）
       Precise mode: using tiktoken library (requires installation)
    2. 估算模式：基于启发式规则的字符级估算（纯标准库）
       Estimation mode: character-level heuristic estimation (stdlib only)
    """

    # tiktoken编码器缓存 / tiktoken encoder cache
    _encoder = None
    _tiktoken_available: Optional[bool] = None

    # 各语言每Token平均字符数的估算系数
    # Estimated characters per token for different languages
    CHARS_PER_TOKEN = {
        "en": 4.0,      # 英文 / English
        "zh": 1.5,      # 中文 / Chinese
        "mixed": 2.5,   # 中英混合 / Mixed
        "code": 3.5,    # 代码 / Code
    }

    def __init__(self, use_tiktoken: bool = True) -> None:
        """初始化Token计数器 / Initialize Token Counter

        Args:
            use_tiktoken: 是否尝试使用tiktoken进行精确计数
                         Whether to try using tiktoken for precise counting
        """
        self.use_tiktoken = use_tiktoken
        if use_tiktoken:
            self._init_tiktoken()

    @classmethod
    def _init_tiktoken(cls) -> None:
        """尝试初始化tiktoken编码器 / Try to initialize tiktoken encoder"""
        if cls._tiktoken_available is None:
            try:
                import tiktoken  # type: ignore
                cls._encoder = tiktoken.get_encoding("cl100k_base")
                cls._tiktoken_available = True
            except ImportError:
                cls._tiktoken_available = False

    @property
    def is_tiktoken_available(self) -> bool:
        """检查tiktoken是否可用 / Check if tiktoken is available"""
        return self._tiktoken_available is True

    def count(self, text: str) -> int:
        """计算文本的Token数量 / Count tokens in text

        Args:
            text: 输入文本 / Input text

        Returns:
            Token数量 / Token count
        """
        if not text:
            return 0

        if self.use_tiktoken and self.is_tiktoken_available:
            return len(self._encoder.encode(text))  # type: ignore

        return self._estimate(text)

    def _estimate(self, text: str) -> int:
        """基于启发式规则估算Token数量 / Estimate token count heuristically

        使用字符级估算，考虑语言混合和特殊字符。
        Uses character-level estimation considering language mixing and special chars.

        Args:
            text: 输入文本 / Input text

        Returns:
            估算的Token数量 / Estimated token count
        """
        if not text:
            return 0

        # 检测文本语言比例 / Detect language ratio
        zh_chars = 0
        en_chars = 0
        code_chars = 0
        other_chars = 0

        for char in text:
            cp = ord(char)
            # CJK统一表意文字范围 / CJK Unified Ideographs range
            if (0x4E00 <= cp <= 0x9FFF or
                0x3400 <= cp <= 0x4DBF or
                0x20000 <= cp <= 0x2A6DF or
                0xF900 <= cp <= 0xFAFF):
                zh_chars += 1
            elif char.isascii() and char.isalpha():
                en_chars += 1
            elif char in '{}[]()=<>+-*/.,;:!?@#$%^&_|\\\'"~`':
                code_chars += 1
            elif char.isdigit():
                # 数字通常每个占约0.5个token / Digits typically ~0.5 token each
                code_chars += 0.5
            else:
                other_chars += 1

        total_chars = zh_chars + en_chars + code_chars + other_chars
        if total_chars == 0:
            return 0

        # 计算加权平均字符/Token比 / Calculate weighted avg chars/token
        zh_ratio = zh_chars / total_chars
        en_ratio = en_chars / total_chars

        if zh_ratio > 0.3 and en_ratio > 0.3:
            # 中英混合 / Mixed Chinese-English
            ratio = self.CHARS_PER_TOKEN["mixed"]
        elif zh_ratio > 0.5:
            # 以中文为主 / Chinese-dominant
            ratio = self.CHARS_PER_TOKEN["zh"]
        elif code_chars / total_chars > 0.3:
            # 以代码为主 / Code-dominant
            ratio = self.CHARS_PER_TOKEN["code"]
        else:
            # 以英文为主 / English-dominant
            ratio = self.CHARS_PER_TOKEN["en"]

        # 考虑空白字符的影响 / Account for whitespace impact
        whitespace_count = text.count(' ') + text.count('\n') + text.count('\t')
        adjusted_total = total_chars - (whitespace_count * 0.3)

        return max(1, int(adjusted_total / ratio))

    def count_batch(self, texts: list[str]) -> list[int]:
        """批量计算Token数量 / Batch count tokens

        Args:
            texts: 文本列表 / List of texts

        Returns:
            Token数量列表 / List of token counts
        """
        return [self.count(text) for text in texts]

    def get_stats(self, original: str, compressed: str) -> dict:
        """获取压缩统计信息 / Get compression statistics

        Args:
            original: 原始文本 / Original text
            compressed: 压缩后文本 / Compressed text

        Returns:
            包含统计信息的字典 / Dictionary with statistics
        """
        original_tokens = self.count(original)
        compressed_tokens = self.count(compressed)
        original_chars = len(original)
        compressed_chars = len(compressed)

        token_reduction = 0
        char_reduction = 0
        if original_tokens > 0:
            token_reduction = 1.0 - (compressed_tokens / original_tokens)
        if original_chars > 0:
            char_reduction = 1.0 - (compressed_chars / original_chars)

        return {
            "original_tokens": original_tokens,
            "compressed_tokens": compressed_tokens,
            "token_reduction": round(token_reduction * 100, 1),
            "original_chars": original_chars,
            "compressed_chars": compressed_chars,
            "char_reduction": round(char_reduction * 100, 1),
            "tokens_saved": original_tokens - compressed_tokens,
        }
