# EcoVision AI — Backend

> **See Waste. Sort Smart. Save Earth.**

Modular FastAPI backend for **EcoVision AI**, providing real AI waste image classification via Hugging Face Transformers, structured Smart Disposal Guidance, an AI-powered EcoChat environmental assistant, an EcoPoints rewards system, SQLite-backed waste analytics, and Swagger UI documentation.

---

## Project Structure

```text
backend/
├── app/
│   ├── main.py                        # FastAPI app, lifespan startup, CORS, /uploads mount
│   ├── config.py                      # Environment variable configuration via python-dotenv
│   ├── database.py                    # SQLAlchemy engine, SessionLocal, Base, init_db
│   ├── models/                        # SQLAlchemy ORM models (WasteAnalysis, EcoActivity, User)
│   ├── schemas/                       # Pydantic request/response schemas
│   ├── routes/                        # Modular API routers (/api/health, /waste, /ecopoints, /analytics, /chat)
│   ├── services/
│   │   ├── classification_service.py  # Pretrained ViT waste classification & confidence handling
│   │   ├── disposal_service.py        # Structured disposal guidance for all 12 waste categories
│   │   ├── waste_service.py           # Upload, inference, DB persistence, and EcoPoints integration
│   │   ├── ecopoints_service.py       # Transactional EcoPoints rewards & duplicate protection
│   │   ├── analytics_service.py       # SQLite waste sorting statistics & daily trends
│   │   ├── chat_service.py            # Modular EcoChat AI service (Gemini & Mistral adapters)
│   │   └── health_service.py          # Database & service health verification
│   └── utils/                         # Custom exceptions, error handlers, Pillow image utilities
├── tests/
│   ├── test_waste_classification.py   # Upload, ViT inference, DB, and history tests
│   ├── test_disposal_and_chat.py      # Smart Disposal Guide & EcoChat AI tests
│   └── test_ecopoints_and_analytics.py# EcoPoints, Analytics, and Waste integration tests
├── uploads/                           # Local storage directory for uploaded waste images
├── requirements.txt
├── .env.example
└── README.md
```

---

## AI Waste Classification & Smart Disposal Guide

- **Model:** [`watersplash/waste-classification`](https://huggingface.co/watersplash/waste-classification) (Vision Transformer / ViT)
- **Supported Classes (12):** `battery`, `biological`, `brown-glass`, `cardboard`, `clothes`, `green-glass`, `metal`, `paper`, `plastic`, `shoes`, `trash`, `white-glass`
- **Loading & Caching:** Loaded lazily on first classification request with a thread-safe in-memory cache. Prefers the local Hugging Face cache (`local_files_only=True`) and falls back to Hugging Face Hub if not yet cached.
- **Confidence Threshold:** Configurable via `WASTE_CONFIDENCE_THRESHOLD` (default `0.55`). Predictions below the threshold are marked uncertain (`is_confident: false`, `is_recyclable: false`) with verification guidance.
- **Smart Disposal Guide:** Every `POST /api/waste/analyze` response includes a structured `disposal_guide` containing `category_name`, `recycling_status`, `is_recyclable`, `disposal_instructions`, `preparation_steps`, `environmental_impact`, `safety_warnings`, and `suggested_bin`.

---

## EcoPoints System

Points are calculated exclusively by the backend inside SQLAlchemy transactions (client-supplied point values are rejected):

| Activity Type | Points | Description |
| --- | --- | --- |
| `waste_analysis` | `5` | Awarded automatically on successful image classification |
| `disposal_action` | `10` | User-reported eco-friendly disposal action |
| `campus_waste_report` | `15` | Campus waste or bin issue report |

- Uses a default demo user (`eco_demo`) when `user_id` is omitted until authentication is added.
- Prevents duplicate submissions via unique `reference_id` enforcement and a 60-second duplicate-submission cooldown.

---

## EcoChat AI Configuration

`POST /api/chat` connects to a configurable LLM provider (`gemini` or `mistral`) via environment variables in `.env`:

- `CHAT_PROVIDER`: `gemini` (default) or `mistral`
- `CHAT_MODEL`: e.g. `gemini-2.5-flash` or `mistral-small-latest`
- `CHAT_TIMEOUT_SECONDS`: request timeout in seconds (default `20`)
- `CHAT_LLM_API_KEY`: primary API key (or set `GEMINI_API_KEY` / `MISTRAL_API_KEY`)

If the provider is unconfigured or unavailable, `POST /api/chat` returns `503 Service Unavailable` (or `504 Gateway Timeout` on timeout) rather than returning fake AI answers.

---

## Windows Setup Instructions

### 1. Navigate to the backend directory

```powershell
cd "c:\Users\HP\Desktop\EcoVision AI\backend"
```

### 2. Create and activate a virtual environment

**PowerShell:**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

> If PowerShell blocks script execution, run once for your user session:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

**Command Prompt (CMD):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Never commit `.env` or real API keys to version control.

---

## Running the Backend

### Windows Development

```powershell
python -m uvicorn app.main:app --reload
```

### Linux Production / Server Deployment

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set ENVIRONMENT=production, DEBUG=false, explicit CORS_ORIGINS, and AI API keys in .env
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

> In `ENVIRONMENT=production`, wildcard `CORS_ORIGINS=*` is blocked; set `CORS_ORIGINS` to your exact frontend origin(s), e.g. `https://ecovision.example.com`.

### Interactive API Documentation

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc
- **OpenAPI Schema:** http://127.0.0.1:8000/openapi.json
- **Frontend API Contract:** [API_DOCUMENTATION.md](API_DOCUMENTATION.md)

---

## API Endpoints

| Method | Endpoint | Status | Description |
| --- | --- | --- | --- |
| `GET` | `/` | Active | Root metadata and discovery URLs |
| `GET` | `/api/health` | Active | Service health and SQLite connectivity check |
| `POST` | `/api/waste/analyze` | Active | Classify waste image, return Smart Disposal Guide, and award 5 EcoPoints |
| `GET` | `/api/waste/history` | Active | Paginated classification history (`limit` default `20`, `offset` default `0`) |
| `GET` | `/api/ecopoints/summary` | Active | Total EcoPoints, activity count, recent activities, and breakdown |
| `POST` | `/api/ecopoints/activities` | Active | Record a validated sustainability activity and award EcoPoints |
| `GET` | `/api/analytics/summary` | Active | Real SQLite waste analytics, category distribution, and daily trends |
| `POST` | `/api/chat` | Active | EcoChat AI environmental & waste-sorting assistant (`1-2000` chars) |

### Testing

#### Run the complete automated test suite

```powershell
python -m pytest -v
```

#### Test endpoints with `curl.exe`

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/waste/analyze" -F "file=@path\to\waste_item.jpg"
curl.exe "http://127.0.0.1:8000/api/waste/history?limit=20&offset=0"
curl.exe "http://127.0.0.1:8000/api/ecopoints/summary"
curl.exe -X POST "http://127.0.0.1:8000/api/ecopoints/activities" -H "Content-Type: application/json" -d "{\"activity_type\":\"disposal_action\",\"description\":\"Recycled glass bottle\"}"
curl.exe "http://127.0.0.1:8000/api/analytics/summary"
curl.exe -X POST "http://127.0.0.1:8000/api/chat" -H "Content-Type: application/json" -d "{\"message\":\"How should I dispose of old AA batteries?\"}"
```
