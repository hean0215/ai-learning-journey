import requests#调用工具包
import os 
API_KEY = os.environ.get("DEEPSEEK_API_KEY")#API_KEY 

url = "https://api.deepseek.com/chat/completions"#接口地址
headers = {#请求头
    "Authorization": "Bearer " + API_KEY,
    "Content-Type": "application/json",
}

# 历史列表：第一条是固定的 system 人设，之后不断往里加
messages = [#记忆列表
    {"role": "system", "content": "你是一个简洁友好的助手。"},
]

while True:#无限循环，只要不 break 就一直转
    user_input = input("你：").strip()#接收用户输入，.strip() 去掉首尾空格
    if user_input.lower() == "q":#输入 q 退出。.lower() 转小写，这样 Q 和 q 都能退
        print("再见")
        break
    if not user_input:#空字符串在 Python 里算"假"，直接回车就跳过本轮，不发空请求
        continue

    # 1. 把用户的提问加进历史
    messages.append({"role": "user", "content": user_input})

    data = {#data 请求体
        "model": "deepseek-flash",
        "messages": messages,  # 2. 把整个历史发出去（不是只发最新一句）
    }

    try:
        response = requests.post(url, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        result = response.json()
        reply = result["choices"][0]["message"]["content"]
    except requests.exceptions.RequestException as e:
        print("请求失败：", e)
        messages.pop()  # 请求失败，把刚加的 user 消息撤掉，别污染历史
        continue#pop() 删列表最后一个

    print("助手：", reply)
    # 3. 把模型的回复也加进历史（关键！不然它不知道自己答过什么）
    messages.append({"role": "assistant", "content": reply})
    print(f"[历史条数：{len(messages)}]\n")
