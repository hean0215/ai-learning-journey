#大模型API的地基
#列表（list）-->列表是一排连着的盒子
from numbers import Number


cities=["深圳","北京","上海","广州"]
scores=[85,92,56,78]
#索引：从0开始（计算机世界的通用传统0.1.2.3.4）
print(cities[0])
print(cities[1])
print(cities[2])
print(cities[3])
print(cities[-1])#负数从后往前数
#四件套：取，改，增，查
print(cities[0])#取
cities[0]="杭州"#改：把第一个改为杭州
cities.append("成都")#增加：末尾增加一个
print(len(cities))#查长度
print("上海"in cities)#查存在true/false
print(cities)
mix_list=["深圳",100,True]
print(mix_list[1],mix_list[2])
#for循环
#cities=['杭州', '北京', '上海', '广州', '成都']
for city in cities:
    print(city)
#for-if
#scores=[85,92,56,78]
for s in scores:
    if s>=60:
        print(f"及格:{s}")
    else:
        print(f"不及格:{s}")
#实验
#for s in scores:
#    print(scores.append(13))
print(scores)
#练习题
cities = ["深圳", "北京", "上海", "广州", "成都"]
# 用 for 逐个打印 "我喜欢XX"
for city in cities:
    print(f"我喜欢{city}")
scores = [85, 92, 56, 78, 43, 99]
# 用 for 遍历，只打印不及格的（<60），格式："56 分，不及格"
for s in scores:
    if s<60:
        print(f"{s}分，不及格")
scores_sum = [85, 92, 56, 78]
# 用 for 算出总分，最后打印
num=0
for su in scores_sum:
    num=su+num
    print(num)
print(f"总分是{num}")
#预览API的message
messages = [
    {"role": "system", "content": "你是一个 Python 导师"},
    {"role": "user", "content": "什么是列表？"},
    {"role": "assistant", "content": "列表是一排带编号的格子"},
]
for msg in messages:
    print(f"{msg['role']}:{msg['content']}")
#关于字典
#字典用{}表示，键值对用冒号表示，键值对用逗号表示
#"键":"值" "role":"系统" "content":"你是一个 Python 导师"
msg={"role":"系统","content":"你是一个 Python 导师"}
print(msg["role"])
print(msg["content"])

