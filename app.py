from flask import Flask, jsonify
from ml_model import predict_weather_risk
import requests
import json
import time
import os

app = Flask(__name__)

API_KEY = os.getenv("OPENWEATHER_API_KEY")
CACHE_FILE = "cache.json"
CACHE_EXPIRY = 600

if not API_KEY:
    raise RuntimeError("OPENWEATHER_API_KEY not set")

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

    with open(CACHE_FILE, "r") as f:
        cache = json.load(f)

    item = cache.get(key)
    if not item:
        return None

    if time.time() - item["timestamp"] > CACHE_EXPIRY:
        return None

    return item



@app.route("/")
def home():
    return jsonify({
     "message":"Next-Gen Weather Backend is running successfully"
    })

@app.route("/weather/<city>")
def weather(city):
    cache_key = f"city_{city.lower()}"

    try:
        url = (
            "https://api.openweathermap.org/data/2.5/weather"
            f"?q={city}&appid={API_KEY}&units=metric"
        )

        response = requests.get(url, timeout=5)
        data = response.json()

        if data.get("cod") != 200:
            raise Exception("API error")

        risk = predict_weather_risk(
            data["main"]["temp"],
            data["main"]["humidity"]
        )

        result = {
            "city": city,
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "condition": data["weather"][0]["description"],
            "risk_level": risk,
            "source": "live"
        }


        save_cache(cache_key, result)
        return jsonify(result)

    except Exception:
        cached = load_cache(cache_key)
        if cached:
            cached["data"]["source"] = "offline (cached)"
            return jsonify(cached["data"])

        return jsonify({
            "error": "No internet and no cached data"
        }), 503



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


if __name__ == "__main__":
     app.run(debug=True)

