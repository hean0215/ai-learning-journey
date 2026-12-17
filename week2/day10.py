import requests#导入工具包

def get_coordinates(city):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city, "count": 1, "language": "zh", "format": "json"}
    try:#进入异常保护
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        if "results" not in data:
            return None
        place = data["results"][0]
        return {
            "name": place["name"],
            "province": place["admin1"],
            "latitude": place["latitude"],
            "longitude": place["longitude"],
        }
    except requests.exceptions.RequestException:
        return None

def get_weather(latitude, longitude):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
        "timezone": "auto",
    }
    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()#解析json
        current = data["current"]#返回字典
        return {
            "temperature": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"],
            "wind_speed": current["wind_speed_10m"],
            "time": current["time"],
        }
    except requests.exceptions.RequestException:
        return None

while True:#无限循环，只要不 break 就一直转
    city = input("请输入城市（输入 q 退出）：").strip()#去掉输入首尾空格
    if city.lower() == "q":#转小写
        print("再见")
        break#跳出整个循环
    if not city:
        print("城市名不能为空，请重新输入")
        continue#跳过本轮剩下的代码，直接回到循环开头
    place = get_coordinates(city)
    if place is None:
        print("没找到这个城市，换个名字试试\n")
        continue
    weather = get_weather(place["latitude"], place["longitude"])
    if weather is None:
        print("天气查询失败，请重试\n")
        continue
    report = (
        f"===== {place['name']} 天气报告 =====\n"
        f"省份：{place['province']}\n"
        f"时间：{weather['time']}\n"
        f"温度：{weather['temperature']} ℃\n"
        f"湿度：{weather['humidity']} %\n"
        f"风速：{weather['wind_speed']} km/h\n"
    )
    with open("weather_report.txt", "w", encoding="utf-8") as f:
        f.write(report)
    print(report)
    print("已保存到 weather_report.txt\n")
