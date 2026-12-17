#城市名 → 经纬度 → 天气数据 → 写入报告文件
import requests

def get_coordinates(city):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city, "count": 1, "language": "zh", "format": "json"}
    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        if "results" not in data:
            print("没有找到城市：", city)
            return None
        place = data["results"][0]
        return {
            "name": place["name"],
            "province": place["admin1"],
            "latitude": place["latitude"],
            "longitude": place["longitude"],
        }
    except requests.exceptions.RequestException as e:
        print("查询城市失败：", e)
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
        data = response.json()
        current = data["current"]
        return {
            "temperature": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"],
            "wind_speed": current["wind_speed_10m"],
            "time": current["time"],
        }
    except requests.exceptions.RequestException as e:
        print("查询天气失败：", e)
        return None

city = input("请输入城市：")
place = get_coordinates(city)
if place is None:
    print("没有拿到城市坐标")
else:
    weather = get_weather(place["latitude"], place["longitude"])
    if weather is None:
        print("没有拿到天气数据")
    else:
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
        print("报告已生成:weather_report.txt")
        print(report)
