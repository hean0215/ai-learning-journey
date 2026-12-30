import numpy as np#把 numpy 工具包拿进来
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
# 从 chromadb 里把这个"文本变向量"的工具单独拿出
ef = DefaultEmbeddingFunction()#创建工具实例

texts = [
    "The weather is nice today, good for a walk",
    "It is sunny outside, a great day for a trip",
    "Company reimbursement policy: 300 yuan per day for travel",
]

vectors = ef(texts)

print("向量条数：", len(vectors))
print("每条向量维度：", len(vectors[0]))


def cosine_similarity(a, b):#定义余弦相似度函数参数 a、b 是两个向量
    a = np.array(a)# 把传进来的列表转成 numpy 数组
    b = np.array(b)
    dot = np.dot(a, b)#算点积
    norm_a = np.linalg.norm(a)#算两个向量的模长
    norm_b = np.linalg.norm(b)
    return dot / (norm_a * norm_b)#积 ÷ 两模长相乘 = 余弦相似度


print("文本1 vs 文本2（都在说天气）：", cosine_similarity(vectors[0], vectors[1]))#调用函数算两组相似度
print("文本1 vs 文本3（天气 vs 报销）：", cosine_similarity(vectors[0], vectors[2]))#期望 0.7 以上（比较像）期望 0.3 以下（不太像）