from pydoc import text


with open("text1.txt","r",encoding="utf-8")as f:
    content=f.read()
print(content)
print(type(content))
print(len(content))
#实验2
with open("text1.txt", "r", encoding="utf-8") as f:
    for line in f:
        print(f"这一行：{line}")
#每行文字末尾藏着一个换行符 \n，print 自己又会加一个，所以看起来空了一行。
#清洗
# 解法 1：strip() 去掉首尾的空白（最常用）
# 解法2：print(f"这一行：{line}", end="")    
# end 默认是 "\n"，改成空就不补了
word = "python\n"
print(word == "python")           # False！带 \n 的词不等于干净的词
print(word.strip() == "python")   # True，剥掉后相等
#两种模式"w""a"
# w 模式：写（注意：会清空原文件！）
with open("text2.txt", "w", encoding="utf-8") as f:
    f.write("这是我写的第一行\n")        # \n 要自己写，print 才不会帮你补
    f.write("这是我写的第二行\n")
print("写完了")
#a模式：在末尾追加，不动原有内容
with open("text3.txt", "a", encoding="utf-8") as f:
    f.write("这是我写的第一行\n")        # \n 要自己写，print 才不会帮你补
    f.write("这是我写的第二行\n")
print("写完了")
# 词频统计脚本 · Week 1 收官项目
def count_words(path):
    # 1+2：读文件 → 切词
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    words = content.split()

    # 3：字典计数
    counts = {}
    for word in words:
        if word in counts:
            counts[word] = counts[word] + 1
        else:
            counts[word] = 1

    # 4：排序取前5
    pairs = []
    for word, count in counts.items():
        pairs.append((count, word))
    pairs.sort(reverse=True)
    top5 = pairs[:5]

    # 5：写文件（w 模式 + 自己补 \n）
    with open("result.txt", "w", encoding="utf-8") as f:
        for count, word in top5:
            f.write(f"{word}: {count}\n")

    return top5                 # 交出结果，方便调用处验证

result = count_words("text4.txt")
print(result)                   # 看返回值对不对
                # 看返回值对不对
