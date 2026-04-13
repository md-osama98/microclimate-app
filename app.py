from flask import Flask, render_template, request, jsonify
import pickle
import numpy as np
import requests
import os
from anomaly import detect_anomaly

app = Flask(__name__)

# 🔥 Load model safely
MODEL_PATH = 'models/model.pkl'
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError("model.pkl not found! Run model.py first.")

model = pickle.load(open(MODEL_PATH, 'rb'))

# 🔥 USE ENV VARIABLE (Render ready)
API_KEY = os.environ.get("API_KEY") or ""


@app.route('/')
def home():
    return render_template('index.html')


# 🔥 COMMON REQUEST FUNCTION (BEST PRACTICE)
def safe_request(url, headers=None):
    try:
        res = requests.get(url, headers=headers, timeout=5)
        return res.json()
    except:
        return {}


# 🔥 GEOCODE
@app.route('/geocode', methods=['POST'])
def geocode():
    try:
        data = request.json
        place = data.get('place')

        if not place:
            return jsonify({"error": "No place provided"})

        url = f"https://nominatim.openstreetmap.org/search?format=json&q={place}&limit=1"

        response = safe_request(url, headers={"User-Agent": "microclimate-app"})

        if not response:
            return jsonify({"error": "Location not found"})

        return jsonify({
            "lat": response[0]['lat'],
            "lon": response[0]['lon'],
            "display_name": response[0]['display_name']
        })

    except Exception as e:
        return jsonify({"error": str(e)})


# 🔥 AUTOCOMPLETE
@app.route('/geocode_suggest', methods=['POST'])
def geocode_suggest():
    try:
        data = request.json
        query = data.get('query')

        if not query:
            return jsonify([])

        url = f"https://nominatim.openstreetmap.org/search?format=json&q={query}&limit=5"

        res = safe_request(url, headers={"User-Agent": "microclimate-app"})

        results = []
        for item in res:
            results.append({
                "display_name": item.get('display_name'),
                "lat": item.get('lat'),
                "lon": item.get('lon')
            })

        return jsonify(results)

    except Exception as e:
        return jsonify({"error": str(e)})


# 🔥 REVERSE GEOCODE
@app.route('/reverse', methods=['POST'])
def reverse():
    try:
        data = request.json
        lat = data.get('lat')
        lon = data.get('lon')

        geo_url = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json"

        geo_res = safe_request(geo_url, headers={"User-Agent": "microclimate-app"})

        address = geo_res.get("address", {})

        location_name = (
            address.get("village") or
            address.get("town") or
            address.get("city") or
            address.get("county") or
            address.get("state") or
            geo_res.get("display_name") or
            "Unknown"
        )

        return jsonify({"city": location_name})

    except Exception as e:
        return jsonify({"error": str(e)})


# 🔥 MAIN PREDICTION
@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json

        lat = float(data.get('lat'))
        lon = float(data.get('lon'))
        temp = float(data.get('temp', 30))
        humidity = float(data.get('humidity', 50))
        wind = float(data.get('wind', 10))

        # 🔹 ML Prediction
        features = np.array([[temp, humidity, wind]])
        ml_prediction = model.predict(features)[0]

        # 🔹 WEATHER API
        weather_url = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
        weather_res = safe_request(weather_url)

        main = weather_res.get('main', {})
        wind_data = weather_res.get('wind', {})

        live_temp = main.get('temp', ml_prediction)
        live_humidity = main.get('humidity', humidity)
        live_wind = wind_data.get('speed', wind)

        feels_like = main.get('feels_like', live_temp)
        pressure = main.get('pressure', 1008)
        visibility = weather_res.get('visibility', 10000) / 1000
        wind_deg = wind_data.get('deg', 0)

        weather_condition = weather_res.get('weather', [{}])[0].get('main', 'Unknown')

        # 🔥 AQI API
        aqi_url = f"http://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={API_KEY}"
        aqi_res = safe_request(aqi_url)

        aqi = aqi_res.get("list", [{}])[0].get("main", {}).get("aqi", 1)

        aqi_status_map = {
            1: "Good 🟢",
            2: "Fair 🟡",
            3: "Moderate 🟠",
            4: "Poor 🔴",
            5: "Very Poor 🟣"
        }

        aqi_status = aqi_status_map.get(aqi, "Unknown")

        # 🔥 Reverse Geocode
        geo_url = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json"
        geo_res = safe_request(geo_url, headers={"User-Agent": "microclimate-app"})

        address = geo_res.get("address", {})

        location_name = (
            address.get("village") or
            address.get("town") or
            address.get("city") or
            address.get("county") or
            address.get("state") or
            geo_res.get("display_name") or
            "Unknown"
        )

        # 🔹 Final Prediction
        final_prediction = (ml_prediction + live_temp) / 2

        # 🔹 Anomaly Detection
        anomaly = detect_anomaly(wind)

        return jsonify({
            "city": location_name,
            "final_prediction": round(float(final_prediction), 2),
            "humidity": live_humidity,
            "wind": live_wind,
            "condition": weather_condition,
            "anomaly": anomaly,

            "feels_like": round(feels_like, 1),
            "pressure": pressure,
            "visibility": round(visibility, 1),
            "wind_deg": wind_deg,

            "aqi": aqi,
            "aqi_status": aqi_status
        })

    except Exception as e:
        return jsonify({"error": str(e)})


if __name__ == '__main__':
    app.run()