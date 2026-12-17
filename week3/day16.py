import requests
import json
import os# 三个工具包

API_KEY = os.environ.get("DEEPSEEK_API_KEY")

url = "https://api.deepseek.com/chat/completions"
headers = {
    "Authorization": "Bearer " + API_KEY,
    "Content-Type": "application/json",
}

HISTORY_FILE = "chat_history.json"#历史文件名


def load_history():
    if os.path.exists(HISTORY_FILE):#查询文件是否存在，不存在就新建
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)#把文件里的 json 读回成 Python 列表
    return [{"role": "system", "content": "你是一个简洁友好的助手。"}]#文件不存在时，返回一条初始 system 消息起步


def save_history(messages):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(messages, f, ensure_ascii=False, indent=2)#把整个历史列表写进文件


def ask_stream(messages):
    data = {
        "model": "deepseek-flash",
        "messages": messages,#整个历史列表
        "reasoning_effort": "none",#关掉思考模式
        "stream": True,#让 API 流式返回
        "stream_options": {"include_usage": True},#让流式块带 token 统计
    }

    reply_parts = []#收集碎块的空列表
    usage = None#先占个位置，等下从流式块里取

    try:
        response = requests.post(url, headers=headers, json=data, stream=True, timeout=60)
        response.raise_for_status()#4xx/5xx 抛异常

        for line in response.iter_lines():#一行行读 SSE 流
            if not line:
                continue#空行跳过
            text = line.decode("utf-8")#decode("utf-8") 就是按 UTF-8 这套编码规则，把字节翻译成字符串
            if not text.startswith("data: "):#只处理 data:  开头的数据行
                continue
            payload = text[6:]#切掉前缀 data: （6 个字符）
            if payload == "[DONE]":#"[DONE]""发完了"，跳出循环
                break

            chunk = json.loads(payload)#JSON 字符串转字典
            if chunk.get("usage"):
                usage = chunk["usage"]#遇到非 null 的 usage 就存下来

            choices = chunk.get("choices", [])#拿出选项列表，用 get 加默认空列表防止某些块没有这个键时报错
            if choices:#有选项才继续
                piece = choices[0].get("delta", {}).get("content")#取这一小块新字，用 get 防止缺键报错
                if piece:#有内容才处理
                    reply_parts.append(piece)#存一份完整副本
                    print(piece, end="", flush=True)# 打出来给用户看

        print()
    except requests.exceptions.HTTPError as e:
        print("\n[HTTP 错误]", e)
        if response.status_code == 401:
            print("Key 不对，去平台重新复制。")
        elif response.status_code == 402:
            print("余额不足，去充值。")
        elif response.status_code == 429:
            print("请求太快被限流，等几十秒再试。")
    except requests.exceptions.RequestException as e:
        print("\n[网络错误]", e)

    return "".join(reply_parts), usage


messages = load_history()#启动就读历史
print(f"已加载 {len(messages)} 条历史消息")
print("输入 q 退出\n")

while True:
    user_input = input("你：").strip()
    if user_input.lower() == "q":
        save_history(messages)
        print("再见，历史已保存")
        break
    if not user_input:
        continue

    messages.append({"role": "user", "content": user_input})

    reply, usage = ask_stream(messages)

    if not reply:
        print("这一轮没拿到回复，不记入历史，请重试\n")
        messages.pop()#请求失败时，把刚加的 user 消息撤回
        continue

    messages.append({"role": "assistant", "content": reply})#存完整回复进历史
    save_history(messages)

    if usage:# 打印 token 账单
        print(
            f"[token：输入 {usage['prompt_tokens']} / "
            f"输出 {usage['completion_tokens']} / "
            f"共 {usage['total_tokens']}]"
        )
    print(f"[历史条数：{len(messages)}]\n")