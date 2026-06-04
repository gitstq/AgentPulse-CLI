<div align="center">

# 🦞 AgentPulse-CLI

**Lightweight Terminal AI Coding Agent Session Intelligent Monitoring & Pulse Analysis Engine**

**轻量级终端AI Coding Agent会话智能监控与脉冲分析引擎**

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-success.svg)]()
[![Cross-Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)]()
[![22 Agent Types](https://img.shields.io/badge/Agents-22%20Types-orange.svg)]()

[English](#english) · [简体中文](#简体中文) · [繁體中文](#繁體中文)

</div>

---

## 简体中文

### 🎉 项目介绍

**AgentPulse-CLI** 是一款轻量级终端AI Coding Agent会话智能监控与脉冲分析引擎。在AI Coding Agent（如Claude Code、Cursor、GitHub Copilot、Aider等）日益普及的今天，开发者经常同时运行多个Agent，但缺乏统一的监控手段来了解各Agent的运行状态、资源消耗和成本开销。

AgentPulse-CLI 正是为了解决这一痛点而生——**零外部依赖**，一条命令即可实时监控所有AI Coding Agent的运行状态，包括进程状态、内存占用、Token消耗估算、成本追踪、开放端口检测、子进程管理等。

**灵感来源**：GitHub Trending热门项目 [abtop](https://github.com/graykode/abtop)（AI Coding Agent监控面板），我们参考其产品理念，进行了完全独立自研开发，并实现了多项差异化功能增强。

### ✨ 核心特性

- 🤖 **22种Agent类型支持** — 覆盖Claude Code、Cursor、GitHub Copilot、Aider、Cline、Roo Code、Windsurf、Trae、Codex CLI等主流AI Coding Agent
- 📊 **实时TUI仪表盘** — 6种精美主题（Default、Catppuccin、Gruvbox、Tokyo Night、Dracula、Nord），实时刷新
- 💰 **Token消耗与成本追踪** — 自动估算各Agent的Token使用量和API调用成本
- 🔔 **智能告警引擎** — 7种内置告警规则（高内存、高CPU、端口过多、子进程过多、长时间运行、高成本），支持自定义规则
- 📤 **多格式导出** — 支持JSON、CSV、Markdown三种格式导出监控数据
- 🖥️ **跨平台支持** — Windows、macOS、Linux全平台兼容
- 📦 **零外部依赖** — 纯Python标准库实现，无需安装任何第三方包
- ⚡ **进程深度检测** — 自动识别Agent进程状态（运行中/空闲/阻塞/已完成）、工作目录、子进程、开放端口、文件描述符

### 🚀 快速开始

**环境要求：**
- Python 3.8 或更高版本
- 无需安装任何第三方依赖

**安装方式：**

```bash
# 方式一：直接下载运行（推荐）
git clone https://github.com/gitstq/AgentPulse-CLI.git
cd AgentPulse-CLI
python agentpulse.py scan

# 方式二：pip安装
pip install .
agentpulse scan
```

**核心命令：**

```bash
# 扫描当前运行的AI Coding Agent
agentpulse scan

# 详细模式扫描（显示工作目录、端口等）
agentpulse scan -v

# 启动TUI实时监控仪表盘
agentpulse monitor

# 使用Dracula主题启动监控
agentpulse monitor --theme dracula

# 自定义刷新间隔（3秒）
agentpulse monitor --refresh 3

# 导出监控数据为JSON
agentpulse export -f json

# 导出为所有格式
agentpulse export -f all

# 查看所有支持的Agent类型
agentpulse list

# 查看告警信息
agentpulse alerts

# 查看可用主题
agentpulse themes

# 查看版本信息
agentpulse version
```

### 📖 详细使用指南

#### TUI仪表盘操作

启动 `agentpulse monitor` 后，可以使用以下快捷键：

| 快捷键 | 功能 |
|--------|------|
| `↑` / `k` | 向上导航 |
| `↓` / `j` | 向下导航 |
| `Enter` | 查看/隐藏Agent详细信息 |
| `t` | 切换主题 |
| `e` | 导出当前快照 |
| `r` | 手动刷新 |
| `q` | 退出 |

#### 告警规则配置

AgentPulse-CLI内置7种告警规则：

| 规则名称 | 级别 | 默认阈值 |
|----------|------|----------|
| High Memory Usage | ⚠️ Warning | > 2048 MB |
| Critical Memory Usage | 🔴 Critical | > 4096 MB |
| High CPU Usage | ⚠️ Warning | > 90% |
| Excessive Open Ports | ⚠️ Warning | > 10 个 |
| Excessive Child Processes | ⚠️ Warning | > 20 个 |
| Long Runtime | ℹ️ Info | > 1 小时 |
| High Estimated Cost | ⚠️ Warning | > $1.00 |

#### 导出数据格式

```bash
# JSON格式（结构化数据，适合程序处理）
agentpulse export -f json -o ./reports

# CSV格式（表格数据，适合Excel分析）
agentpulse export -f csv -o ./reports

# Markdown格式（报告文档，适合分享）
agentpulse export -f markdown -o ./reports

# 同时导出所有格式
agentpulse export -f all -o ./reports
```

### 💡 设计思路与迭代规划

**设计理念：**
- **零依赖哲学** — 纯Python标准库实现，确保在任何Python环境下都能直接运行，无需担心依赖冲突
- **只读监控** — 所有监控操作均为只读，不会对Agent进程产生任何干扰
- **智能识别** — 通过进程名、命令行参数等多维度特征智能识别Agent类型，而非依赖特定API

**技术选型原因：**
- Python标准库：最大化兼容性，零安装成本
- ANSI转义码：原生终端渲染，无需curses等第三方TUI库
- /proc文件系统（Linux）：直接读取内核进程信息，性能最优

**后续迭代计划：**
- [ ] 历史趋势图表（基于终端字符绘图）
- [ ] 配置文件支持（YAML/TOML告警规则自定义）
- [ ] Agent间通信检测
- [ ] tmux集成（自动跳转到Agent所在窗格）
- [ ] WebSocket远程监控
- [ ] 插件系统（自定义Agent检测器）

### 📦 打包与部署指南

本项目为**工具库/CLI工具类项目**，无需打包为可执行文件，直接通过pip安装或源码运行即可。

```bash
# 开发模式安装
pip install -e .

# 构建分发包
pip install build
python -m build

# 安装分发包
pip install dist/agentpulse_cli-1.0.0-py3-none-any.whl
```

**兼容环境：**
- Python 3.8+
- Linux（完整功能支持，基于/proc文件系统）
- macOS（通过ps/lsof命令实现）
- Windows（通过tasklist命令实现，功能略有精简）

### 🤝 贡献指南

欢迎贡献代码！请遵循以下规范：

1. Fork本仓库
2. 创建特性分支：`git checkout -b feat/my-feature`
3. 提交代码：`git commit -m 'feat: add my feature'`
4. 推送分支：`git push origin feat/my-feature`
5. 提交Pull Request

提交规范遵循Angular Convention：
- `feat:` 新增功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具链

详见 [CONTRIBUTING.md](CONTRIBUTING.md)

### 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

## 繁體中文

### 🎉 專案介紹

**AgentPulse-CLI** 是一款輕量級終端AI Coding Agent會話智慧監控與脈衝分析引擎。在AI Coding Agent（如Claude Code、Cursor、GitHub Copilot、Aider等）日益普及的今天，開發者經常同時運行多個Agent，但缺乏統一的監控手段來了解各Agent的運行狀態、資源消耗和成本開銷。

AgentPulse-CLI 正是為了解決這一痛點而生——**零外部依賴**，一條命令即可即時監控所有AI Coding Agent的運行狀態，包括進程狀態、記憶體佔用、Token消耗估算、成本追蹤、開放端口檢測、子進程管理等。

**靈感來源**：GitHub Trending熱門專案 [abtop](https://github.com/graykode/abtop)（AI Coding Agent監控面板），我們參考其產品理念，進行了完全獨立自研開發，並實現了多項差異化功能增強。

### ✨ 核心特性

- 🤖 **22種Agent類型支援** — 覆蓋Claude Code、Cursor、GitHub Copilot、Aider、Cline、Roo Code、Windsurf、Trae、Codex CLI等主流AI Coding Agent
- 📊 **即時TUI儀表盤** — 6種精美主題（Default、Catppuccin、Gruvbox、Tokyo Night、Dracula、Nord），即時刷新
- 💰 **Token消耗與成本追蹤** — 自動估算各Agent的Token使用量和API呼叫成本
- 🔔 **智慧告警引擎** — 7種內建告警規則（高記憶體、高CPU、端口過多、子進程過多、長時間運行、高成本），支援自訂規則
- 📤 **多格式匯出** — 支援JSON、CSV、Markdown三種格式匯出監控資料
- 🖥️ **跨平台支援** — Windows、macOS、Linux全平台相容
- 📦 **零外部依賴** — 純Python標準庫實現，無需安裝任何第三方套件
- ⚡ **進程深度檢測** — 自動識別Agent進程狀態（運行中/閒置/阻塞/已完成）、工作目錄、子進程、開放端口、檔案描述符

### 🚀 快速開始

**環境要求：**
- Python 3.8 或更高版本
- 無需安裝任何第三方依賴

**安裝方式：**

```bash
# 方式一：直接下載運行（推薦）
git clone https://github.com/gitstq/AgentPulse-CLI.git
cd AgentPulse-CLI
python agentpulse.py scan

# 方式二：pip安裝
pip install .
agentpulse scan
```

**核心命令：**

```bash
# 掃描當前運行的AI Coding Agent
agentpulse scan

# 詳細模式掃描（顯示工作目錄、端口等）
agentpulse scan -v

# 啟動TUI即時監控儀表盤
agentpulse monitor

# 使用Dracula主題啟動監控
agentpulse monitor --theme dracula

# 自訂刷新間隔（3秒）
agentpulse monitor --refresh 3

# 匯出監控資料為JSON
agentpulse export -f json

# 匯出為所有格式
agentpulse export -f all

# 查看所有支援的Agent類型
agentpulse list

# 查看告警資訊
agentpulse alerts

# 查看可用主題
agentpulse themes

# 查看版本資訊
agentpulse version
```

### 📖 詳細使用指南

#### TUI儀表盤操作

啟動 `agentpulse monitor` 後，可以使用以下快捷鍵：

| 快捷鍵 | 功能 |
|--------|------|
| `↑` / `k` | 向上導航 |
| `↓` / `j` | 向下導航 |
| `Enter` | 查看/隱藏Agent詳細資訊 |
| `t` | 切換主題 |
| `e` | 匯出當前快照 |
| `r` | 手動刷新 |
| `q` | 退出 |

#### 告警規則配置

AgentPulse-CLI內建7種告警規則：

| 規則名稱 | 級別 | 預設閾值 |
|----------|------|----------|
| High Memory Usage | ⚠️ Warning | > 2048 MB |
| Critical Memory Usage | 🔴 Critical | > 4096 MB |
| High CPU Usage | ⚠️ Warning | > 90% |
| Excessive Open Ports | ⚠️ Warning | > 10 個 |
| Excessive Child Processes | ⚠️ Warning | > 20 個 |
| Long Runtime | ℹ️ Info | > 1 小時 |
| High Estimated Cost | ⚠️ Warning | > $1.00 |

### 💡 設計思路與迭代規劃

**設計理念：**
- **零依賴哲學** — 純Python標準庫實現，確保在任何Python環境下都能直接運行
- **唯讀監控** — 所有監控操作均為唯讀，不會對Agent進程產生任何干擾
- **智慧識別** — 通過進程名、命令列參數等多維度特徵智慧識別Agent類型

**後續迭代計畫：**
- [ ] 歷史趨勢圖表
- [ ] 配置檔案支援（YAML/TOML告警規則自訂）
- [ ] Agent間通訊檢測
- [ ] tmux整合
- [ ] WebSocket遠端監控
- [ ] 外掛系統

### 📦 打包與部署指南

```bash
# 開發模式安裝
pip install -e .

# 建構分發套件
pip install build
python -m build
```

**相容環境：** Python 3.8+ | Linux（完整支援） | macOS | Windows

### 🤝 貢獻指南

歡迎貢獻程式碼！請遵循Angular提交規範。詳見 [CONTRIBUTING.md](CONTRIBUTING.md)

### 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

## English

### 🎉 Introduction

**AgentPulse-CLI** is a lightweight terminal-based AI Coding Agent session intelligent monitoring and pulse analysis engine. As AI Coding Agents (like Claude Code, Cursor, GitHub Copilot, Aider, etc.) become increasingly popular, developers often run multiple agents simultaneously but lack a unified monitoring solution to track their status, resource consumption, and cost overhead.

AgentPulse-CLI was born to solve this exact pain point — **zero external dependencies**, a single command to monitor all AI Coding Agents in real-time, including process status, memory usage, token consumption estimation, cost tracking, open port detection, child process management, and more.

**Inspiration**: The trending GitHub project [abtop](https://github.com/graykode/abtop) (AI Coding Agent monitoring panel). We referenced its product concept and built a completely independent implementation with significant feature enhancements.

### ✨ Core Features

- 🤖 **22 Agent Types Supported** — Covers Claude Code, Cursor, GitHub Copilot, Aider, Cline, Roo Code, Windsurf, Trae, Codex CLI, and more
- 📊 **Real-time TUI Dashboard** — 6 beautiful themes (Default, Catppuccin,Gruvbox, Tokyo Night, Dracula, Nord) with live refresh
- 💰 **Token & Cost Tracking** — Automatically estimates token usage and API call costs per agent
- 🔔 **Smart Alert Engine** — 7 built-in alert rules (high memory, high CPU, excessive ports, excessive children, long runtime, high cost) with custom rule support
- 📤 **Multi-format Export** — JSON, CSV, and Markdown export formats
- 🖥️ **Cross-Platform** — Windows, macOS, and Linux support
- 📦 **Zero Dependencies** — Pure Python standard library, no third-party packages needed
- ⚡ **Deep Process Inspection** — Auto-detects agent status (running/idle/blocked/completed), working directory, child processes, open ports, file descriptors

### 🚀 Quick Start

**Requirements:**
- Python 3.8+
- No third-party dependencies needed

**Installation:**

```bash
# Option 1: Clone and run (recommended)
git clone https://github.com/gitstq/AgentPulse-CLI.git
cd AgentPulse-CLI
python agentpulse.py scan

# Option 2: pip install
pip install .
agentpulse scan
```

**Core Commands:**

```bash
# Scan for active AI coding agents
agentpulse scan

# Verbose scan (show working dir, ports, etc.)
agentpulse scan -v

# Launch TUI monitoring dashboard
agentpulse monitor

# Monitor with Dracula theme
agentpulse monitor --theme dracula

# Custom refresh interval (3 seconds)
agentpulse monitor --refresh 3

# Export data as JSON
agentpulse export -f json

# Export in all formats
agentpulse export -f all

# List all supported agent types
agentpulse list

# Show alerts
agentpulse alerts

# List available themes
agentpulse themes

# Show version info
agentpulse version
```

### 📖 Detailed Usage Guide

#### TUI Dashboard Controls

| Key | Action |
|-----|--------|
| `↑` / `k` | Navigate up |
| `↓` / `j` | Navigate down |
| `Enter` | Toggle agent detail view |
| `t` | Cycle themes |
| `e` | Export current snapshot |
| `r` | Manual refresh |
| `q` | Quit |

#### Built-in Alert Rules

| Rule Name | Level | Default Threshold |
|-----------|-------|-------------------|
| High Memory Usage | ⚠️ Warning | > 2048 MB |
| Critical Memory Usage | 🔴 Critical | > 4096 MB |
| High CPU Usage | ⚠️ Warning | > 90% |
| Excessive Open Ports | ⚠️ Warning | > 10 ports |
| Excessive Child Processes | ⚠️ Warning | > 20 processes |
| Long Runtime | ℹ️ Info | > 1 hour |
| High Estimated Cost | ⚠️ Warning | > $1.00 |

#### Export Formats

```bash
# JSON (structured data for programmatic use)
agentpulse export -f json -o ./reports

# CSV (tabular data for spreadsheet analysis)
agentpulse export -f csv -o ./reports

# Markdown (report format for sharing)
agentpulse export -f markdown -o ./reports

# All formats at once
agentpulse export -f all -o ./reports
```

### 💡 Design Philosophy & Roadmap

**Design Principles:**
- **Zero Dependency Philosophy** — Pure Python standard library ensures it runs in any Python environment without dependency conflicts
- **Read-Only Monitoring** — All monitoring operations are non-intrusive, never interfering with agent processes
- **Smart Identification** — Multi-dimensional feature matching (process name, CLI args) for accurate agent type detection

**Why These Tech Choices:**
- Python stdlib: Maximum compatibility, zero install cost
- ANSI escape codes: Native terminal rendering without third-party TUI libraries
- /proc filesystem (Linux): Direct kernel process info access for optimal performance

**Roadmap:**
- [ ] Historical trend charts (terminal character-based plotting)
- [ ] Config file support (YAML/TOML custom alert rules)
- [ ] Inter-agent communication detection
- [ ] tmux integration (auto-jump to agent pane)
- [ ] WebSocket remote monitoring
- [ ] Plugin system (custom agent detectors)

### 📦 Installation & Deployment

This is a CLI tool/library — install via pip or run from source:

```bash
# Development install
pip install -e .

# Build distribution
pip install build
python -m build

# Install wheel
pip install dist/agentpulse_cli-1.0.0-py3-none-any.whl
```

**Compatible Environments:**
- Python 3.8+
- Linux (full feature support via /proc)
- macOS (via ps/lsof commands)
- Windows (via tasklist, slightly reduced feature set)

### 🤝 Contributing

Contributions are welcome! Please follow these conventions:

1. Fork this repository
2. Create a feature branch: `git checkout -b feat/my-feature`
3. Commit: `git commit -m 'feat: add my feature'`
4. Push: `git push origin feat/my-feature`
5. Submit a Pull Request

Commit convention follows Angular Convention:
- `feat:` new feature
- `fix:` bug fix
- `docs:` documentation
- `refactor:` code refactoring
- `test:` testing
- `chore:` build/tooling

See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

### 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<div align="center">

**Built with 🦞 by AgentPulse Team**

</div>
