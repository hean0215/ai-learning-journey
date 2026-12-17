#函数
#函数是一段可以重复使用的代码块，可以接受输入参数，并返回结果

def greet():
    print("Hello, World!")
greet()
greet()
#参数
def greet_one(name):
    print(f"hello,{name}!")
greet_one("Ada")
#参数可调用多种类型，例如字符串、数字、列表、字典等
def show(thing):
    print(f"收到的内容：{thing}，类型是{type(thing)}")
show("Ada")                # 字符串
show(100)                  # 数字
show(True)                 # 布尔值（Day 1 你就见过 True/False）
show(["深圳", "北京"])       # 列表！
show({"role": "user", "content": "你好"})   # 字典！
#实验
def add_print(a, b):        # 版本1：用 print
    print(a + b)            # 返回值为 None

def add_return(a, b):       # 版本2：用 return
    return(a + b) 
#print做了但不装回盒子，return只装回盒子
print(f"add_print输出{'-'*20}")
add_print(1, 2)
print(f"add_return输出{'-'*20}")
add_return(1, 2)  
print(f"赋值print输出{'-'*20}")
result_print = add_print(1, 2)
print(f"赋值return输出{'-'*20}")
result_return = add_return(1, 2)
print(f"从盒子里输出print{'-'*20}")
print(result_print)
print(f"从盒子里输出return{'-'*20}")
print(result_return)
#练习题1
print(f"练习分割线{'-'*20}")
#传入年龄，return “成年”或“未成年”文字
def age(number):
    if number>=18:
        return("成年")
    else:
        return("未成年")
test_one=age(int(input("输入年龄：")))
print(test_one)
#练习题2
print(f"练习分割线{'-'*20}")
#my_sum(scores)：传入成绩列表，return 总分
def my_sum(scores):
    numb=0
    for s in scores:
        numb=numb+s   
    return(numb)
numbe=my_sum([50,100,90,10])
print(numbe)
#练习题3
print(f"练习分割线{'-'*20}")
#print_messages(messages)传入消息列表，逐条打印（这题用 print 合理——它的职责就是展示）
def print_messages(messages):#写函数
    for p_msg in messages:#用for循环只打印函数
        print(p_msg) 
#pr_msg=print_messages(["这是一条消息","这是第二条消息","这是第条消息"])#消息
#print(pr_msg)
print_messages(["这是一条消息","这是第二条消息","这是第条消息"])#输出消息
print(f"练习分割线{'-'*20}")
def dyxiaoxi(xiaoxi):
    for xx in xiaoxi:
        print(f"{xx['juese']}:{xx['xinxi']}")
dyxiaoxi([{"juese":"系统","xinxi":"你是一个bot"}])
#练习题4
print(f"练习分割线{'-'*20}")
#make_message(role, content)：return 一个字典 {"role": role, "content": content}；
#然后调用两次，把结果 append 进 messages 列表，最后交给 print_messages 打印
def make_message(role,content):
    return{"role":role,"content":content}
message_one=[]
message_one.append(make_message("system","你是一个 Python 导师"))
message_one.append(make_message("assistant","你可以向我提问"))
message_one.append(make_message("user","什么是列表？"))
print(message_one)
def print_message(mesgs):
    for mesg in mesgs:
        print(f"{mesg['role']}:{mesg['content']}")
print_message(message_one)
