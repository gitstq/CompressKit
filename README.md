# CompressKit

轻量级LLM输出智能压缩工具包 / Lightweight LLM Output Smart Compression Toolkit

## 功能 / Features

- 智能文本压缩 / Smart text compression
- Token计数与压缩率统计 / Token counting and compression ratio statistics
- 多格式输入支持 / Multi-format input support (text, JSON, Markdown, log)
- 中英文双语语义优化 / Chinese-English bilingual semantic optimization
- CLI模式 / CLI mode
- Python库模式 / Python library mode

## 安装 / Installation

```bash
pip install -e .
```

## 快速开始 / Quick Start

### CLI模式 / CLI Mode

```bash
compresskit input.txt
echo "text" | compresskit
compresskit -m aggressive -s input.txt
```

### Python库模式 / Python Library Mode

```python
from compresskit import CompressKit

ck = CompressKit(mode="medium")
result = ck.compress("Basically, this is a test with some filler words.")
print(result.compressed)
print(result.stats)
```

## 许可证 / License

MIT License
