# EcoVision AI — Frontend API Integration Guide

> **Base URL (Local Development):** `http://127.0.0.1:8000` (or `http://localhost:8000`)  
> **Swagger UI:** `/docs`  
> **ReDoc:** `/redoc`  
> **OpenAPI JSON:** `/openapi.json`

---

## Global Conventions

### CORS Origins (Development)
Configured for React + Vite development servers:
- `http://localhost:5173`
- `http://127.0.0.1:5173`
- `http://localhost:3000`
- `http://127.0.0.1:3000`

Allowed methods: `GET`, `POST`, `PUT`, `PATCH`, `DELETE`, `OPTIONS`  
Allowed headers: `Authorization`, `Content-Type`, `Accept`, `Origin`

### Timestamps & Image URLs
- All timestamps are serialized in UTC ISO-8601 format (e.g. `2026-11-26T00:55:00.123456Z`).
- All uploaded image references are returned as relative URLs under `/uploads/<filename>` (e.g. `/uploads/a1b2c3.jpg`). Prepend the backend base URL in the frontend (`${API_BASE_URL}${item.image_url}`).

### Standard Error Response Format
Every `4xx` / `5xx` error returns a consistent JSON object:

```json
{
  "error": "validation_error",
  "detail": "Request validation failed.",
  "status_code": 422,
  "path": "/api/chat",
  "extra": {
    "errors": []
  }
}
```

---

## 1. Health Check

### `GET /api/health`
Verifies backend availability and SQLite database connectivity.

- **Required Headers:** None (`Accept: application/json` optional)
- **Example Request:**
```http
GET /api/health HTTP/1.1
Host: localhost:8000
```
- **Example Response (`200 OK`):**
```json
{
  "status": "healthy",
  "app_name": "EcoVision AI",
  "version": "0.1.0",
  "environment": "development",
  "database": "connected",
  "timestamp": "2026-11-26T00:55:00.123456Z"
}
```
- **Error Responses:**
  - `500 Internal Server Error` (`database_error`): SQLite connectivity check failed.

---

## 2. Waste Image Classification

### `POST /api/waste/analyze`
Validates an uploaded image (`.jpg`, `.jpeg`, `.png`, `.webp`, max **5 MB**), runs the Hugging Face ViT waste classifier, returns structured **Smart Disposal Guide** data, saves the record to SQLite, and awards **5 EcoPoints**.

- **Request Format:** `multipart/form-data`
  - **Form field:** `file` (required binary image file)
  - **Optional query parameter:** `user_id` (`integer`, defaults to the `eco_demo` user if omitted)
- **Required Headers:**
  - Do **not** manually set `Content-Type: multipart/form-data` in `fetch` when sending `FormData`—let the browser set `Content-Type` with the multipart boundary automatically.
- **Example Request (React / `fetch`):**
```javascript
const formData = new FormData();
formData.append("file", selectedFile); // File from <input type="file" />

const res = await fetch(`${API_BASE_URL}/api/waste/analyze`, {
  method: "POST",
  body: formData,
});
```
- **Example Response (`200 OK`):**
```json
{
  "analysis_id": 1,
  "predicted_category": "Plastic",
  "raw_label": "plastic",
  "confidence": 0.9412,
  "is_confident": true,
  "confidence_message": "Identified as Plastic with 94.1% confidence.",
  "is_recyclable": true,
  "disposal_instructions": "Empty and rinse rigid plastic bottles, jugs, and tubs before placing them in recycling...",
  "disposal_guide": {
    "category_name": "Plastic",
    "recycling_status": "Recyclable (check resin code & local rules)",
    "is_recyclable": true,
    "disposal_instructions": "Empty and rinse rigid plastic bottles, jugs, and tubs before placing them in recycling...",
    "preparation_steps": [
      "Empty remaining liquids or food residue.",
      "Lightly rinse and shake dry to avoid contaminating paper in single-stream bins.",
      "Check the recycling symbol and local municipal list for accepted plastic types."
    ],
    "environmental_impact": "Properly sorting clean rigid plastics supports material recovery and reduces plastic litter that can persist in waterways and ecosystems.",
    "safety_warnings": [
      "Do not recycle containers that held motor oil, pesticides, or hazardous chemicals in standard household bins."
    ],
    "suggested_bin": "Plastic / Mixed Recycling Bin (for accepted rigid plastics)"
  },
  "image_url": "/uploads/7415814de32d41deb6410c196a79f0ab.jpg",
  "points_awarded": 5,
  "total_eco_points": 5,
  "created_at": "2026-11-26T00:55:00.123456Z"
}
```
- **Low-Confidence Behavior (`200 OK`):** When `confidence < 0.55`, `is_confident` is `false`, `is_recyclable` is `false`, `predicted_category` is `"Uncertain (closest match: ...)"`, and `disposal_guide` advises manual verification instead of guessing.
- **Error Responses:**
  - `400 Bad Request` (`unsupported_file_type` / `corrupted_image` / `invalid_file`): Unsupported extension/MIME or corrupted/empty image.
  - `404 Not Found` (`not_found`): Explicit `user_id` does not exist.
  - `413 Content Too Large` (`file_too_large`): Image exceeds 5 MB.
  - `500 Internal Server Error` (`classification_error` / `database_error`): Inference or database persistence failure.
  - `503 Service Unavailable` (`model_unavailable`): Pretrained ViT model could not be loaded.

---

## 3. Waste Analysis History

### `GET /api/waste/history`
Returns paginated classification history ordered from newest to oldest.

- **Query Parameters:**
  - `limit` (`integer`, default `20`, range `1–100`)
  - `offset` (`integer`, default `0`, `>= 0`)
- **Required Headers:** None
- **Example Request:**
```http
GET /api/waste/history?limit=20&offset=0 HTTP/1.1
Host: localhost:8000
```
- **Example Response (`200 OK`):**
```json
{
  "total": 1,
  "limit": 20,
  "offset": 0,
  "items": [
    {
      "analysis_id": 1,
      "predicted_category": "Plastic",
      "confidence": 0.9412,
      "is_confident": true,
      "is_recyclable": true,
      "disposal_instructions": "Empty and rinse rigid plastic bottles...",
      "image_url": "/uploads/7415814de32d41deb6410c196a79f0ab.jpg",
      "created_at": "2026-11-26T00:55:00.123456Z"
    }
  ]
}
```
- **Error Responses:**
  - `422 Unprocessable Content` (`validation_error`): Invalid `limit` or `offset`.
  - `500 Internal Server Error` (`database_error`): Database query failure.

---

## 4. EcoPoints Summary

### `GET /api/ecopoints/summary`
Returns total EcoPoints, activity count, recent activities, and per-type breakdown from SQLite.

- **Query Parameters:**
  - `user_id` (`integer`, optional — defaults to `eco_demo`)
  - `limit` (`integer`, default `10`, range `1–50`)
- **Required Headers:** None
- **Example Request:**
```http
GET /api/ecopoints/summary?limit=10 HTTP/1.1
Host: localhost:8000
```
- **Example Response (`200 OK`):**
```json
{
  "user_id": 1,
  "username": "eco_demo",
  "total_points": 15,
  "total_activities": 2,
  "recent_activities": [
    {
      "id": 2,
      "user_id": 1,
      "activity_type": "disposal_action",
      "points": 10,
      "description": "Rinsed and placed bottle in blue recycling bin",
      "reference_id": "disposal-1",
      "created_at": "2026-11-26T00:56:00.000000Z"
    },
    {
      "id": 1,
      "user_id": 1,
      "activity_type": "waste_analysis",
      "points": 5,
      "description": "Completed waste image analysis #1 (Plastic).",
      "reference_id": "waste_analysis:1",
      "created_at": "2026-11-26T00:55:00.123456Z"
    }
  ],
  "activity_breakdown": [
    {
      "activity_type": "disposal_action",
      "count": 1,
      "total_points": 10
    },
    {
      "activity_type": "waste_analysis",
      "count": 1,
      "total_points": 5
    }
  ]
}
```
- **Error Responses:**
  - `404 Not Found` (`not_found`): Explicit `user_id` does not exist.
  - `500 Internal Server Error` (`database_error`).

---

## 5. Record EcoPoints Activity

### `POST /api/ecopoints/activities`
Records a sustainability activity and awards backend-calculated points (`waste_analysis`: `5`, `disposal_action`: `10`, `campus_waste_report`: `15`). Client-supplied `points` fields are rejected.

- **Request Format:** `application/json`
- **Required Headers:** `Content-Type: application/json`
- **Example Request:**
```json
{
  "activity_type": "disposal_action",
  "description": "Rinsed and placed bottle in blue recycling bin",
  "reference_id": "disposal-1"
}
```
- **Example Response (`201 Created`):**
```json
{
  "id": 2,
  "user_id": 1,
  "activity_type": "disposal_action",
  "points": 10,
  "description": "Rinsed and placed bottle in blue recycling bin",
  "reference_id": "disposal-1",
  "created_at": "2026-11-26T00:56:00.000000Z"
}
```
- **Error Responses:**
  - `400 Bad Request` (`invalid_activity_type`): Unsupported `activity_type`.
  - `404 Not Found` (`not_found`): Explicit `user_id` does not exist.
  - `409 Conflict` (`duplicate_activity`): Duplicate `reference_id` or identical activity within the 60s cooldown window.
  - `422 Unprocessable Content` (`validation_error`): Empty fields or forbidden extra fields such as `points`.
  - `500 Internal Server Error` (`database_error`).

---

## 6. Waste Analytics Summary

### `GET /api/analytics/summary`
Computes real waste sorting statistics from stored `WasteAnalysis` rows. Uncertain predictions are excluded from `recyclable_percentage`.

- **Query Parameters:**
  - `recent_limit` (`integer`, default `10`, range `1–50`)
- **Required Headers:** None
- **Example Request:**
```http
GET /api/analytics/summary?recent_limit=10 HTTP/1.1
Host: localhost:8000
```
- **Example Response (`200 OK`):**
```json
{
  "total_analyses": 4,
  "category_distribution": [
    { "category": "Plastic", "count": 2, "percentage": 50.0 },
    { "category": "General Trash", "count": 1, "percentage": 25.0 },
    { "category": "Uncertain (closest match: Paper)", "count": 1, "percentage": 25.0 }
  ],
  "recyclable_count": 2,
  "non_recyclable_count": 1,
  "uncertain_count": 1,
  "recyclable_percentage": 66.67,
  "recent_analyses": [
    {
      "analysis_id": 4,
      "predicted_category": "Plastic",
      "confidence": 0.9412,
      "is_confident": true,
      "is_recyclable": true,
      "disposal_instructions": "Empty and rinse rigid plastic bottles...",
      "image_url": "/uploads/7415814de32d41deb6410c196a79f0ab.jpg",
      "created_at": "2026-11-26T00:55:00.123456Z"
    }
  ],
  "daily_analysis_trend": [
    {
      "date": "2026-11-26",
      "count": 4,
      "recyclable_count": 2,
      "non_recyclable_count": 1,
      "uncertain_count": 1
    }
  ],
  "prediction_note": "Statistics reflect AI model predictions stored in SQLite and exclude uncertain predictions from recyclable_percentage. Actual recycling outcomes depend on local municipal rules and item cleanliness."
}
```
- **Error Responses:**
  - `422 Unprocessable Content` (`validation_error`): Invalid `recent_limit`.
  - `500 Internal Server Error` (`database_error`).

---

## 7. EcoChat AI Assistant

### `POST /api/chat`
Sends a user question (`1–2000` characters) to the configured environmental AI provider (`gemini` or `mistral`).

- **Request Format:** `application/json`
- **Required Headers:** `Content-Type: application/json`
- **Example Request:**
```json
{
  "message": "How should I dispose of old AA batteries?"
}
```
- **Example Response (`200 OK`):**
```json
{
  "reply": "Batteries should never go into household trash or curbside recycling. Tape exposed terminals if needed and take them to an authorized battery or e-waste drop-off point, as local collection options vary.",
  "model": "gemini-2.5-flash",
  "provider": "gemini"
}
```
- **Error Responses:**
  - `422 Unprocessable Content` (`validation_error`): Empty, whitespace-only, missing, or `> 2000` character message.
  - `503 Service Unavailable` (`ai_provider_unavailable`): API key not configured, provider unreachable, or upstream error.
  - `504 Gateway Timeout` (`ai_provider_timeout`): AI provider exceeded `CHAT_TIMEOUT_SECONDS`.

---

## 8. Static Uploaded Images

### `GET /uploads/{filename}`
Serves validated images stored inside `backend/uploads/`. Path traversal attempts (e.g. `..`) are rejected by Starlette `StaticFiles` (`404`).
