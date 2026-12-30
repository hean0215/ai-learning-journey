import os
import numpy as np
import onnxruntime as ort
import chromadb
from tokenizers import Tokenizer

MODEL_DIR = r"D:\A2\A4\python-learning\week5\models\bge-small-zh-v1.5"
CORPUS_DIR = r"D:\A2\A4\python-learning\week5\corpus"

tokenizer = Tokenizer.from_file(os.path.join(MODEL_DIR, "tokenizer.json"))
tokenizer.enable_truncation(max_length=512)
session = ort.InferenceSession(
    os.path.join(MODEL_DIR, "model_quantized.onnx"),
    providers=["CPUExecutionProvider"],
)


def embed(text):
    enc = tokenizer.encode(text)
    ids = np.array([enc.ids], dtype=np.int64)
    mask = np.array([enc.attention_mask], dtype=np.int64)
    feed = {
        "input_ids": ids,
        "attention_mask": mask,
        "token_type_ids": np.zeros_like(ids),
    }
    hidden = session.run(None, feed)[0]
    vec = hidden[0, 0, :]
    return vec / np.linalg.norm(vec)


def split_text(text, chunk_size, overlap):
    chunks = []
    start = 0
    step = chunk_size - overlap
    while start < len(text):
        chunks.append(text[start:start + chunk_size])
        if start + chunk_size >= len(text):
            break
        start += step
    return chunks


QUESTIONS = [
    ("出差住宿费怎么报销？", "入住水单"),
    ("会议室预订有什么要求？", "会议超过 2 小时"),
    ("电脑坏了怎么报修？", "IT 设备报修"),
    ("数据库怎么备份？", "每小时增量备份"),
    ("系统上线发布时间有什么要求？", "周二、周四 20:00"),
    ("报错说 DLL 缺失怎么解决？", "VC++ 2015-2022"),
    ("请假超过 3 天谁审批？", "超过 3 天还需"),
    ("忘了打卡怎么办？", "补卡申请"),
    ("公司 Wi-Fi 怎么连？", "Corp-Staff"),
    ("工单多久响应？", "4 小时内响应"),
    ("磁盘满了怎么处理？", "No space left on device"),
    ("企业邮箱怎么配置？", "imap.example-corp.com"),
]


def run_experiment(name, tag, docs, chunk_size=0, overlap=0):
    ids = []
    chunks = []
    metadatas = []
    for filename, text in docs:
        if chunk_size == 0:
            parts = [text]
        else:
            parts = split_text(text, chunk_size, overlap)
        for i, part in enumerate(parts):
            chunk_id = f"{filename}#{i}"
            ids.append(chunk_id)
            chunks.append(part)
            metadatas.append({"source": chunk_id})

    vectors = [embed(c).tolist() for c in chunks]
    client = chromadb.EphemeralClient()
    collection = client.create_collection(name=tag)
    collection.upsert(ids=ids, documents=chunks, embeddings=vectors, metadatas=metadatas)

    hit1 = 0
    hit3 = 0
    distance_sum = 0.0
    for question, keyword in QUESTIONS:
        result = collection.query(
            query_embeddings=[embed(question).tolist()],
            n_results=3,
        )
        top3 = result["documents"][0]
        distance_sum += result["distances"][0][0]
        if keyword in top3[0]:
            hit1 += 1
        if keyword in "\n".join(top3):
            hit3 += 1

    total = len(QUESTIONS)
    print(f"{name:<14} 块数 {len(chunks):>3} | top1 命中 {hit1}/{total} | top3 命中 {hit3}/{total} | 平均 top1 距离 {distance_sum / total:.4f}")


docs = []
for filename in sorted(os.listdir(CORPUS_DIR)):
    if not (filename.endswith(".md") or filename.endswith(".txt")):
        continue
    with open(os.path.join(CORPUS_DIR, filename), encoding="utf-8") as f:
        docs.append((filename, f.read().strip()))
print("读到文档数：", len(docs))

print("\n【实验一】50 份短语料（每份一个主题）")
run_experiment("整篇（基线）", "exp_short_whole", docs)
run_experiment("切 100/20", "exp_short_100_20", docs, 100, 20)
run_experiment("切 200/40", "exp_short_200_40", docs, 200, 40)

long_docs = []
cursor = 0
groups = [
    ("A_行政人事制度", 12),
    ("B_IT运维与支持", 12),
    ("C_办公系统与账号", 7),
    ("D_踩坑笔记", 9),
    ("E_其他制度与工具", 10),
]
for name, count in groups:
    parts = []
    for filename, text in docs[cursor:cursor + count]:
        parts.append(text)
    merged = "\n\n".join(parts)
    long_docs.append((name, merged))
    print("长文档", name, "字符数", len(merged))
    cursor += count

print("\n【实验二】合并成 5 份长文档（每份 2300-3800 字，超过 512 token）")
run_experiment("整篇（基线）", "exp_long_whole", long_docs)
run_experiment("切 150/0", "exp_long_150_0", long_docs, 150, 0)
run_experiment("切 150/30", "exp_long_150_30", long_docs, 150, 30)
run_experiment("切 200/40", "exp_long_200_40", long_docs, 200, 40)
run_experiment("切 500/100", "exp_long_500_100", long_docs, 500, 100)