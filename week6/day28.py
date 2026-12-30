import os
import numpy as np
import onnxruntime as ort
import requests
import chromadb
from tokenizers import Tokenizer

MODEL_DIR = r"D:\A2\A4\python-learning\week5\models\bge-small-zh-v1.5"
DB_DIR = r"D:\A2\A4\python-learning\week6\chroma_db_day27"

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


client = chromadb.PersistentClient(path=DB_DIR)
collection = client.get_or_create_collection(name="corpus_kb_cited")
if collection.count() == 0:
    raise SystemExit("知识库是空的：请先在 week6 目录运行 python day27.py 建库")


def retrieve(question, k=3):
    result = collection.query(
        query_embeddings=[embed(question).tolist()],
        n_results=k,
    )
    hits = []
    for i in range(len(result["documents"][0])):
        meta = result["metadatas"][0][i]
        hits.append({
            "chunk_id": meta["chunk_id"],
            "source": meta["source"],
            "distance": result["distances"][0][i],
            "doc": result["documents"][0][i],
        })
    return hits


def ask(question):
    hits = retrieve(question)
    parts = []
    for i, hit in enumerate(hits, 1):
        parts.append(
            f"[{i}] 编号：{hit['chunk_id']} | 来源：{hit['source']}\n{hit['doc']}"
        )
    context = "\n\n".join(parts)
    messages = [
        {"role": "system", "content": "你是公司知识库问答助手。只根据【参考资料】回答，资料里没有的内容就回答“知识库中未收录”，不要编造。回答里的每个结论后面用 [编号] 注明出自哪条资料，只能使用资料里出现的 [1]、[2]、[3]，不要自己编编号。"},
        {"role": "user", "content": f"【参考资料】\n{context}\n\n【问题】\n{question}"},
    ]
    response = requests.post(
        "https://api.deepseek.com/chat/completions",
        headers={"Authorization": "Bearer " + API_KEY, "Content-Type": "application/json"},
        json={"model": "deepseek-flash", "messages": messages, "reasoning_effort": "none", "temperature": 0.2},
        timeout=60,
    )
    response.raise_for_status()
    answer = response.json()["choices"][0]["message"]["content"]
    return hits, answer


def build_citations(hits, answer):
    lines = []
    for i, hit in enumerate(hits, 1):
        if f"[{i}]" in answer:
            preview = hit["doc"][:60].replace("\n", " ")
            lines.append(f"[{i}] {hit['chunk_id']}（{hit['source']}）| {preview}…")
    return "\n".join(lines)


def main():
    print("知识库问答已启动（输入 q 退出）")
    while True:
        try:
            question = input("\n你问：").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n已退出。")
            break

        if question.lower() in ["q", "quit", "exit"]:
            print("再见。")
            break
        if not question:
            print("请输入问题（输入 q 退出）。")
            continue

        try:
            hits, answer = ask(question)
        except requests.exceptions.HTTPError as e:
            status = e.response.status_code
            if status == 401:
                print("API Key 无效（401），请检查 DEEPSEEK_API_KEY。")
            elif status == 402:
                print("账户余额不足（402），请充值后再试。")
            elif status == 429:
                print("请求太快被限流（429），等几十秒再试。")
            else:
                print(f"请求失败（HTTP {status}），请稍后再试。")
            continue
        except requests.exceptions.Timeout:
            print("请求超时了，请稍后再试。")
            continue
        except requests.exceptions.ConnectionError:
            print("连不上 DeepSeek，请检查网络后再试。")
            continue
        except requests.exceptions.RequestException as e:
            print("请求失败：", e)
            continue
        except Exception as e:
            print("出错了：", e)
            continue

        print("\n" + "=" * 30)
        print("问题：", question)
        print("回答：\n" + answer)
        citations = build_citations(hits, answer)
        print("引用来源：\n" + (citations if citations else "无（知识库中未收录）"))

    print("程序结束。")


main()