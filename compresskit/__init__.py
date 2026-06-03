"""
CompressKit - 轻量级LLM输出智能压缩工具包
Lightweight LLM Output Smart Compression Toolkit

一个零重依赖的文本压缩工具，专为优化LLM输出设计。
A zero-heavy-dependency text compression tool designed for optimizing LLM output.
"""

__version__ = "0.1.0"
__author__ = "CompressKit Team"

from compresskit.core import CompressKit
from compresskit.token_counter import TokenCounter
from compresskit.formatters import Formatter
from compresskit.optimizer import SemanticOptimizer

# 核心API导出 / Core API exports
__all__ = [
    "CompressKit",
    "TokenCounter",
    "Formatter",
    "SemanticOptimizer",
    "__version__",
]
