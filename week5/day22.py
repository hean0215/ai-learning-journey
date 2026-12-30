import chromadb

client = chromadb.PersistentClient(path="chroma_db")#持久化客户端
collection = client.get_or_create_collection(name="knowledge_base")#拿集合

documents = [
    "Travel reimbursement: hotel stays are reimbursed at 450 yuan per night in first-tier cities and 350 yuan per night in other cities. Receipts are required.",
    "Meal allowance: during business travel, employees receive a meal allowance of 100 yuan per day. No receipts are required.",
    "Leave policy: submit a leave request in the OA system in advance. Requests up to 3 days are approved by the department manager; requests longer than 3 days also need director approval.",
    "Remote work: employees may work remotely up to 2 days per week and must report in the OA system one day in advance.",
    "Computer repair: when a computer breaks down, submit a ticket at the IT service desk with the asset ID and a description of the problem. For urgent issues call 8001.",
    "VPN access: when working outside the office, connect to the company VPN to access the intranet. The account is your employee ID, and the initial password must be changed at first login.",
    "Reimbursement process: within 7 working days after a business trip, submit the expense claim in the finance system and upload receipts.",
    "Purchase requests: fill in a purchase request form in OA for office supplies. Department manager approval is required for amounts within 500 yuan; amounts above 500 yuan need finance review.",
    "Meeting room booking: book meeting rooms in the OA calendar. Meetings longer than 2 hours must include the meeting topic and number of attendees.",
    "Data backup: important project files must be backed up daily to the company shared drive, with a full archive every Friday.",
]

ids = [#唯一编号
    "doc1", "doc2", "doc3", "doc4", "doc5",
    "doc6", "doc7", "doc8", "doc9", "doc10",
]

metadatas = [#条一个来源标签（字典）
    {"source": "policy_1.md"},
    {"source": "policy_2.md"},
    {"source": "policy_3.md"},
    {"source": "policy_4.md"},
    {"source": "policy_5.md"},
    {"source": "policy_6.md"},
    {"source": "policy_7.md"},
    {"source": "policy_8.md"},
    {"source": "policy_9.md"},
    {"source": "policy_10.md"},
]

collection.upsert(ids=ids, documents=documents, metadatas=metadatas)#入库：
print("库内文档数：", collection.count())

questions = [#两个问题
    "What is the hotel reimbursement standard for business trips?",
    "My computer is broken. How do I get it repaired?",
]

for question in questions:#每个问题各查一次。
    results = collection.query(query_texts=[question], n_results=3)#核心：问题放到列表里传给 query_texts，自动向量化 → 跟库里 10 条逐一算距离 → 距离最小的 3 条返回。
    print("\n问题：", question)#打印排名（i + 1）、距离（保留 4 位）、来源、原文
    for i, doc in enumerate(results["documents"][0]):
        distance = results["distances"][0][i]
        source = results["metadatas"][0][i]["source"]
        print(f"{i + 1}. 距离 {distance:.4f} | 来源：{source} | {doc}")