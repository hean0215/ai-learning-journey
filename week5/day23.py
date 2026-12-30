import os

import chromadb
import requests
#三件工具：读环境变量、向量库、发 HTTP 请求
handbook = """请假制度：请假需提前在 OA 系统提交申请。3 天及以内的请假由部门经理审批；超过 3 天的还需总监审批。

会议室预订：在 OA 日历中预订会议室。会议超过 2 小时须填写会议主题和参会人数。

电脑报修：电脑出现故障时，在 IT 服务台提交工单，注明资产编号和问题描述；紧急情况请拨打 8001。

差旅报销：一线城市酒店住宿每晚报销 450 元，其他城市每晚报销 350 元，需提供发票。

数据备份：重要项目文件须每日备份到公司共享盘，每周五做一次完整归档。"""#一篇中文《员工手册》，5 条制度之间用空行隔开

chunks = handbook.split("\n\n")#切分：按空行切成 5 段
print("切分出块数：", len(chunks))

client = chromadb.PersistentClient(path="chroma_db_day23")# 开库
collection = client.get_or_create_collection(name="handbook_kb")#拿集合

ids = ["chunk1", "chunk2", "chunk3", "chunk4", "chunk5"]# 5 个唯一编号
metadatas = [
    {"source": "handbook.md"},
    {"source": "handbook.md"},
    {"source": "handbook.md"},
    {"source": "handbook.md"},
    {"source": "handbook.md"},
]

collection.upsert(ids=ids, documents=chunks, metadatas=metadatas)#入库,documents=chunks 传切好的块，Chroma 自动向量化
print("库内块数：", collection.count())

api_key = os.environ.get("DEEPSEEK_API_KEY")
url = "https://api.deepseek.com/chat/completions"

questions = ["会议室怎么预订？", "公司有班车吗？"]

for question in questions:#检索
    results = collection.query(query_texts=[question], n_results=3)#把问题转向量，和 5 块比距离，取最近的 3 块

    print("\n========== 问题：", question)#检索到的 top3 打印出来
    for i, doc in enumerate(results["documents"][0]):
        distance = results["distances"][0][i]
        source = results["metadatas"][0][i]["source"]
        print(f"{i + 1}. 距离 {distance:.4f} | {source} | {doc}")

    context_parts = []#把每条检索结果加工成 [来源：xxx]\n原文 的格式
    for i, doc in enumerate(results["documents"][0]):
        source = results["metadatas"][0][i]["source"]
        context_parts.append(f"[来源：{source}]\n{doc}")
    context = "\n\n".join(context_parts)

    system_prompt = (
        "你是一个公司制度问答助手。只能根据参考资料回答，不要用常识补充。"
        "如果参考资料里没有答案，就回答：资料中没有提到。"
        "回答用中文，简洁明了，并在答案末尾注明来源。"
    )
    user_prompt = f"""请根据下面的参考资料回答问题。

【参考资料】
{context}

【问题】
{question}
"""##把资料拼进 prompt

    data = {# 请求体
        "model": "deepseek-flash",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "reasoning_effort": "none",
    }

    response = requests.post(#发 POST 请求
        url,
        headers={
            "Authorization": "Bearer " + api_key,
            "Content-Type": "application/json",
        },
        json=data,
        timeout=60,
    )
    response.raise_for_status()
    answer = response.json()["choices"][0]["message"]["content"]
    print("--- 回答 ---")
    print(answer)