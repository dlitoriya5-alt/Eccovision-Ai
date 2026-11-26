# EcoVision AI — Frontend

> **See Waste. Make Change.**

React + Vite environmental-tech dashboard for **EcoVision AI**, connected to the FastAPI backend.

---

## Tech Stack

- **React 18** + **Vite**
- **React Router** (`react-router-dom`)
- **Axios** (`src/api/client.js`, `src/api/ecovisionApi.js`)
- **Recharts** (category distribution & daily trend charts)
- **Lucide React** (icons)
- **Tailwind CSS**

---

## Pages & Features

1. **Dashboard (`/`)**: Live KPIs, waste category distribution chart, daily analysis trend, recent analyses, and quick scan CTA.
2. **AI Waste Scanner (`/scanner`)**: Drag-and-drop or browse image upload (JPG, JPEG, PNG, WEBP, max 5 MB), preview, scan animation, real ViT classification, low-confidence warning, EcoPoints badge, and Smart Disposal Guide.
3. **Waste History (`/history`)**: Paginated classification history (`limit` & `offset`) with image thumbnails, confidence scores, and timestamps.
4. **EcoPoints (`/ecopoints`)**: Live EcoPoints summary, activity breakdown, recent activity feed, and validated activity submission form (`disposal_action`, `campus_waste_report`).
5. **Analytics (`/analytics`)**: Real SQLite analytics with Recharts bar/pie/stacked-trend charts and transparent prediction notes.
6. **EcoChat (`/chat`)**: Environmental AI assistant chat UI connected to `POST /api/chat` with suggested questions, Enter-to-send, and friendly `503` guidance when a backend LLM API key is not configured.

---

## Setup Instructions (Windows)

### 1. Ensure the Backend is Running

In a separate terminal:

```powershell
cd "c:\Users\HP\Desktop\EcoVision AI\backend"
python -m uvicorn app.main:app --reload
```

### 2. Install Frontend Dependencies

```powershell
cd "c:\Users\HP\Desktop\EcoVision AI\frontend"
Copy-Item .env.example .env
npm install
```

### 3. Start the Frontend Development Server

```powershell
npm run dev
```

Open **http://localhost:5173** (or `http://127.0.0.1:5173`) in your browser.

### 4. Production Build

```powershell
npm run build
```

---

## Environment Variables

Defined in `.env.example`:

- `VITE_API_BASE_URL` — Base URL of the FastAPI backend (default: `http://localhost:8000`)
