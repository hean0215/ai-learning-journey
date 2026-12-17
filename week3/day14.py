import requests#requests 工具包引入
import json#把 json 工具包引进来
import os
API_KEY = os.environ.get("DEEPSEEK_API_KEY")#密钥

url = "https://api.deepseek.com/chat/completions"#接口地址，存成变量后面复用。
headers = {# 开始定义请求头字典
    "Authorization": "Bearer " + API_KEY,#"Bearer "定写法（注意末尾有个空格）+ 拼上你的 Key
    "Content-Type": "application/json",#声明我发的数据是 JSON 格式
}

# ========== 实验一：temperature 随机性 ==========
def ask(system, question, temperature):# 定义函数 ask 三个参数：人设、问题、温度。
    data = {
        "model": "deepseek-flash",
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": question},
        ],
        "temperature": temperature,#温度
        "reasoning_effort": "none",#。none = 关闭思考模式。
    }
    try:# 开始异常保护
        response = requests.post(url, headers=headers, json=data, timeout=60)#发 POST 请求
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]
    except requests.exceptions.RequestException as e:
        print("请求失败：", e)
        return None#对应后面先判断再取字段


question = "用一句话形容大海。"

for t in [0.0, 1.0, 1.8]:
    print(f"===== temperature={t} =====")
    print("回复：", ask("你是一个诗人。", question, t))
    print()

# ========== 实验二：流式输出 ==========
print("===== 流式输出（逐字蹦）=====")
data = {
    "model": "deepseek-flash",
    "messages": [
        {"role": "system", "content": "你是一个简洁的助手。"},
        {"role": "user", "content": "用三句话介绍 Python。"},
    ],
    "stream": True,# 第一个 stream，在 data 里。对 API 说："我要流式返回，别憋完整段再给我。
    "reasoning_effort": "none",#同样关掉思考模式
}
try:#开始异常保护
    response = requests.post(url, headers=headers, json=data, timeout=60, stream=True)#stream=True，但它是 requests.post() 这个函数的参数
    response.raise_for_status()
    for line in response.iter_lines():#iter_lines() 是 response 的方法，把流式响应按行拆开，循环一行一行读。SSE 格式里，每一行就是一个数据块。
        if not line:#判断这一行是不是空的。流里偶尔有空行，要跳过。
            continue
        text = line.decode("utf-8")#iter_lines() 拿到的是字节，.decode("utf-8") 把它解码成字符串
        if text == "data: [DONE]":#判断是否结束标志，SE 流以 data: [DONE] 这行结尾
            break
        if text.startswith("data: "):#只处理以 data:  开头的行
            chunk = json.loads(text[6:])#切掉 data:  前缀son.loads 转成字典
            delta = chunk["choices"][0]["delta"]#取 delta
            if "content" in delta:#有 content 键才取，防止报错。
                print(delta["content"], end="", flush=True)#有 content 键才取，防止报错。
    print()
except requests.exceptions.RequestException as e:
    print("请求失败：", e)