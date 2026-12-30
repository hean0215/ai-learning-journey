# 项目一：公司制度知识库问答（RAG 最小可用版）

> 用 `requests` 手写全链路，不依赖 LangChain：中文向量化 → ChromaDB 检索 top3 → 拼 prompt → DeepSeek 生成 → 代码核对引用出处。

## 项目解决什么问题

公司制度、IT 运维手册分散在几十份文档里，新人问「出差住宿标准」「电脑坏了怎么报修」，翻文档又慢又容易看漏；直接问大模型，它不知道公司内部规定，还容易编。

这个项目把 50 份制度文档切块存入向量库，提问时先检索最相关的 3 段，拼进 prompt 让 DeepSeek 只根据资料回答，并给出可核对的原文出处；资料里没有的，回答「知识库中未收录」。

## 效果

![问答效果：回答带引用来源](images/image.png)

- 问「出差住宿费怎么报销？」→ 回答给出 500 / 350 / 250 元分档标准，结论后带 `[1]`；引用来源定位到 `01_差旅住宿报销#01` 及原文片段。
- 问「公司有班车吗？」→ 回答「知识库中未收录」，引用来源为空（不硬凑出处）。

## 架构

```mermaid
flowchart LR
    subgraph BUILD["离线建库：day27.py（跑一次）"]
        C["week5/corpus 50 份制度文档"] --> SP["切分 200 字 / 重叠 40 字<br>得到 110 块"]
        SP --> E1["embed 向量化<br>bge-small-zh-v1.5，512 维"]
        E1 --> DB[("ChromaDB<br>chroma_db_day27")]
    end

    Q["用户问题"] --> E2["embed 向量化"]
    E2 --> R["检索 top3（按距离升序）"]
    DB --> R
    R --> P["拼 prompt：编号 + chunk_id + 来源 + 原文"]
    P --> LLM["DeepSeek deepseek-flash<br>system 约束：只根据资料回答"]
    LLM --> ANS["回答：结论后标编号"]
    ANS --> CITE["代码核对编号是否出现<br>生成引用来源清单"]
```

**五步分工**：切分、向量化入库、检索、拼 prompt 由本地程序（含本地 embedding 模型）完成；只有「生成回答」调用 DeepSeek。

## 技术栈

| 环节 | 选型 | 说明 |
| --- | --- | --- |
| 向量模型 | bge-small-zh-v1.5（ONNX 量化，23 MB） | 中文，512 维，本地 CPU 推理，无需 Key |
| 向量库 | ChromaDB 1.5.9（PersistentClient） | 本地持久化，默认平方 L2 距离，越小越像 |
| 大模型 | DeepSeek `deepseek-flash` | `reasoning_effort: none`、`temperature: 0.2` |
| 切分 | 200 字 / 重叠 40 字 | 长文档不切会被 512 token 截断，见下方评测 |
| 交互 | `while True` + `input()` | `q` 退出、空输入跳过、分层异常兜底 |

## 切分策略评测

**设置**：50 份模拟制度文档（一份一主题，235~540 字），12 道题 + 每题一个答案关键词；同一模型、同一流程，只改切分参数；指标为 top1 命中（第 1 名块含关键词）与 top3 命中（前 3 名任一含关键词）。

### 实验一：50 份短文档

| 策略 | 块数 | top1 命中 | top3 命中 | 平均 top1 距离 |
| --- | ---: | ---: | ---: | ---: |
| 整篇（基线） | 50 | 11/12 | 12/12 | 0.5652 |
| 100/20 | 209 | 8/12 | 9/12 | 0.5369 |
| **200/40** | **110** | **11/12** | **12/12** | 0.5548 |

### 实验二：合并成 5 份长文档（2300~3800 字，超过 512 token）

| 策略 | 块数 | top1 命中 | top3 命中 | 平均 top1 距离 |
| --- | ---: | ---: | ---: | ---: |
| 整篇（基线） | 5 | 5/12 | 9/12 | 0.8833 |
| 150/0 | 110 | 7/12 | 9/12 | 0.6072 |
| 150/30 | 136 | 9/12 | 11/12 | 0.5910 |
| **200/40** | **102** | **9/12** | **12/12** | 0.6194 |
| 500/100 | 42 | 10/12 | 11/12 | 0.6849 |

**结论**：

1. 短文档整篇即可；长文档不切会被 512 token 截断，top1 从 9/12 掉到 5/12，必须切。
2. 切 200/40 后长文档 top3 12/12 全中，最终选用该参数（50 份语料 → 110 块）。
3. 同样切 150 字，加 30 字重叠让 top1 从 7/12 升到 9/12、top3 从 9/12 升到 11/12。
4. 切太碎（100/20）命中反而下降，平均距离却最小——说明不能只看距离，要看命中率。

## 运行方法

### 0. 环境要求

Windows + Python 3.14；终端用 PowerShell 或 cmd。下面命令都在仓库根目录 `D:\A2\A4\python-learning` 下执行（第 4、5 步在 `week6`）。

### 1. 安装依赖（已装可跳过）

```powershell
cd D:\A2\A4\python-learning
python -m venv week3\venv
week3\venv\Scripts\activate.bat
python -m pip install requests "chromadb==1.5.9" numpy onnxruntime "tokenizers<1"
```

> `tokenizers` 必须 `<1`：chromadb 1.5.9 仍调用 `enable_truncation`，tokenizers 1.0 已删除该方法，装了会报 `AttributeError`。

### 2. 下载中文向量模型（约 24 MB，只需一次）

```powershell
mkdir week5\models\bge-small-zh-v1.5
cd week5\models\bge-small-zh-v1.5
curl.exe -L -C - --retry 10 --retry-delay 3 -o tokenizer.json https://hf-mirror.com/Xenova/bge-small-zh-v1.5/resolve/main/tokenizer.json
curl.exe -L -C - --retry 10 --retry-delay 3 -o model_quantized.onnx https://hf-mirror.com/Xenova/bge-small-zh-v1.5/resolve/main/onnx/model_quantized.onnx
```

（模型文件已加入 `.gitignore`，不进仓库；语料是模拟文档，随仓库提供。）

### 3. 配置 DeepSeek Key

```powershell
setx DEEPSEEK_API_KEY "你的key"
```

设置后**关掉终端重开**（`setx` 写入用户环境变量，已打开的进程读不到）。

### 4. 建库（首次或语料变更后，约 1 分钟）

```powershell
cd D:\A2\A4\python-learning\week6
python day27.py
```

把 50 份语料切成 110 块 → 向量化 → 写入 `chroma_db_day27`，并自动跑 2 个示例问题（会调用 2 次 DeepSeek）。预期看到 `读到块数： 110`、`向量维度： 512`、`库内块数： 110`。`upsert` 幂等，重跑不会增加数据。

### 5. 启动问答

```powershell
python day28.py
```

```text
知识库问答已启动（输入 q 退出）

你问：出差住宿费怎么报销？
...
引用来源：
[1] 01_差旅住宿报销#01（01_差旅住宿报销.md）| ...
```

输入 `q` 退出；网络异常、Key 无效（401）、余额不足（402）、限流（429）只提示不崩溃。

## 目录结构

```text
week5/
├── corpus/                   # 50 份模拟制度/运维文档（公开语料）
├── models/bge-small-zh-v1.5/ # 本地 embedding 模型（不入库，按运行方法第 2 步下载）
├── day25.py                  # RAG 最小版本：手动传向量
└── chroma_db_day25/          # day25 的库（可删）
week6/
├── day26.py                  # 切分实验（12 题评测集）
├── 切分实验记录.md            # 上方评测表的原始记录
├── day27.py                  # 建库 + 引用溯源
├── day28.py                  # 命令行交互 + 异常兜底（推荐入口）
├── chroma_db_day27/          # 110 块的向量库（不入库，按第 4 步重建）
└── README.md
```

## 关键实现

- **引用编号三站**：入库发 `chunk_id`（`文件名#块号`，存 `ids` 与 `metadatas`）→ 拼 prompt 时按本次检索排名标 `[1] [2] [3]` → 代码检查 `f"[{i}]" in answer` 才输出引用；`[i]` 是临时排名，`chunk_id` 是库内固定编号。
- **防编造**：`system` 规定「只根据【参考资料】回答，没有就回答知识库中未收录，不要自编编号」；未收录时引用为空。
- **手动向量化**：`tokenizer.encode` → 三张表（`input_ids` / `attention_mask` / `token_type_ids`）→ `onnxruntime` 推理取 CLS 位置 `[0, 0, :]` → L2 归一化得 512 维单位向量；传给 Chroma 用 `.tolist()`，存用 `embeddings=`、查用 `query_embeddings=`。
- **距离与余弦**：归一化向量下，Chroma 的平方 L2 距离 `d` 满足 `cos = 1 − d / 2`（如 d=0.377 → cos≈0.81）。
- **异常兜底**：`HTTPError`（401/402/429）→ `Timeout` → `ConnectionError` → `RequestException` → `Exception`，子类在前；`input()` 外包 `KeyboardInterrupt` / `EOFError`（属 `BaseException`，`except Exception` 抓不到）。

## 已知限制

- 语料是模拟制度文档（50 份），非真实公司资料；换真实语料需重新运行 `day27.py` 建库。
- 单轮问答：每问独立检索，不携带多轮上下文。
- 引用清单由代码核对 `[i]` 生成，但回答正文不保证剔除模型偶发的假编号。
- 仅 CLI 单机版，无权限控制、无 Web 接口；模型与向量库不在仓库内，需按运行方法自行生成。

## 后续计划

- 给问答加 FastAPI 接口 / 简单网页界面；
- 引入中文 reranker 提升 top1；
- 语料增量更新（新增文档只 `upsert` 新块）；
- 项目二：智能日志分析助手。