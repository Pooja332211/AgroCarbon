# 🌱 AgroCarbon — Fixed & Production-Ready

Smart Fertilizer Loss Prediction & Carbon Credit Intelligence System.

---

## 🗂️ Folder Structure

```
agro_fixed/
├── backend/
│   ├── main.py                  ✅ Fixed: proper routing, CORS, logging
│   ├── db.py                    ✅ Unchanged (was correct)
│   ├── start.py                 ✅ NEW: clean startup script
│   ├── requirements.txt         ✅ Fixed: deduplicated
│   ├── carbon.db                (SQLite database)
│   ├── api/
│   │   └── routes/
│   │       ├── auth.py          ✅ Fixed: accepts JSON + form-data login
│   │       ├── predict.py       ✅ Fixed: proper endpoints with fallback
│   │       └── farmer.py        ✅ Unchanged (was correct)
│   ├── core/
│   │   └── security.py          ✅ Unchanged (was correct)
│   ├── ml/
│   │   ├── model_loader.py      ✅ Fixed: graceful fallback if model missing
│   │   ├── models_v2.pkl        (ML model)
│   │   └── encoders_v2.pkl      (Label encoders)
│   └── services/
│       ├── pipeline_service.py  ✅ Fixed: user_id lookup by username
│       ├── carbon_service.py    (unchanged)
│       ├── soil_service.py      (unchanged)
│       ├── credit_service.py    (unchanged)
│       ├── recommendation_service.py (unchanged)
│       ├── validation_service.py     (unchanged)
│       └── weather_service.py        (unchanged)
└── frontend/
    └── index.html               ✅ Fully fixed & redesigned
```

---

## ⚡ Setup & Run

### 1. Install Python dependencies

```bash
cd agro_fixed/backend
pip install -r requirements.txt
```

### 2. Start the backend

```bash
cd agro_fixed/backend
python start.py
# OR directly:
# uvicorn main:app --reload --port 8000
```

API is now live at: **http://127.0.0.1:8000**
Swagger docs at: **http://127.0.0.1:8000/docs**

### 3. Open the frontend

Open `agro_fixed/frontend/index.html` in your browser.

> Tip: Use VS Code Live Server or `python -m http.server 3000` in the frontend folder.

### 4. Test with default credentials

Register a new account or use the form — no hardcoded demo account needed.

---

## 🐛 Bugs Found & Fixed

### Backend Bugs

| # | Bug | Fix |
|---|-----|-----|
| 1 | `main.py` mounts auth at `/auth/login` but `run.py` used `/login` — **wrong file was the reference** | Frontend updated to call `/auth/login` and `/auth/register` |
| 2 | `/auth/login` used `OAuth2PasswordRequestForm` (multipart) but frontend sent JSON | Rewrote login to accept **both JSON and form-data** |
| 3 | `run_prediction()` took `user_id` directly but callers passed `username` | Added `get_user_id_by_username()` lookup; pipeline now accepts `username` |
| 4 | ML model crash (FileNotFoundError) would take down entire request with 500 error | Added **graceful formula fallback** — API always returns predictions |
| 5 | `models_v2.pkl` columns mismatch could cause KeyError | Added missing column fill with 0 before prediction |
| 6 | `requirements.txt` had duplicate entries (`fastapi`, `uvicorn`, `scikit-learn`, `joblib`, `pydantic` listed twice) | Deduplicated |
| 7 | No logging throughout — hard to debug | Added `logging` module throughout all layers |
| 8 | `predict.py` route `Depends(get_current_user)` would always 401 when called from browser without token | Added `/api/predict/guest` (unauthenticated) and frontend uses it when no token |

### Frontend Bugs

| # | Bug | Fix |
|---|-----|-----|
| 9 | API URL `/login` → should be `/auth/login` | Fixed to match backend router prefix |
| 10 | API URL `/register` → should be `/auth/register` | Fixed to match backend router prefix |
| 11 | API URL `/predict` → should be `/api/predict/guest` (for unauthenticated) | Fixed + token-aware routing |
| 12 | Stored `data.token` but backend returns `data.access_token` | Fixed field name |
| 13 | Prediction payload sent `{nitrogen, phosphorus, potassium, rainfall}` — **wrong field names** | Fixed to send exact backend field names (`Soil_pH`, `Total_Nitrogen`, etc.) |
| 14 | `loadDashboard()` and `loadRecords()` functions **did not exist** — clicking tab caused JS error | Fully implemented both functions with charts |
| 15 | `showPanel()` called with `this` (DOM element) as second arg — wrong signature | Fixed to pass nav tab ID as string |
| 16 | Tab buttons `active` class not toggled on switch | Fixed `switchTab()` to properly toggle both tabs |
| 17 | `app-page` missing `page` class — hidden state worked via opacity but element not removed from flow | Refactored to use `position:fixed` + opacity approach properly |
| 18 | Prediction result shown with `alert()` (native browser alert) | Replaced with full rich results UI, charts, recommendations |
| 19 | Range sliders showed wrong decimal places | Fixed with `parseFloat(...).toFixed(1)` |
| 20 | No loading indicator during API calls | Added spinner overlay for all async operations |
| 21 | No error message when backend is down ("Failed to fetch") | Added friendly connection error messages |
| 22 | Prediction button never re-enabled after error | Added `finally` block to always reset button state |

---

## 🌿 Improvements Made

- **Authentication**: Login accepts JSON (browser-native) AND form-data — both work
- **ML Resilience**: Physics-based formula fallback ensures predictions always succeed
- **Full Dashboard**: 4 charts (trend, risk donut, scatter, grade bar) with live API data
- **Records Table**: Paginated, sortable, shows all farm history with risk badges
- **Weather**: Live OpenWeatherMap integration with city fallback defaults
- **UI**: Glassmorphism cards, animated gradient background, responsive grid
- **Logging**: Structured logging at all layers for easy debugging
- **Error Handling**: Try/catch everywhere, user-friendly error messages

---

## 🔌 API Reference

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/` | No | Health check |
| GET | `/health` | No | Health status |
| POST | `/auth/register` | No | Register user |
| POST | `/auth/login` | No | Login → JWT token |
| POST | `/api/predict` | Bearer | Predict (saves to DB) |
| POST | `/api/predict/guest` | No | Predict (no DB save) |
| GET | `/api/predict/options` | No | Valid field options |
| GET | `/api/farmer-data` | Bearer | Get prediction history |
| GET | `/api/farmer-data/summary` | Bearer | Get summary stats |

Interactive docs: http://127.0.0.1:8000/docs
