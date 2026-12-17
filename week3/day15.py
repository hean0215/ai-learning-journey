import requests
import json
import os#导入 requests（发请求）、json（存读文件）、os（判断文件在不在）

API_KEY = os.environ.get("DEEPSEEK_API_KEY")

url = "https://api.deepseek.com/chat/completions"
headers = {
    "Authorization": "Bearer " + API_KEY,
    "Content-Type": "application/json",
}#Key、接口地址、请求头

HISTORY_FILE = "chat_history.json"#定义历史文件名

def load_history():#load_history()：读历史。
    if os.path.exists(HISTORY_FILE):#os.path.exists判断文件在不在
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)#json.load 读回列表
    return [{"role": "system", "content": "你是一个简洁友好的助手。"}]

def save_history(messages):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(messages, f, ensure_ascii=False, indent=2)#json.dump 把整个 messages 写进去

messages = load_history()#拿到历史 load_history()
print(f"已加载 {len(messages)} 条历史消息\n")

while True:#无限循环
    user_input = input("你：").strip()
    if user_input.lower() == "q":#q 退出、空输入跳过
        save_history(messages)#聊完立刻 save_history
        print("再见，历史已保存")
        break
    if not user_input:
        continue

    messages.append({"role": "user", "content": user_input})#把用户提问加进历史

    data = {
        "model": "deepseek-flash",
        "messages": messages,
        "reasoning_effort": "none",
    }
    try:#发请求、查状态、解析、取回复
        response = requests.post(url, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        result = response.json()
        reply = result["choices"][0]["message"]["content"]
    except requests.exceptions.RequestException as e:
        print("请求失败：", e)
        messages.pop()#pop（）弹出：删除
        continue

    print("助手：", reply)#打印回复
    messages.append({"role": "assistant", "content": reply})#把助手回复也加进历史
    save_history(messages)
    print(f"[历史条数：{len(messages)}]\n")