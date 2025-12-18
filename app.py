from flask import Flask, jsonify
from flask_cors import CORS
from ml_model import predict_weather_risk
import requests
import json
import time
import os

app = Flask(__name__)
CORS(app)

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

if not OPENWEATHER_API_KEY:
    raise RuntimeError("OPENWEATHER_API_KEY not set")

CACHE_FILE = "cache.json"
CACHE_EXPIRY = 600

def pm25_to_aqi(pm25):
    if pm25 <= 12:
        return int((50 / 12) * pm25)
    elif pm25 <= 35.4:
        return int(((100 - 51) / (35.4 - 12)) * (pm25 - 12) + 51)
    elif pm25 <= 55.4:
        return int(((150 - 101) / (55.4 - 35.4)) * (pm25 - 35.4) + 101)
    elif pm25 <= 150.4:
        return int(((200 - 151) / (150.4 - 55.4)) * (pm25 - 55.4) + 151)
    elif pm25 <= 250.4:
        return int(((300 - 201) / (250.4 - 150.4)) * (pm25 - 150.4) + 201)
    else:
        return int(((500 - 301) / (500 - 250.4)) * (pm25 - 250.4) + 301)

def aqi_category(aqi):
    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Moderate"
    elif aqi <= 200:
        return "Unhealthy"
    elif aqi <= 300:
        return "Very Unhealthy"
    else:
        return "Hazardous"

def aqi_color(aqi):
    if aqi <= 50:
        return "green"
    elif aqi <= 100:
        return "yellow"
    elif aqi <= 200:
        return "orange"
    elif aqi <= 300:
        return "red"
    else:
        return "#8B0000"

def aqi_health_advice(aqi):
    if aqi <= 50:
        return "Safe for everyone"
    elif aqi <= 100:
        return "Sensitive people should be careful"
    elif aqi <= 200:
        return "Avoid prolonged outdoor activity"
    elif aqi <= 300:
        return "Health alert: avoid outdoor exposure"
    else:
        return "Emergency conditions"



def get_lat_lon_from_city(city):
    url = "http://api.openweathermap.org/geo/1.0/direct"
    params = {
        "q": city,
        "limit": 1,
        "appid": OPENWEATHER_API_KEY
    }
    response = requests.get(url, params=params)
    data = response.json()

    if not data:
        return None, None

    return data[0]["lat"], data[0]["lon"]

def get_aqi(lat, lon):
    url = "http://api.openweathermap.org/data/2.5/air_pollution"
    params = {
        "lat": lat,
        "lon": lon,
        "appid": OPENWEATHER_API_KEY
    }

    response = requests.get(url, params=params)
    data = response.json()

    if "list" not in data:
        return None

    return data["list"][0]["main"]["aqi"]



def save_cache(key, data):
    cache = {}

    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r") as f:
            cache = json.load(f)

    cache[key] = {
        "data": data,
        "timestamp": time.time()
    }

    with open(CACHE_FILE, "w") as f:
        json.dump(cache, f)


def load_cache(key):
    if not os.path.exists(CACHE_FILE):
        return None

    try:
        with open(CACHE_FILE, "r") as f:
            cache = json.load(f)
    except:
        return None

    item = cache.get(key)
    if not item:
        return None

    if time.time() - item["timestamp"] > CACHE_EXPIRY:
        return None

    return item["data"]

@app.route("/")
def home():
    return jsonify({
     "message":"Next-Gen Weather Backend is running in backend"
    })

@app.route("/weather/<city>")
def get_weather(city):
    key = f"weather_{city.lower()}"

    lat, lon = get_lat_lon_from_city(city)
    if lat is None:
        return jsonify({"error": "City not found"}), 404

    weather_url = "https://api.openweathermap.org/data/2.5/weather"
    weather_params = {
        "lat": lat,
        "lon": lon,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric"
    }
    weather_response = requests.get(weather_url, params=weather_params)
    weather_data = weather_response.json()

    if weather_response.status_code != 200:
        return jsonify({"error": "Weather fetch failed"}), 500

    air_url = "http://api.openweathermap.org/data/2.5/air_pollution"
    air_params = {
        "lat": lat,
        "lon": lon,
        "appid": OPENWEATHER_API_KEY
    }
    air_response = requests.get(air_url, params=air_params)
    air_data = air_response.json()

    pm25 = air_data.get("list", [{}])[0].get("components", {}).get("pm2_5")
    standard_aqi = pm25_to_aqi(pm25) if pm25 is not None else None

    result = {
        "city": city,
        "temperature": weather_data["main"]["temp"],
        "humidity": weather_data["main"]["humidity"],
        "condition": weather_data["weather"][0]["description"],
        "pm2_5": pm25,
        "aqi": standard_aqi,
        "aqi_category": aqi_category(standard_aqi),
        "aqi_color": aqi_color(standard_aqi),
        "health_advice": aqi_health_advice(standard_aqi),
        "source": "live"
    }

    save_cache(key, result)
    return jsonify(result)



@app.route("/weather/hyperlocal/<lat>/<lon>")
def hyperlocal_weather(lat,lon):
     url = (
    "https://api.openweathermap.org/data/2.5/weather"
    f"?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
     )

     response = requests.get(url, timeout=5)
     data = response.json()

     if data.get("cod") != 200:
        return jsonify({"error": "Location not found"}), 404

     return jsonify({
    "latitude": lat,
    "longitude": lon,
    "temperature": data["main"]["temp"],
    "humidity": data["main"]["humidity"],
    "condition": data["weather"][0]["description"]
    })

@app.route("/alerts/<city>")
def weather_alerts(city):
    url = (
    "https://api.openweathermap.org/data/2.5/weather"
    f"?q={city}&appid={API_KEY}&units=metric"
    )

    response = requests.get(url)
    data = response.json()

    if data.get("cod") !=200:
       return jsonify({"error": "City not found"}), 404

    alerts = []

    temp = data["main"]["temp"]
    weather_main = data["weather"][0]["main"].lower()

    if temp >= 40:
       alerts.append("Heatwave Alert: Extreme temperature")

    if "rain" in weather_main:
        alerts.append("Rain Alert: Carry and umbrella")

    if "storm" in weather_main or "thunder" in weather_main:
        alerts.append("Storm Alert: Stay indoors")

    if not alerts:
       alerts.append("No severe weather alerts")

    return jsonify({
    "city": city,
    "temperature": temp,
    "alerts": alerts
    })

@app.route("/favorites/add/<user>/<city>")
def add_favorite(user, city):
    if not os.path.exists("favorites.json"):
        favorites = {}
    else:
        with open("favorites.json", "r") as f:
            favorites = json.load(f)

    if user not in favorites:
        favorites[user] = []

    if city not in favorites[user]:
        favorites[user].append(city)

    with open("favorites.json", "w") as f:
        json.dump(favorites, f)

    return jsonify({
        "user": user,
        "favorites": favorites[user]
    })


@app.route("/favorites/<user>")
def get_favorites(user):
    if not os.path.exists("favorites.json"):
        return jsonify({"favorites": []})

    with open("favorites.json", "r") as f:
        favorites = json.load(f)

    return jsonify({
        "user": user,
        "favorites": favorites.get(user, [])
    })


if __name__ =="__main__":
    app.run(host="0.0.0.0", port=5000)

