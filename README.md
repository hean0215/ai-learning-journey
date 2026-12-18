# ai-learning-journey

AI 应用工程师的学习代码仓库。记录了从 Python 语法起步，到能独立调用大模型 API、写出可运行小工具的完整过程。

> 学习主线：能跑通 → 能讲清每一行 → 能写进简历。
> 所有 API 调用基于 `requests` 手写，不依赖 LangChain，便于讲清底层原理。

## 项目概览

| 阶段 | 项目 | 核心能力 | 入口脚本 |
|------|------|----------|----------|
| Week 1 | 词频统计 | 文件读写、字符串处理、字典计数、排序 | `week1/day5.py` |
| Week 2 | 天气查询 | HTTP 请求、JSON 解析、异常处理、循环输入 | `week2/day10.py` |
| Week 3 | 命令行多轮对话机器人 | 大模型 API、多轮对话、流式输出、历史持久化、token 统计 | `week3/day16.py` |

## 项目详情

### 1. 词频统计（Week 1）

读取文本文件，统计每个词出现次数，把出现频率最高的 5 个词写入 `result.txt`。

- 知识点：`open()` 文件读写、`.split()` 分词、字典计数、`sort(reverse=True)` 排序、切片取前 5
- 运行：`python week1/day5.py`（依赖同目录 `text1.txt` 等输入文件）

### 2. 天气查询（Week 2）

输入城市名，调用 Open-Meteo 免费接口（无需 key）：先查城市经纬度，再查当前天气，生成 `weather_report.txt`。支持循环输入、`q` 退出、城市不存在和请求失败时不崩溃。

- 知识点：`requests.get()` + `params` 查询参数、`response.json()`、嵌套 JSON 取值、`try/except` 异常处理、`while` 循环、`continue` 提前跳走
- 接口：`geocoding-api.open-meteo.com`（地理编码）、`api.open-meteo.com`（天气）
- 运行：`python week2/day10.py`

### 3. 命令行多轮对话机器人（Week 3）

调用 DeepSeek 大模型 API 的整合版，四个特性一次具备：

1. **多轮对话**：用 `messages` 列表保存全部历史，每轮把 user 提问和 assistant 回复都存入，每次请求全量发送——所谓"记忆"由客户端维护（API 本身无状态）。
2. **流式输出**：`stream=True` + SSE 逐块返回，逐字打印，体验接近 ChatGPT。
3. **历史持久化**：`chat_history.json` 存读对话历史，关掉程序再开接着聊。
4. **token 统计与异常兜底**：每轮打印输入/输出 token 消耗；401/402/429 等异常分层处理，失败时撤回提问不污染历史。

- 知识点：`requests.post()` + `headers` 鉴权、`json=` 请求体、三种 role（system/user/assistant）、SSE 解析、`json.dump/load`、环境变量读取密钥
- 运行：见下方"快速开始"

## 快速开始

### 环境要求

- Windows + Python 3.10 或以上
- 一个 DeepSeek 账号（[platform.deepseek.com](https://platform.deepseek.com)），账户有余额

### 1. 安装依赖

```bash
cd D:\A2\A4\python-learning
python -m venv week3\venv
week3\venv\Scripts\activate.bat
python -m pip install -r week2\requirements.txt
```

依赖只有 `requests`（及其传递依赖），`json` / `os` 是 Python 标准库，无需安装。

### 2. 配置 API Key

密钥不写进代码，用环境变量提供：

```bash
setx DEEPSEEK_API_KEY "你的key"
```

设置后**必须关掉终端重开**（`setx` 写入系统，但已打开的进程读不到新变量）。可用 `echo %DEEPSEEK_API_KEY%`（cmd）或 `$env:DEEPSEEK_API_KEY`（PowerShell）验证能否读到。

### 3. 运行对话机器人

```bash
cd week3
python day16.py
```

输入问题开始聊天，字会逐字蹦出，末尾打印本轮 token 消耗；输入 `q` 退出并保存历史；下次运行自动加载上次历史。

## 使用示例

```text
你：我叫小明
助手：你好小明，有什么可以帮你的？
[token: 输入 28 / 输出 236 / 共 264]

你：我叫什么名字？
助手：你叫小明。

你：q
再见，历史已保存
```

## 目录结构

```text
python-learning/
├── .gitignore              # 忽略 venv、历史文件、生成的报告
├── week1/                  # Python 基础：词频统计
├── week2/                  # requests + API 基础：天气查询
│   ├── day10.py            # 天气查询入口（循环版）
│   ├── requirements.txt    # 依赖清单
│   └── day9_weather.py     # 天气查询单轮版
├── week3/                  # 大模型 API：对话机器人
│   ├── day11.py            # 第一次对话、token 账单
│   ├── day12.py            # system/user role 实验
│   ├── day13.py            # 多轮对话雏形
│   ├── day14.py            # temperature 与流式输出
│   ├── day15.py            # 历史持久化
│   └── day16.py            # 整合版入口（推荐运行）
```

## 技术要点

- **API 调用四步**：构造请求 → 发送请求 → 判断状态（`raise_for_status()`）→ 解析 JSON（`.json()`）
- **GET vs POST**：拿数据用 GET（参数走 `params`），交数据用 POST（数据走 `json=` 请求体）
- **多轮对话的本质**：API 无状态，模型不记上文；"记忆"靠客户端每次把完整 `messages` 重发，所以越聊越贵
- **流式输出**：服务器以 SSE 逐块返回，增量内容在 `choices[0].delta.content`；配合 `stream_options={"include_usage": True}` 在最后一块读 token 统计
- **temperature 在思考模式下不生效**：`deepseek-flash` 默认思考模式，实验时需加 `reasoning_effort: none`
- **密钥安全**：明文 Key 不进代码、不进仓库，用环境变量 + `.gitignore` 双重保护

## 安全说明

本项目**不包含任何明文 API Key**。所有密钥通过环境变量 `DEEPSEEK_API_KEY` 提供。如果你在别处泄露过 Key，请到 DeepSeek 平台作废并重建。

## 后续计划

- Week 5-6：RAG 知识库问答（ChromaDB + DeepSeek，答案带出处）
- Week 7：智能日志分析助手（规则粗筛 + LLM 归因 + Markdown 日报）
