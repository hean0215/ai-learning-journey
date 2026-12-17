#1
import requests

print("第 1 行：准备发请求")
try:
    response = requests.get("https://jsonplaceholder.typicode.com/todos/1", timeout=15)
    print("第 2 行：请求成功，状态码", response.status_code)
except requests.exceptions.RequestException:
    print("第 2 行：请求失败，但程序没有崩溃")
print("第 3 行：程序结束")
print(f"分割线{'-'*20}")

#2
#requests.exceptions.Timeout：专门接超时；
#requests.exceptions.RequestException：接其余网络错误。
url = "https://jsonplaceholder.typicode.com/todos/1"
try:
    response = requests.get(url, timeout=0.001)
    print("请求成功：", response.status_code)
except requests.exceptions.Timeout as e:
    print("请求超时：", e)
except requests.exceptions.RequestException as e:
    print("其他网络错误：", e)
print("程序继续执行")
print(f"分割线{'-'*20}")


#3
#KeyError（字典里没有这个键）
data = {"title": "学习 Python"}
try:
    print(data["content"])
except KeyError as e:
    print("字段缺失：", e)
print("字段读取结束，程序继续")
print(f"分割线{'-'*20}")


#4
# 服务器返回 404 时，这一行通常也不会抛异常
url = "https://jsonplaceholder.typicode.com/this-resource-does-not-exist"
response = requests.get(url, timeout=30)
print("状态码：", response.status_code)
print("响应内容：", response.text)
if response.status_code == 200:
    print("请求成功")
else:
    print(f"请求失败，状态码是 {response.status_code}")
    print(f"分割线{'-'*20}")


#5
#手写 if 虽然直观，但每个接口都写一遍很麻烦。requests 提供了一个快捷方法：
#raise_for_status()
#它的规则是：
#状态码正常 → 什么都不做，继续往下执行；
#状态码是 404、500 等 → 抛出 HTTPError；
#HTTPError 属于 RequestException
try:
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    print("请求成功")
except requests.exceptions.RequestException as e:
    print("请求失败：", e)
print(f"分割线{'-'*20}")



#6把整套流程封装成函数
def get_todo(todo_id):
    url = f"https://jsonplaceholder.typicode.com/todos/{todo_id}"

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as e:
        print("请求失败：", e)
        return None


data = get_todo(1)

if data is None:
    print("没有拿到待办事项")
else:
    print("待办标题：", data["title"])
    print("是否完成：", data["completed"])
