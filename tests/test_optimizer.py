"""
中英文语义优化器测试 / Chinese-English Semantic Optimizer Tests

测试SemanticOptimizer类的语义优化功能，包括填充词移除、冗余表达替换和语言检测。
Tests SemanticOptimizer class semantic optimization features including filler removal,
redundant expression replacement, and language detection.
"""

import pytest

from compresskit.optimizer import SemanticOptimizer


class TestOptimizerInit:
    """优化器初始化测试 / Optimizer initialization tests"""

    def test_default_init(self) -> None:
        """测试默认初始化 / Test default initialization"""
        opt = SemanticOptimizer()
        assert opt.mode == "medium"

    def test_light_mode_init(self) -> None:
        """测试light模式初始化 / Test light mode initialization"""
        opt = SemanticOptimizer(mode="light")
        assert opt.mode == "light"
        # light模式使用更少的填充词 / light mode uses fewer fillers
        assert len(opt._en_filler_patterns) < len(SemanticOptimizer.ENGLISH_FILLERS)

    def test_aggressive_mode_init(self) -> None:
        """测试aggressive模式初始化 / Test aggressive mode initialization"""
        opt = SemanticOptimizer(mode="aggressive")
        assert opt.mode == "aggressive"
        # aggressive模式使用所有填充词 / aggressive mode uses all fillers
        assert len(opt._en_filler_patterns) == len(SemanticOptimizer.ENGLISH_FILLERS)

    def test_medium_mode_init(self) -> None:
        """测试medium模式初始化 / Test medium mode initialization"""
        opt = SemanticOptimizer(mode="medium")
        assert opt.mode == "medium"
        # medium模式使用部分填充词 / medium mode uses some fillers
        assert len(opt._en_filler_patterns) == 20


class TestLanguageDetection:
    """语言检测测试 / Language detection tests"""

    def test_pure_english(self) -> None:
        """测试纯英文检测 / Test pure English detection"""
        opt = SemanticOptimizer()
        text = "This is a purely English text."
        ratio = opt.detect_language_ratio(text)
        assert ratio["english"] > 80.0
        assert ratio["chinese"] == 0.0

    def test_pure_chinese(self) -> None:
        """测试纯中文检测 / Test pure Chinese detection"""
        opt = SemanticOptimizer()
        text = "这是一段纯中文的测试文本。"
        ratio = opt.detect_language_ratio(text)
        assert ratio["chinese"] > 80.0
        assert ratio["english"] == 0.0

    def test_mixed_text(self) -> None:
        """测试中英混合文本检测 / Test mixed Chinese-English text detection"""
        opt = SemanticOptimizer()
        text = "Hello世界，this is 混合文本。"
        ratio = opt.detect_language_ratio(text)
        assert ratio["chinese"] > 0
        assert ratio["english"] > 0

    def test_empty_text_ratio(self) -> None:
        """测试空文本比例 / Test empty text ratio"""
        opt = SemanticOptimizer()
        ratio = opt.detect_language_ratio("")
        assert ratio["chinese"] == 0.0
        assert ratio["english"] == 0.0
        assert ratio["other"] == 0.0

    def test_code_heavy_text(self) -> None:
        """测试代码密集文本 / Test code-heavy text"""
        opt = SemanticOptimizer()
        text = "def foo():\n    return bar()"
        ratio = opt.detect_language_ratio(text)
        assert ratio["english"] > 0
        assert ratio["other"] > 0


class TestFillerRemoval:
    """填充词移除测试 / Filler removal tests"""

    def test_remove_english_filler_basically(self) -> None:
        """测试移除英文填充词basically / Test removing English filler 'basically'"""
        opt = SemanticOptimizer(mode="light")
        text = "Basically, this is a test."
        result = opt.remove_fillers(text)
        assert "Basically" not in result
        assert "basically" not in result.lower()

    def test_remove_english_filler_actually(self) -> None:
        """测试移除英文填充词actually / Test removing English filler 'actually'"""
        opt = SemanticOptimizer(mode="light")
        text = "Actually, this works fine."
        result = opt.remove_fillers(text)
        assert "Actually" not in result

    def test_remove_chinese_filler(self) -> None:
        """测试移除中文填充词 / Test removing Chinese filler"""
        opt = SemanticOptimizer(mode="light")
        text = "基本上，这是一个测试。"
        result = opt.remove_fillers(text)
        assert "基本上" not in result

    def test_remove_multiple_fillers(self) -> None:
        """测试移除多个填充词 / Test removing multiple fillers"""
        opt = SemanticOptimizer(mode="medium")
        text = "Basically, actually, this is essentially a test."
        result = opt.remove_fillers(text)
        assert "Basically" not in result
        assert "actually" not in result.lower()

    def test_empty_text_no_error(self) -> None:
        """测试空文本不报错 / Test empty text no error"""
        opt = SemanticOptimizer()
        result = opt.remove_fillers("")
        assert result == ""


class TestRedundancyRemoval:
    """冗余表达移除测试 / Redundant expression removal tests"""

    def test_remove_repeat_again(self) -> None:
        """测试移除repeat again / Test removing 'repeat again'"""
        opt = SemanticOptimizer()
        text = "We need to repeat again the process."
        result = opt.remove_redundancies(text)
        assert "repeat again" not in result.lower()

    def test_remove_advance_planning(self) -> None:
        """测试移除advance planning / Test removing 'advance planning'"""
        opt = SemanticOptimizer()
        text = "We need advance planning for the project."
        result = opt.remove_redundancies(text)
        assert "advance planning" not in result.lower()

    def test_remove_end_result(self) -> None:
        """测试移除end result / Test removing 'end result'"""
        opt = SemanticOptimizer()
        text = "The end result was satisfactory."
        result = opt.remove_redundancies(text)
        assert "end result" not in result.lower()

    def test_remove_chinese_redundancy(self) -> None:
        """测试移除中文冗余表达 / Test removing Chinese redundancy"""
        opt = SemanticOptimizer()
        text = "我们需要未来的计划。"
        result = opt.remove_redundancies(text)
        assert "未来的计划" not in result

    def test_empty_text_no_error(self) -> None:
        """测试空文本不报错 / Test empty text no error"""
        opt = SemanticOptimizer()
        result = opt.remove_redundancies("")
        assert result == ""


class TestFullOptimization:
    """完整优化测试 / Full optimization tests"""

    def test_full_optimization(self) -> None:
        """测试完整优化流程 / Test full optimization pipeline"""
        opt = SemanticOptimizer(mode="medium")
        text = "Basically, we need to repeat again the process. Actually, it is important."
        result = opt.optimize(text)
        assert "Basically" not in result
        assert "repeat again" not in result.lower()

    def test_optimize_preserves_meaning(self) -> None:
        """测试优化保留含义 / Test optimization preserves meaning"""
        opt = SemanticOptimizer(mode="medium")
        text = "The system processes data and returns results."
        result = opt.optimize(text)
        assert "processes" in result or "process" in result
        assert "data" in result

    def test_optimize_chinese_text(self) -> None:
        """测试优化中文文本 / Test optimizing Chinese text"""
        opt = SemanticOptimizer(mode="medium")
        text = "基本上，系统处理数据。其实，结果很好。"
        result = opt.optimize(text)
        assert "基本上" not in result
        assert "其实" not in result

    def test_optimize_mixed_text(self) -> None:
        """测试优化中英混合文本 / Test optimizing mixed text"""
        opt = SemanticOptimizer(mode="medium")
        text = "Basically，基本上这是一个测试。"
        result = opt.optimize(text)
        assert "Basically" not in result
        assert "基本上" not in result

    def test_optimize_empty_text(self) -> None:
        """测试优化空文本 / Test optimizing empty text"""
        opt = SemanticOptimizer()
        result = opt.optimize("")
        assert result == ""

    def test_optimize_cleans_extra_spaces(self) -> None:
        """测试优化清理多余空格 / Test optimization cleans extra spaces"""
        opt = SemanticOptimizer(mode="medium")
        text = "Basically , this is a test ."
        result = opt.optimize(text)
        assert "Basically" not in result
        # 不应该有连续多个空格 / Should not have consecutive spaces
        assert "  " not in result


class TestPunctuationCleanup:
    """标点清理测试 / Punctuation cleanup tests"""

    def test_clean_spaces_before_punctuation(self) -> None:
        """测试清理标点前的空格 / Test cleaning spaces before punctuation"""
        opt = SemanticOptimizer()
        text = "Hello world ! How are you ?"
        result = opt.optimize(text)
        assert "world !" not in result
        assert "you ?" not in result

    def test_clean_spaces_before_chinese_punctuation(self) -> None:
        """测试清理中文标点前的空格 / Test cleaning spaces before Chinese punctuation"""
        opt = SemanticOptimizer()
        text = "你好 ，世界 。"
        result = opt.optimize(text)
        assert "你好 ，" not in result
        assert "世界 。" not in result

    def test_preserve_valid_spacing(self) -> None:
        """测试保留有效空格 / Test preserving valid spacing"""
        opt = SemanticOptimizer()
        text = "Hello world. This is fine."
        result = opt.optimize(text)
        assert "Hello world." in result
