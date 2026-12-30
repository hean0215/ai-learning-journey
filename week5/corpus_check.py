import os

corpus_dir = "corpus"#语料文件夹名，用相对路径；相对“运行命令时所在的目录”
files = os.listdir(corpus_dir)
print("目录里的条目数：", len(files))# 先看目录里一共多少个条目

total_chars = 0#累计字符数的计数器，初值 0
for name in files:#逐个处理目录里的每个名字
    if not (name.endswith(".md") or name.endswith(".txt")):#既不是 .md 也不是 .txt 就进下一行
        print("跳过非 md/txt：", name)#打印跳过的名字，然后 continue 跳过本轮剩下的代码
        continue

    path = os.path.join(corpus_dir, name)#打印跳过的名字，然后 continue 跳过本轮剩下的代码
    with open(path, "r", encoding="utf-8") as f:#with 结束会自动关闭文件
        text = f.read()#把整个文件读成一个字符串。

    print(f"{name}：{len(text)} 字符")#打印每份文档的文件名和字符数
    if len(text) > 2000:#超过 2000 字符就提示拆分
        print("  这段太长了，建议拆成多份：", name)
    total_chars = total_chars + len(text)# 累加总字符数

print("文档总字符数：", total_chars)#最后打出总量，估计语料规模