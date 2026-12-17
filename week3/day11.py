import requests
import os
#发一段话给大模型 → 收到回复 → 打印回复文本和 token 账单。
API_KEY = os.environ.get("DEEPSEEK_API_KEY") # 从平台复制来的，别传公开仓库

url = "https://api.deepseek.com/chat/completions"
headers = {#headers 请求头
    "Authorization": "Bearer " + API_KEY,#- 身份凭证，意思是"我是合法用户，从我的账户扣钱"；Bearer 是固定写法
    "Content-Type": "application/json",#告诉服务器"我发给你的是 JSON 格式
}

data = {#data 请求体
    "model": "deepseek-flash",#用哪个模型。这是当前官方模型名
    "messages": [#一个列表，列表里每条是一个字典，代表"一句话"
        {"role": "user", "content": "你好，用一句话介绍你自己"},
    ],
}

try:
    response = requests.post(url, headers=headers, json=data, timeout=60)#发 POST 请求（核心）
    response.raise_for_status()#检查状态
    result = response.json()#解析 JSON
    print("模型回复：", result["choices"][0]["message"]["content"])#取模型回复（嵌套取值）
    print("本次 token：", result["usage"])#token 账单
except requests.exceptions.RequestException as e:#except 兜底
    print("请求失败：", e)
