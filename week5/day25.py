import os
import numpy as np
import onnxruntime as ort
import requests
import chromadb
from tokenizers import Tokenizer

MODEL_DIR = r"D:\A2\A4\python-learning\week5\models\bge-small-zh-v1.5"
CORPUS_DIR = r"D:\A2\A4\python-learning\week5\corpus"
DB_DIR = r"D:\A2\A4\python-learning\week5\chroma_db_day25"

API_KEY = os.environ.get("DEEPSEEK_API_KEY")
if not API_KEY:
    raise SystemExit("没读到 DEEPSEEK_API_KEY：完全关掉 Cursor 重开后再运行")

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


names = []
documents = []
for filename in sorted(os.listdir(CORPUS_DIR)):
    if not (filename.endswith(".md") or filename.endswith(".txt")):
        continue
    with open(os.path.join(CORPUS_DIR, filename), encoding="utf-8") as f:
        documents.append(f.read().strip())
    names.append(filename)

print("读到文档数：", len(documents))
vectors = [embed(doc).tolist() for doc in documents]
print("向量维度：", len(vectors[0]))

client = chromadb.PersistentClient(path=DB_DIR)
collection = client.get_or_create_collection(name="corpus_kb")
collection.upsert(
    ids=[name.split(".")[0] for name in names],
    documents=documents,
    embeddings=vectors,
    metadatas=[{"source": name} for name in names],
)
print("库内文档数：", collection.count())


def retrieve(question, k=3):
    result = collection.query(
        query_embeddings=[embed(question).tolist()],
        n_results=k,
    )
    hits = []
    for i in range(len(result["documents"][0])):
        hits.append({
            "source": result["metadatas"][0][i]["source"],
            "distance": result["distances"][0][i],
            "doc": result["documents"][0][i],
        })
    return hits


def ask(question):
    hits = retrieve(question)
    parts = []
    for i, hit in enumerate(hits, 1):
        parts.append(f"[{i}] 来源：{hit['source']}（距离 {hit['distance']:.4f}）\n{hit['doc']}")
    context = "\n\n".join(parts)
    messages = [
        {"role": "system", "content": "你是公司知识库问答助手。只根据【参考资料】回答，资料里没有的内容就回答“知识库中未收录”，不要编造；末尾用“来源：文件名”注明出处。"},
        {"role": "user", "content": f"【参考资料】\n{context}\n\n【问题】\n{question}"},
    ]
    response = requests.post(
        "https://api.deepseek.com/chat/completions",
        headers={"Authorization": "Bearer " + API_KEY, "Content-Type": "application/json"},
        json={"model": "deepseek-flash", "messages": messages, "reasoning_effort": "none", "temperature": 0.2},
        timeout=60,
    )
    response.raise_for_status()
    return hits, response.json()["choices"][0]["message"]["content"]


for question in ["出差住宿费怎么报销？", "公司有班车吗？"]:
    print("\n" + "=" * 30)
    print("问题：", question)
    hits, answer = ask(question)
    for hit in hits:
        print(f"  距离 {hit['distance']:.4f}  {hit['source']}")
    print("回答：\n" + answer)