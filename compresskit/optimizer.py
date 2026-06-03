"""
中英文语义优化器模块 / Chinese-English Semantic Optimizer Module

识别中英文混合内容，针对性优化填充词和冗余表达。
Identifies Chinese-English mixed content and optimizes filler words and redundant expressions.
"""

from __future__ import annotations

import re
from typing import Optional


class SemanticOptimizer:
    """中英文语义优化器 / Chinese-English Semantic Optimizer

    针对中英文混合内容进行语义层面的优化，包括：
    Performs semantic-level optimization for Chinese-English mixed content, including:
    - 移除填充词 / Removing filler words
    - 简化冗余表达 / Simplifying redundant expressions
    - 优化中英文切换 / Optimizing language switching
    """

    # 英文填充词模式（不区分大小写） / English filler word patterns (case-insensitive)
    ENGLISH_FILLERS: list[str] = [
        r"\bbasically\b",
        r"\bessentially\b",
        r"\bactually\b",
        r"\bliterally\b",
        r"\bfrankly\b",
        r"\bhonestly\b",
        r"\bsimply\b",
        r"\bjust\b",
        r"\breally\b",
        r"\bvery\b",
        r"\bquite\b",
        r"\brather\b",
        r"\bpretty\b(?!\s+much)",  # 避免匹配 "pretty much" 中的 pretty
        r"\bin fact\b",
        r"\bas a matter of fact\b",
        r"\bfor the most part\b",
        r"\bto be honest\b",
        r"\bto tell you the truth\b",
        r"\bat the end of the day\b",
        r"\bin other words\b",
        r"\bthat being said\b",
        r"\bit goes without saying\b",
        r"\bit is worth noting that\b",
        r"\bit should be noted that\b",
        r"\bit is important to note that\b",
        r"\bthe thing is\b",
        r"\bwhat I mean is\b",
        r"\bI mean\b",
        r"\byou know\b",
        r"\blike I said\b",
        r"\bas you can see\b",
        r"\bas previously mentioned\b",
    ]

    # 中文填充词模式 / Chinese filler word patterns
    CHINESE_FILLERS: list[str] = [
        r"基本上",
        r"其实",
        r"总的来说",
        r"简单来说",
        r"老实说",
        r"说实话",
        r"事实上",
        r"实际上",
        r"众所周知",
        r"不言而喻",
        r"值得注意的是",
        r"需要指出的是",
        r"也就是说",
        r"换句话说",
        r"换言之",
        r"换言之来说",
        r"简而言之",
        r"综上所述",
        r"总而言之",
        r"归根结底",
        r"从根本上说",
        r"从本质上讲",
        r"本质上",
        r"从根本上",
        r"可以说",
        r"显而易见",
        r"毋庸置疑",
        r"毫无疑问",
        r"毫无疑问地",
        r"确实",
        r"的确",
        r"真的",
        r"非常",
        r"特别",
        r"十分",
        r"相当",
        r"挺",
        r"蛮",
    ]

    # 冗余表达替换规则 / Redundant expression replacement rules
    REDUNDANT_PATTERNS: list[tuple[str, str]] = [
        # 英文冗余 / English redundancies
        (r"\brepeat(?:ed|s)?(?:ing)?\s+again\b", "repeat"),
        (r"\badvance\s+planning\b", "planning"),
        (r"\bbasic\s+essentials\b", "essentials"),
        (r"\bend\s+result\b", "result"),
        (r"\bfinal\s+outcome\b", "outcome"),
        (r"\bfree\s+gift\b", "gift"),
        (r"\bfuture\s+plans\b", "plans"),
        (r"\bjoin\s+together\b", "join"),
        (r"\bpast\s+history\b", "history"),
        (r"\bcompletely\s+finished\b", "finished"),
        (r"\babsolutely\s+certain\b", "certain"),
        # 中文冗余 / Chinese redundancies
        (r"重复(?:了)?(?:一遍)?(?:又)?重复", "重复"),
        (r"未来(?:的)?计划", "计划"),
        (r"过去(?:的)?历史", "历史"),
        (r"最终(?:的)?结果", "结果"),
    ]

    def __init__(self, mode: str = "medium") -> None:
        """初始化语义优化器 / Initialize Semantic Optimizer

        Args:
            mode: 优化模式 / Optimization mode
                  - light: 仅移除最明显的填充词 / Only remove most obvious fillers
                  - medium: 移除填充词和冗余表达 / Remove fillers and redundancies
                  - aggressive: 更激进的优化 / More aggressive optimization
        """
        self.mode = mode
        self._compile_patterns()

    def _compile_patterns(self) -> None:
        """编译正则表达式模式 / Compile regex patterns"""
        # 根据模式选择填充词 / Select fillers based on mode
        if self.mode == "light":
            # 仅使用最常见的填充词 / Only use most common fillers
            en_fillers = self.ENGLISH_FILLERS[:10]
            zh_fillers = self.CHINESE_FILLERS[:10]
        elif self.mode == "aggressive":
            en_fillers = self.ENGLISH_FILLERS
            zh_fillers = self.CHINESE_FILLERS
        else:  # medium
            en_fillers = self.ENGLISH_FILLERS[:20]
            zh_fillers = self.CHINESE_FILLERS[:20]

        self._en_filler_patterns = [
            re.compile(pattern, re.IGNORECASE) for pattern in en_fillers
        ]
        self._zh_filler_patterns = [
            re.compile(pattern) for pattern in zh_fillers
        ]
        self._redundant_patterns = [
            (re.compile(pattern, re.IGNORECASE), replacement)
            for pattern, replacement in self.REDUNDANT_PATTERNS
        ]

    def detect_language_ratio(self, text: str) -> dict[str, float]:
        """检测文本中中英文比例 / Detect Chinese-English ratio in text

        Args:
            text: 输入文本 / Input text

        Returns:
            包含各语言比例的字典 / Dictionary with language ratios
        """
        if not text:
            return {"chinese": 0.0, "english": 0.0, "other": 0.0}

        zh_count = 0
        en_count = 0
        other_count = 0

        for char in text:
            cp = ord(char)
            if (0x4E00 <= cp <= 0x9FFF or
                0x3400 <= cp <= 0x4DBF or
                0xF900 <= cp <= 0xFAFF):
                zh_count += 1
            elif char.isascii() and char.isalpha():
                en_count += 1
            elif not char.isspace():
                other_count += 1

        total = zh_count + en_count + other_count
        if total == 0:
            return {"chinese": 0.0, "english": 0.0, "other": 0.0}

        return {
            "chinese": round(zh_count / total * 100, 1),
            "english": round(en_count / total * 100, 1),
            "other": round(other_count / total * 100, 1),
        }

    def remove_fillers(self, text: str) -> str:
        """移除填充词 / Remove filler words

        Args:
            text: 输入文本 / Input text

        Returns:
            移除填充词后的文本 / Text with fillers removed
        """
        if not text:
            return text

        result = text

        # 移除英文填充词 / Remove English fillers
        for pattern in self._en_filler_patterns:
            result = pattern.sub("", result)

        # 移除中文填充词 / Remove Chinese fillers
        for pattern in self._zh_filler_patterns:
            result = pattern.sub("", result)

        # 清理多余空格 / Clean up extra spaces
        result = re.sub(r"  +", " ", result)
        result = re.sub(r" +\n", "\n", result)
        result = re.sub(r"\n +", "\n", result)

        return result.strip()

    def remove_redundancies(self, text: str) -> str:
        """移除冗余表达 / Remove redundant expressions

        Args:
            text: 输入文本 / Input text

        Returns:
            移除冗余表达后的文本 / Text with redundancies removed
        """
        if not text:
            return text

        result = text
        for pattern, replacement in self._redundant_patterns:
            result = pattern.sub(replacement, result)

        return result

    def optimize(self, text: str) -> str:
        """执行完整的语义优化 / Perform full semantic optimization

        Args:
            text: 输入文本 / Input text

        Returns:
            优化后的文本 / Optimized text
        """
        if not text:
            return text

        result = text

        # 步骤1：移除冗余表达 / Step 1: Remove redundant expressions
        result = self.remove_redundancies(result)

        # 步骤2：移除填充词 / Step 2: Remove filler words
        result = self.remove_fillers(result)

        # 步骤3：清理标点周围的空格 / Step 3: Clean spaces around punctuation
        result = re.sub(r"\s+([.,;:!?])", r"\1", result)
        # 中文标点前的空格 / Spaces before Chinese punctuation
        result = re.sub(r"\s+([，。；：！？、）】」』])", r"\1", result)

        return result.strip()
