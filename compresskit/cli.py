"""
CLI命令行入口模块 / CLI Command-line Entry Module

提供命令行接口，支持管道输入、文件输入和多选项配置。
Provides command-line interface with pipe input, file input, and multi-option configuration.
"""

from __future__ import annotations

import argparse
import sys
from typing import Optional


def create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器 / Create CLI argument parser

    Returns:
        配置好的ArgumentParser实例 / Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        prog="compresskit",
        description="CompressKit - 轻量级LLM输出智能压缩工具包\n"
                    "Lightweight LLM Output Smart Compression Toolkit",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "示例 / Examples:\n"
            "  compresskit input.txt                    # 压缩文件 / Compress file\n"
            "  echo 'text' | compresskit               # 管道输入 / Pipe input\n"
            "  compresskit -m aggressive -s input.txt  # 激进模式+统计 / Aggressive+stats\n"
            "  compresskit -f json data.json            # JSON格式 / JSON format\n"
        ),
    )

    parser.add_argument(
        "input",
        nargs="?",
        default=None,
        help="输入文件路径（不指定则从stdin读取）/ Input file path (reads from stdin if not specified)",
    )

    parser.add_argument(
        "-m", "--mode",
        type=str,
        choices=["light", "medium", "aggressive"],
        default="medium",
        help="压缩模式: light/medium/aggressive [默认: medium]\n"
             "Compression mode: light/medium/aggressive [default: medium]",
    )

    parser.add_argument(
        "-f", "--format",
        type=str,
        choices=["auto", "text", "json", "markdown", "log"],
        default="auto",
        help="输入格式: auto/text/json/markdown/log [默认: auto]\n"
             "Input format: auto/text/json/markdown/log [default: auto]",
    )

    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="输出文件路径（默认stdout）/ Output file path (default: stdout)",
    )

    parser.add_argument(
        "-s", "--stats",
        action="store_true",
        default=False,
        help="显示压缩统计信息 / Show compression statistics",
    )

    parser.add_argument(
        "--preserve-structure",
        action="store_true",
        default=False,
        help="保留文档结构（JSON键/MD标题）/ Preserve document structure (JSON keys/MD headings)",
    )

    parser.add_argument(
        "--no-color",
        action="store_true",
        default=False,
        help="禁用彩色输出 / Disable colored output",
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"CompressKit v{__import__('compresskit').__version__}",
    )

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """CLI主函数 / CLI main function

    Args:
        argv: 命令行参数（None则使用sys.argv）/ Command-line args (None uses sys.argv)

    Returns:
        退出码 / Exit code (0=success, 1=error)
    """
    # 延迟导入避免循环引用 / Lazy import to avoid circular reference
    from compresskit.core import CompressKit

    parser = create_parser()
    args = parser.parse_args(argv)

    # 读取输入 / Read input
    try:
        if args.input:
            with open(args.input, "r", encoding="utf-8") as f:
                text = f.read()
        else:
            # 从stdin读取 / Read from stdin
            if sys.stdin.isatty():
                parser.print_help()
                return 0
            text = sys.stdin.read()
    except FileNotFoundError:
        print(f"错误: 文件不存在 '{args.input}' / Error: File not found '{args.input}'",
              file=sys.stderr)
        return 1
    except PermissionError:
        print(f"错误: 无权限读取文件 '{args.input}' / Error: Permission denied '{args.input}'",
              file=sys.stderr)
        return 1
    except Exception as e:
        print(f"错误: 读取输入失败 / Error: Failed to read input: {e}",
              file=sys.stderr)
        return 1

    if not text or not text.strip():
        print("警告: 输入为空 / Warning: Empty input", file=sys.stderr)
        return 0

    # 执行压缩 / Perform compression
    try:
        ck = CompressKit(
            mode=args.mode,
            input_format=args.format,
            preserve_structure=args.preserve_structure,
        )
        result = ck.compress(text)
    except ValueError as e:
        print(f"错误: {e} / Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"错误: 压缩失败 / Error: Compression failed: {e}", file=sys.stderr)
        return 1

    # 输出结果 / Output result
    use_color = not args.no_color and hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

    if args.stats:
        _print_stats(result.stats, use_color)

    # 写入输出 / Write output
    try:
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(result.compressed)
        else:
            print(result.compressed)
    except Exception as e:
        print(f"错误: 写入输出失败 / Error: Failed to write output: {e}",
              file=sys.stderr)
        return 1

    return 0


def _print_stats(stats: dict, use_color: bool = True) -> None:
    """打印压缩统计信息 / Print compression statistics

    Args:
        stats: 统计信息字典 / Statistics dictionary
        use_color: 是否使用彩色输出 / Whether to use colored output
    """
    if use_color:
        GREEN = "\033[92m"
        YELLOW = "\033[93m"
        CYAN = "\033[96m"
        RESET = "\033[0m"
    else:
        GREEN = YELLOW = CYAN = RESET = ""

    print(f"\n{CYAN}{'=' * 40}{RESET}")
    print(f"{CYAN}  CompressKit 压缩统计 / Compression Stats{RESET}")
    print(f"{CYAN}{'=' * 40}{RESET}")
    print(f"  原始Token数 / Original tokens:   {YELLOW}{stats['original_tokens']}{RESET}")
    print(f"  压缩Token数 / Compressed tokens: {YELLOW}{stats['compressed_tokens']}{RESET}")
    print(f"  节省Token数 / Tokens saved:       {GREEN}{stats['tokens_saved']}{RESET}")
    print(f"  Token压缩率 / Token reduction:    {GREEN}{stats['token_reduction']}%{RESET}")
    print(f"  原始字符数 / Original chars:     {stats['original_chars']}")
    print(f"  压缩字符数 / Compressed chars:  {stats['compressed_chars']}")
    print(f"  字符压缩率 / Char reduction:     {stats['char_reduction']}%")
    print(f"{CYAN}{'=' * 40}{RESET}")


if __name__ == "__main__":
    sys.exit(main())
