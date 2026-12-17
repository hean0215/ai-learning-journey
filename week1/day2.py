#变量
name="张三"#把张三赋值给name变量
age=20#把20赋值给age变量
print(name)#输出name变量的值
print(age)#输出age变量的值
#变量名规则
#1.变量名只能包含字母、数字和下划线
#2.变量名不能以数字开头
#3.变量名不能包含空格
#4.变量名不能是关键字
#5.变量名不能是内置函数名
#6.变量名不能是内置模块名
#字符串vs数字
name = "张三"      # 字符串：带引号的"文字"
age = 25           # 数字（整数）：不带引号
height = 1.75      # 数字（浮点数）：带小数点的
#
# 字符串的玩法
print("你好" + "世界")       # 拼接 → 你好世界
print("哈" * 3)              # 重复 → 哈哈哈
print(len("hello"))          # 长度 → 5

# 数字的玩法
print(10 + 3)                # 13
print(10 - 3)                # 7
print(10 * 3)                # 30
print(10 / 3)                # 3.3333...（除法总是得小数）
print(10 // 3)               # 3（整除，只要整数部分）
print(10 % 3)                # 1（取余数）

# 整数 vs 浮点数
print(10 / 2)                # 5.0（浮点数）
print(type(25))              # <class 'int'>  看类型用的函数
print(type(1.75))            # <class 'float'>
print(type("25"))            # <class 'str'>  ← 注意带引号的"25"是文字！
#测试
number_three="3"
print("25"+number_three)
print(25+int(number_three))
print("你好"*4)
print(len("capricorn"))
print(len("今天天气不错"))
print("你好"+"世界")
print(int("25")+3)
#f-string
name="张三"
age=20
tall=1.75
print(f"我叫{name},今年{age},身高{tall}米")
print(f"我的身高是{tall}米，也是{tall*100}厘米")
print(f"我十年后{age+10}岁")
print(f"我的鹦鹉会说{name*3},一共有{len(name*3)}个字")
#if语句
age=int(input("请输入你的年龄："))
if age>=18:
    print(f"你已经成年，你今年{age}岁")
else:
    print(f"你未成年，你今年{age}岁")
#实践
year=int(input("请输入你的出生年份："))
age=(2026-year)
if age>=18:
    print(f"你已经成年，你今年{age}岁")
else:
    print(f"你未成年，你今年{age}岁")