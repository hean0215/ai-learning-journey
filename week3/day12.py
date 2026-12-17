import requests
import os

API_KEY = os.environ.get("DEEPSEEK_API_KEY")

url = "https://api.deepseek.com/chat/completions"
headers = {
    "Authorization": "Bearer " + API_KEY,
    "Content-Type": "application/json",
}

def ask(system, question):
    data = {
        "model": "deepseek-flash",
        "messages": [
            {"role": "system", "content": system},# system 优先级最高,系统设定
            {"role": "user", "content": question},#用户,你实际问的问题
        ],
    }
    try:
        response = requests.post(url, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]
    except requests.exceptions.RequestException as e:
        print("请求失败：", e)
        return None

question = "解释一下什么是 API"

personas = [
    "你是一个简洁的助手，用一句话回答。",
    "你是一位耐心的老师，面向零基础新手，用生活化的比喻详细解释。",
    "你是一个海盗，说话每句都要带上'伙计'和'宝藏'。",
]

for i, system in enumerate(personas, 1):#给每条数据配一个序号: enumerate 给你 序号 + 内容 两个东西;1 是说"序号从 1 开始数
    print(f"===== 实验 {i} =====")
    print("system：", system)
    print("回复：", ask(system, question))
    print()
