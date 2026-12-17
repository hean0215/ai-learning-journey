#
import requests#导入 requests

url = "https://jsonplaceholder.typicode.com/todos/1"
#把一个网址存进变量 url
response = requests.get(url, timeout=10)
#发送第一个请求，Response 对象，你把它存进了变量 response
#- requests.get()：发送一个 GET 请求；
#- 第一个参数 url：请求哪个地址；
#- timeout=10：最多等待 10 秒，避免程序无限等待。
print(type(response))
#type() 用来查看数据类型
print(response.status_code)
#status_code 是 HTTP 状态码。- 200：成功；- 404：找不到资源。
print(response.text)
#JSON 的书写规则：键和字符串使用双引号，布尔值写的是小写 false

#把 JSON 转成 Python 字典
data = response.json()
#调用 response.json()把返回结果存进变量 data
print(type(data))
#转换后，data 是一个字典
print(data)
#- JSON 的小写 false 变成了 Python 的 False；- JSON 文本变成了 Python 字典；
#- response.text 本身没有改变，response.json() 返回的是一个新的 Python 对象。
print(data["title"])
print(data["completed"])
print(type(data["completed"]))
print(type(response.text))
#新请求：取用户 1 的全部待办事项
print(f"分割线{'-'*20}")
url2 = "https://jsonplaceholder.typicode.com/todos?userId=1"
#/todos/1          取编号为 1 的一条
#/todos?userId=1   取 userId 为 1 的全部记录
#查询参数：?userId=1
todos = requests.get(url2, timeout=30).json()
#链式调用
print(type(todos))
print(len(todos))
for todo in todos:#从 todos 列表里逐个取出元素，每次取出的那个字典暂时叫作 todo
    if not todo["completed"]:#如果当前事项没有完成，就执行下面缩进的那一行
        print(f"[未完成] {todo['title']}")


