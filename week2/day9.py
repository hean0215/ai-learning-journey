import requests#导入工具包,导入本身不会发送任何网络请求。


def get_coordinates(city):#定义一个叫 get_coordinates 的函数，参数 city
    url = "https://geocoding-api.open-meteo.com/v1/search"#地理编码接口的地址存进变量 url

    params = {#创建了一个字典，作为请求参数
        "name": city,
        "count": 1,
        "language": "zh",
        "format": "json",
    }
#进入异常保护：下面缩进的代码可能出错，如果发生网络类异常，就让第 32 行的 except 接住
    try:
        response = requests.get(url, params=params, timeout=30)#发送 GET 请求
        response.raise_for_status()#检查 HTTP 状态
        data = response.json()#解析 JSON，把响应体里的 JSON 文本转换成 Python 字典，存进 data

        if "results" not in data:#in 在这里检查的是字典里有没有这个键。城市不存在时，接口返回的字典里通常没有 results，所以这个条件成立
            print("没有找到城市：", city)#给人看：没有找到城市：xx
            return None#给程序看：交回 None，意思是：没有拿到有效结果

        place = data["results"][0]#取出第一条搜索结果

        return {
            "name": place["name"],#place 是变量名，
            "province": place["admin1"],
            "latitude": place["latitude"],
            "longitude": place["longitude"],
        }

    except requests.exceptions.RequestException as e:#接住网络异常
        print("查询城市失败：", e)#打印错误并返回 None
        return None


city = input("请输入城市：")#让用户输入
place = get_coordinates(city)#调用函数

if place is None:
    print("没有拿到城市坐标")
else:
    print("城市：", place["name"])
    print("省份：", place["province"])
    print("纬度：", place["latitude"])
    print("经度：", place["longitude"])
