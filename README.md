<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Zero_Dependency-core-orange.svg" alt="Zero Dependency">
  <img src="https://img.shields.io/badge/Tests-131%20Passed-brightgreen.svg" alt="Tests">
</p>

<h1 align="center">🗜️ CompressKit</h1>

<p align="center">
  <b>轻量级LLM输出智能压缩工具包</b><br>
  <i>Lightweight LLM Output Intelligent Compression Toolkit</i>
</p>

<p align="center">
  <a href="#-简体中文">简体中文</a> ·
  <a href="#-繁體中文">繁體中文</a> ·
  <a href="#-english">English</a>
</p>

---

<a id="-简体中文"></a>

## 🎉 项目介绍 | 简体中文

**CompressKit** 是一款专为优化大语言模型（LLM）输出设计的轻量级文本压缩工具包。它能智能地压缩文本、日志、JSON和Markdown内容，在**保留核心语义**的前提下，实现 **60-95% 的Token减少**，显著降低API调用成本。

### 💡 灵感来源

受GitHub Trending热门项目启发，CompressKit从零开始独立自研，采用纯Python实现，零重依赖，同时针对中英文双语场景进行了深度优化。

### 🌟 自研差异化亮点

- **零重依赖核心**：压缩引擎仅使用Python标准库，无需安装任何第三方包
- **中英文双语优化**：内置30+中文填充词和30+英文填充词的智能识别与移除
- **多格式智能识别**：自动检测JSON、Markdown、日志、纯文本格式，选择最优压缩策略
- **三档压缩模式**：Light / Medium / Aggressive，适配不同场景需求
- **CLI + 库双模式**：命令行一键使用，也可作为Python库灵活集成

---

## ✨ 核心特性

- 🗜️ **智能文本压缩** — 空白压缩、重复段落检测（Jaccard相似度）、冗余填充词移除
- 📊 **Token统计面板** — 实时显示压缩前后的Token数量、字符数和压缩率
- 📄 **多格式支持** — 纯文本、JSON（递归压缩值字段）、Markdown（保留标题结构）、日志文件
- 🌐 **双语语义优化** — 针对中文和英文的填充词、冗余表达进行智能清理
- 🎯 **智能截断** — 超长文本按段落重要性评分截断，保留核心信息
- 🖥️ **CLI命令行** — 支持管道输入、文件输入、彩色统计输出
- 📦 **Python库集成** — 简洁的API设计，3行代码即可完成压缩
- 🧪 **131个测试用例** — 完整的测试覆盖，确保压缩质量

---

## 🚀 快速开始

### 环境要求

- Python 3.9 或更高版本
- pip（Python包管理器）

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/CompressKit.git
cd CompressKit

# 安装（开发模式）
pip install -e .

# 可选：安装精确Token计数支持
pip install tiktoken
```

### CLI使用

```bash
# 压缩文件
compresskit input.txt

# 管道输入
echo "这是一段很长的文本内容..." | compresskit

# 指定压缩模式 + 显示统计
compresskit -m aggressive -s input.txt

# 压缩JSON文件
compresskit -f json data.json

# 压缩Markdown文件（保留结构）
compresskit -f markdown --preserve-structure README.md

# 输出到文件
compresskit -o compressed.txt input.txt
```

### Python库使用

```python
from compresskit import CompressKit

# 创建压缩引擎（默认medium模式）
ck = CompressKit(mode="medium")

# 压缩文本
result = ck.compress("基本上，这个功能其实是非常重要和关键的。")
print(result.compressed)  # "这个功能非常重要和关键的。"
print(result.stats)       # Token统计信息

# 激进模式压缩
ck_aggressive = CompressKit(mode="aggressive")
result = ck_aggressive.compress(long_text)

# 压缩JSON
import json
data = json.dumps({"message": "Basically, this is essentially a test..."})
result = ck.compress(data)
```

---

## 📖 详细使用指南

### 压缩模式说明

| 模式 | 最大Token | 重复阈值 | 填充词移除 | 智能截断 | 适用场景 |
|------|----------|---------|-----------|---------|---------|
| `light` | 8000 | 0.85 | ❌ | ❌ | 保留原始格式，轻度优化 |
| `medium` | 4000 | 0.70 | ✅ | ✅ | 日常使用，平衡压缩与质量 |
| `aggressive` | 2000 | 0.50 | ✅ | ✅ | 极致压缩，适合RAG/长上下文 |

### CLI完整参数

```
compresskit [OPTIONS] [INPUT]

选项:
  -m, --mode TEXT      压缩模式: light/medium/aggressive [默认: medium]
  -f, --format TEXT    输入格式: auto/text/json/markdown/log [默认: auto]
  -o, --output TEXT    输出文件路径（默认stdout）
  -s, --stats          显示压缩统计信息
  --preserve-structure 保留文档结构（JSON键/MD标题）
  --no-color           禁用彩色输出
  -v, --version        显示版本号
```

### 典型使用场景

**场景1：压缩LLM API响应**
```python
from compresskit import CompressKit

# 压缩API返回的长文本，减少存储和传输成本
ck = CompressKit(mode="medium")
result = ck.compress(llm_response)
```

**场景2：日志文件压缩**
```bash
# 压缩应用日志，保留关键信息
compresskit -f log -s application.log -o compressed.log
```

**场景3：RAG文档预处理**
```python
# 预处理文档，减少嵌入成本
ck = CompressKit(mode="aggressive")
for doc in documents:
    compressed = ck.compress(doc["content"])
```

---

## 💡 设计思路与迭代规划

### 设计理念

CompressKit遵循**"语义优先，结构其次"**的设计原则。在压缩过程中，优先保证核心信息的完整性，其次考虑文档结构的保留。通过多层压缩管线（空白→语义→去重→截断），实现渐进式压缩。

### 技术选型

- **纯Python标准库**：确保零依赖安装，降低使用门槛
- **Jaccard相似度**：轻量高效的重复检测算法
- **启发式Token估算**：无需tiktoken也可工作，安装后自动升级为精确计数

### 后续迭代计划

- [ ] 增加流式压缩支持（大文件处理）
- [ ] 支持HTML格式压缩
- [ ] 增加MCP服务器模式
- [ ] 支持自定义填充词词典
- [ ] 增加压缩预览和对比功能

---

## 📦 打包与部署

```bash
# 安装打包工具
pip install build

# 构建分发包
python -m build

# 安装到本地
pip install dist/compresskit-*.whl
```

---

## 🤝 贡献指南

欢迎贡献代码！请遵循以下规范：

1. Fork本仓库
2. 创建特性分支：`git checkout -b feature/your-feature`
3. 提交更改：`git commit -m "feat: add your feature"`
4. 推送分支：`git push origin feature/your-feature`
5. 提交Pull Request

提交信息请遵循Angular规范：`feat:` / `fix:` / `docs:` / `refactor:` / `test:`

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

<a id="-繁體中文"></a>

## 🎉 專案介紹 | 繁體中文

**CompressKit** 是一款專為優化大型語言模型（LLM）輸出設計的輕量級文字壓縮工具包。它能智慧地壓縮文字、日誌、JSON和Markdown內容，在**保留核心語義**的前提下，實現 **60-95% 的Token減少**，顯著降低API呼叫成本。

### 💡 靈感來源

受GitHub Trending熱門專案啟發，CompressKit從零開始獨立自研，採用純Python實現，零重依賴，同時針對中英文雙語場景進行了深度優化。

### 🌟 自研差異化亮點

- **零重依賴核心**：壓縮引擎僅使用Python標準庫，無需安裝任何第三方套件
- **中英文雙語優化**：內建30+中文填充詞和30+英文填充詞的智慧識別與移除
- **多格式智慧識別**：自動偵測JSON、Markdown、日誌、純文字格式，選擇最優壓縮策略
- **三檔壓縮模式**：Light / Medium / Aggressive，適配不同場景需求
- **CLI + 函式庫雙模式**：命令列一鍵使用，也可作為Python函式庫靈活整合

---

## ✨ 核心特性

- 🗜️ **智慧文字壓縮** — 空白壓縮、重複段落偵測（Jaccard相似度）、冗餘填充詞移除
- 📊 **Token統計面板** — 即時顯示壓縮前後的Token數量、字元數和壓縮率
- 📄 **多格式支援** — 純文字、JSON（遞迴壓縮值欄位）、Markdown（保留標題結構）、日誌檔案
- 🌐 **雙語語義優化** — 針對中文和英文的填充詞、冗餘表達進行智慧清理
- 🎯 **智慧截斷** — 超長文字按段落重要性評分截斷，保留核心資訊
- 🖥️ **CLI命令列** — 支援管道輸入、檔案輸入、彩色統計輸出
- 📦 **Python函式庫整合** — 簡潔的API設計，3行程式碼即可完成壓縮
- 🧪 **131個測試用例** — 完整的測試覆蓋，確保壓縮品質

---

## 🚀 快速開始

### 環境需求

- Python 3.9 或更高版本
- pip（Python套件管理器）

### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/CompressKit.git
cd CompressKit

# 安裝（開發模式）
pip install -e .

# 可選：安裝精確Token計數支援
pip install tiktoken
```

### CLI使用

```bash
# 壓縮檔案
compresskit input.txt

# 管道輸入
echo "這是一段很長的文字內容..." | compresskit

# 指定壓縮模式 + 顯示統計
compresskit -m aggressive -s input.txt

# 壓縮JSON檔案
compresskit -f json data.json

# 壓縮Markdown檔案（保留結構）
compresskit -f markdown --preserve-structure README.md

# 輸出到檔案
compresskit -o compressed.txt input.txt
```

### Python函式庫使用

```python
from compresskit import CompressKit

# 建立壓縮引擎（預設medium模式）
ck = CompressKit(mode="medium")

# 壓縮文字
result = ck.compress("基本上，這個功能其實是非常重要的和關鍵的。")
print(result.compressed)  # "這個功能非常重要和關鍵的。"
print(result.stats)       # Token統計資訊

# 激進模式壓縮
ck_aggressive = CompressKit(mode="aggressive")
result = ck_aggressive.compress(long_text)

# 壓縮JSON
import json
data = json.dumps({"message": "Basically, this is essentially a test..."})
result = ck.compress(data)
```

---

## 📖 詳細使用指南

### 壓縮模式說明

| 模式 | 最大Token | 重複閾值 | 填充詞移除 | 智慧截斷 | 適用場景 |
|------|----------|---------|-----------|---------|---------|
| `light` | 8000 | 0.85 | ❌ | ❌ | 保留原始格式，輕度優化 |
| `medium` | 4000 | 0.70 | ✅ | ✅ | 日常使用，平衡壓縮與品質 |
| `aggressive` | 2000 | 0.50 | ✅ | ✅ | 極致壓縮，適合RAG/長上下文 |

### CLI完整參數

```
compresskit [OPTIONS] [INPUT]

選項:
  -m, --mode TEXT      壓縮模式: light/medium/aggressive [預設: medium]
  -f, --format TEXT    輸入格式: auto/text/json/markdown/log [預設: auto]
  -o, --output TEXT    輸出檔案路徑（預設stdout）
  -s, --stats          顯示壓縮統計資訊
  --preserve-structure 保留文件結構（JSON鍵/MD標題）
  --no-color           停用彩色輸出
  -v, --version        顯示版本號
```

### 典型使用場景

**場景1：壓縮LLM API回應**
```python
from compresskit import CompressKit

# 壓縮API返回的長文字，減少儲存和傳輸成本
ck = CompressKit(mode="medium")
result = ck.compress(llm_response)
```

**場景2：日誌檔案壓縮**
```bash
# 壓縮應用日誌，保留關鍵資訊
compresskit -f log -s application.log -o compressed.log
```

**場景3：RAG文件預處理**
```python
# 預處理文件，減少嵌入成本
ck = CompressKit(mode="aggressive")
for doc in documents:
    compressed = ck.compress(doc["content"])
```

---

## 💡 設計思路與迭代規劃

### 設計理念

CompressKit遵循**「語義優先，結構其次」**的設計原則。在壓縮過程中，優先保證核心資訊的完整性，其次考慮文件結構的保留。透過多層壓縮管線（空白→語義→去重→截斷），實現漸進式壓縮。

### 技術選型

- **純Python標準庫**：確保零依賴安裝，降低使用門檻
- **Jaccard相似度**：輕量高效的重複偵測演算法
- **啟發式Token估算**：無需tiktoken也可工作，安裝後自動升級為精確計數

### 後續迭代計劃

- [ ] 增加串流壓縮支援（大檔案處理）
- [ ] 支援HTML格式壓縮
- [ ] 增加MCP伺服器模式
- [ ] 支援自訂填充詞詞典
- [ ] 增加壓縮預覽和對比功能

---

## 📦 打包與部署

```bash
# 安裝打包工具
pip install build

# 建構分發包
python -m build

# 安裝到本地
pip install dist/compresskit-*.whl
```

---

## 🤝 貢獻指南

歡迎貢獻程式碼！請遵循以下規範：

1. Fork本倉庫
2. 建立特性分支：`git checkout -b feature/your-feature`
3. 提交變更：`git commit -m "feat: add your feature"`
4. 推送分支：`git push origin feature/your-feature`
5. 提交Pull Request

提交資訊請遵循Angular規範：`feat:` / `fix:` / `docs:` / `refactor:` / `test:`

---

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

<a id="-english"></a>

## 🎉 Project Introduction

**CompressKit** is a lightweight text compression toolkit designed specifically for optimizing Large Language Model (LLM) outputs. It intelligently compresses text, logs, JSON, and Markdown content while **preserving core semantics**, achieving **60-95% Token reduction** and significantly lowering API costs.

### 💡 Inspiration

Inspired by trending projects on GitHub, CompressKit is built from scratch as an independent project. It uses pure Python implementation with zero heavy dependencies, and features deep optimization for both Chinese and English bilingual scenarios.

### 🌟 Differentiation Highlights

- **Zero Heavy Dependencies** — The compression engine uses only Python standard library
- **Bilingual Optimization** — Built-in intelligent detection and removal of 30+ Chinese and 30+ English filler words
- **Smart Format Detection** — Auto-detects JSON, Markdown, log, and plain text formats
- **Three Compression Modes** — Light / Medium / Aggressive for different use cases
- **CLI + Library Dual Mode** — One-click CLI usage or flexible Python library integration

---

## ✨ Core Features

- 🗜️ **Smart Text Compression** — Whitespace compression, duplicate paragraph detection (Jaccard similarity), filler word removal
- 📊 **Token Statistics Dashboard** — Real-time display of token count, character count, and compression ratio
- 📄 **Multi-Format Support** — Plain text, JSON (recursive value compression), Markdown (preserve heading structure), log files
- 🌐 **Bilingual Semantic Optimization** — Intelligent cleanup of filler words and redundant expressions in both Chinese and English
- 🎯 **Smart Truncation** — Truncates overly long text by paragraph importance scoring, preserving core information
- 🖥️ **CLI Interface** — Supports pipe input, file input, and colored statistics output
- 📦 **Python Library Integration** — Clean API design, compress in just 3 lines of code
- 🧪 **131 Test Cases** — Comprehensive test coverage ensuring compression quality

---

## 🚀 Quick Start

### Requirements

- Python 3.9 or higher
- pip (Python package manager)

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/CompressKit.git
cd CompressKit

# Install (development mode)
pip install -e .

# Optional: Install precise token counting support
pip install tiktoken
```

### CLI Usage

```bash
# Compress a file
compresskit input.txt

# Pipe input
echo "This is a long text content..." | compresskit

# Specify compression mode + show statistics
compresskit -m aggressive -s input.txt

# Compress JSON file
compresskit -f json data.json

# Compress Markdown file (preserve structure)
compresskit -f markdown --preserve-structure README.md

# Output to file
compresskit -o compressed.txt input.txt
```

### Python Library Usage

```python
from compresskit import CompressKit

# Create compression engine (default: medium mode)
ck = CompressKit(mode="medium")

# Compress text
result = ck.compress("Basically, this feature is essentially very important and crucial.")
print(result.compressed)  # "This feature is very important and crucial."
print(result.stats)       # Token statistics

# Aggressive mode compression
ck_aggressive = CompressKit(mode="aggressive")
result = ck_aggressive.compress(long_text)

# Compress JSON
import json
data = json.dumps({"message": "Basically, this is essentially a test..."})
result = ck.compress(data)
```

---

## 📖 Detailed Usage Guide

### Compression Modes

| Mode | Max Tokens | Duplicate Threshold | Filler Removal | Smart Truncate | Use Case |
|------|-----------|---------------------|---------------|---------------|----------|
| `light` | 8000 | 0.85 | ❌ | ❌ | Preserve original format, light optimization |
| `medium` | 4000 | 0.70 | ✅ | ✅ | Daily use, balance compression & quality |
| `aggressive` | 2000 | 0.50 | ✅ | ✅ | Maximum compression, ideal for RAG/long context |

### Full CLI Options

```
compresskit [OPTIONS] [INPUT]

Options:
  -m, --mode TEXT      Compression mode: light/medium/aggressive [default: medium]
  -f, --format TEXT    Input format: auto/text/json/markdown/log [default: auto]
  -o, --output TEXT    Output file path (default: stdout)
  -s, --stats          Show compression statistics
  --preserve-structure Preserve document structure (JSON keys/MD headings)
  --no-color           Disable colored output
  -v, --version        Show version number
```

### Typical Use Cases

**Use Case 1: Compress LLM API Responses**
```python
from compresskit import CompressKit

# Compress long API responses to reduce storage and transfer costs
ck = CompressKit(mode="medium")
result = ck.compress(llm_response)
```

**Use Case 2: Log File Compression**
```bash
# Compress application logs while preserving key information
compresskit -f log -s application.log -o compressed.log
```

**Use Case 3: RAG Document Preprocessing**
```python
# Preprocess documents to reduce embedding costs
ck = CompressKit(mode="aggressive")
for doc in documents:
    compressed = ck.compress(doc["content"])
```

---

## 💡 Design Philosophy & Roadmap

### Design Philosophy

CompressKit follows the principle of **"Semantics First, Structure Second"**. During compression, it prioritizes preserving the integrity of core information, then considers document structure preservation. Through a multi-layer compression pipeline (whitespace → semantic → deduplication → truncation), it achieves progressive compression.

### Technology Choices

- **Pure Python Standard Library** — Ensures zero-dependency installation, lowering the barrier to entry
- **Jaccard Similarity** — Lightweight and efficient duplicate detection algorithm
- **Heuristic Token Estimation** — Works without tiktoken, auto-upgrades to precise counting when installed

### Roadmap

- [ ] Streaming compression support (large file processing)
- [ ] HTML format compression support
- [ ] MCP server mode
- [ ] Custom filler word dictionary support
- [ ] Compression preview and diff functionality

---

## 📦 Build & Deploy

```bash
# Install build tools
pip install build

# Build distribution packages
python -m build

# Install locally
pip install dist/compresskit-*.whl
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork this repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "feat: add your feature"`
4. Push the branch: `git push origin feature/your-feature`
5. Submit a Pull Request

Please follow Angular commit convention: `feat:` / `fix:` / `docs:` / `refactor:` / `test:`

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
