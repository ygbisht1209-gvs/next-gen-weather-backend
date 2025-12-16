# Next-Gen Weather Backend 🌦️

A Flask-based backend for a smart weather application with:
- Real-time weather data
- Hyperlocal weather (latitude & longitude)
- Weather alerts
- Offline caching
- User-based favorites
- ML-based weather risk prediction

---

## Features
- City weather API
- Hyperlocal weather API
- Offline mode using caching
- Weather alerts (heatwave, rain, storm)
- User favorites
- Machine Learning risk classification

---

## Tech Stack
- Python
- Flask
- OpenWeather API
- JSON-based caching
- Simple ML logic

---

## How to Run

### 1. Activate virtual environment
```bash
source venv/bin/activate

Keep the cursor **just below this line**.

---

## ✅ STEP 1 — ADD API KEY STEP (TYPE THIS NEXT)

👉 **Press Enter once**, then paste/type this:

```md
### 2. Set OpenWeather API Key
```bash
export OPENWEATHER_API_KEY=your_api_key_here

📌 Don’t worry about the real key in README — this is correct practice.

---

## ✅ STEP 2 — ADD RUN SERVER STEP

👉 **Press Enter once again**, then add:

```md
### 3. Run the Flask server
```bash
python3 app.py

---

## ✅ STEP 3 — ADD API ENDPOINTS SECTION

👉 Move to a **new line** and add:

```md
---

## API Endpoints

| Endpoint | Description |
|--------|-------------|
| `/` | Health check |
| `/weather/<city>` | Weather by city |
| `/weather/hyperlocal/<lat>/<lon>` | Hyperlocal weather |
| `/alerts/<city>` | Weather alerts |
| `/favorites/add/<user>/<city>` | Add favorite |
| `/favorites/<user>` | Get user favorites |
---

## Project Structure

- `app.py` → Flask backend
- `ml_model.py` → ML weather risk prediction
- `cache.json` → Offline cache
- `favorites.json` → User favorites
- `README.md` → Documentation
---

## Author
- Yogesh Singh Bisht
- B.tech / I.T.Gopeshwar
- third

