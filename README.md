# KisanVani

**KisanVani** is a voice-first, mobile-first web application that tells Indian farmers today's mandi (agricultural market) prices in **English**, **Hindi**, and **Telugu**.

A farmer taps the microphone button (or types), asks *"Tomato price in Hyderabad today?"*, and immediately receives:
- Today's **Min / Max / Modal** price in ₹ per quintal
- A **7-day price trend chart**
- Actionable sell/wait **market advice** (`Sell today`, `Wait 2-3 days`, or `Price stable`) with a guidance disclaimer
- Spoken audio playback in the chosen language (`< 25` words)
- A **5-market comparison table** highlighting the highest-paying mandi
- Query history persisted in SQLite, plus a **Twilio phone IVR** webhook

---

## Quick Start (3 Lines)

```bash
cp .env.example .env
docker compose up --build
# Open http://localhost:3000 in your browser
```

> **Zero-Key Mode:** You do **not** need to fill in `.env` (or even create `.env`) to run KisanVani. The entire app boots and runs end-to-end with zero secret keys.

---

## Environment Variables

| Variable | Required | Default | Purpose |
| --- | --- | --- | --- |
| `DATA_GOV_API_KEY` | No | `""` | API key for data.gov.in Agmarknet daily mandi prices API |
| `LLM_API_KEY` | No | `""` | OpenAI-compatible API key for natural-language intent extraction |
| `LLM_BASE_URL` | No | `https://api.openai.com/v1` | Base URL for LLM chat completions endpoint |
| `LLM_MODEL` | No | `gpt-4o-mini` | Model name passed to the LLM endpoint |
| `TWILIO_ACCOUNT_SID` | No | `""` | Twilio Account SID for `/api/voice/twilio` IVR webhook |
| `TWILIO_AUTH_TOKEN` | No | `""` | Twilio Auth Token for phone call webhook |
| `TWILIO_PHONE_NUMBER` | No | `""` | Twilio virtual phone number |
| `DB_PATH` | No | `/app/storage/kisanvani.db` | SQLite database file path (6h price cache + query history) |

---

## Fallback Behavior (When Keys Are Missing or APIs Fail)

| Feature | With Key Configured | Without Key or On Failure | UI Indicator |
| --- | --- | --- | --- |
| **Mandi Prices** (`GET /api/prices`) | Fetches live data from data.gov.in Agmarknet with retry/timeout, cached 6 hours in SQLite | Serves `backend/data/sample_prices.json` (79 records, 5 states, 15 crops, 7-day history) | `Data: Demo` badge + `"Demo data: key not set"` banner |
| **Intent Extraction** (`POST /api/query`) | Calls configured LLM with strict JSON output; falls back to rules on error | Rule-based multilingual matcher (30 crops × 20 markets in EN/HI/TE) | `Intent: Rules` badge + `"LLM key not set, using basic matching"` banner |
| **Phone IVR** (`POST /api/voice/twilio`) | Returns TwiML `<Gather input="speech">` and `<Say>` using the query pipeline | Returns HTTP `503` `{"status": "key not set"}` | `Phone line: key not set` badge & banner |

---

## Architecture

```text
+-----------------------------------------------------------------------+
|                    Browser (Mobile-First React UI)                    |
|  Web Speech API (en-IN / hi-IN / te-IN) + SpeechSynthesis + SVG Chart |
+-----------------------------------+-----------------------------------+
                                    | HTTP :3000
                                    v
+-----------------------------------------------------------------------+
|                        Nginx Container (:3000)                        |
|        Serves static Vite build  |  Proxies /api/* -> backend:8000    |
+-----------------------------------+-----------------------------------+
                                    |
                                    v
+-----------------------------------------------------------------------+
|                   FastAPI Backend Container (:8000)                   |
|                                                                       |
|  /api/health       -> live vs demo/rules/key-not-set status           |
|  /api/query        -> LLM JSON extractor -> fallback 30x20 rule dict  |
|  /api/prices       -> 6h SQLite cache -> data.gov.in -> sample JSON   |
|  /api/compare      -> top 5 markets sorted descending by modal price  |
|  /api/history      -> last 10 queries in SQLite                       |
|  /api/voice/twilio -> TwiML <Gather>/<Say> (or 503 if unconfigured)   |
+-------------------+-------------------------------+-------------------+
                    |                               |
                    v                               v
      +---------------------------+   +---------------------------------+
      | SQLite (kisanvani_db vol) |   | Optional External APIs          |
      | - price_cache (6h TTL)    |   | - data.gov.in Agmarknet         |
      | - query_history (last 10) |   | - OpenAI-compatible LLM         |
      +---------------------------+   | - Twilio Programmable Voice     |
                                      +---------------------------------+
```

---

## Running Tests Locally

```bash
cd backend
pip install -r requirements.txt
pytest -v
```

---

## 3-Minute Demo Video Script

- **0:00 – 0:30 | Problem & Zero-Key Boot:** Show terminal running `docker compose up` with **no `.env` file**. Open `http://localhost:3000`. Point out the header badges (`Data: Demo`, `Intent: Rules`, `Phone line: key not set`) proving zero crashes without secrets.
- **0:30 – 1:15 | Voice & Text Query (English):** Tap the big green microphone button (or type `"Tomato price in Hyderabad today?"`). Show the spoken `< 25`-word answer, the ₹/quintal Modal/Min/Max cards, the 7-day SVG trend chart, and the `"Sell today"` advice with the guidance disclaimer.
- **1:15 – 1:50 | Multilingual Switch (Hindi & Telugu):** Switch language to **हिन्दी** and tap a Hindi chip (`"नासिक में प्याज का भाव"`), then switch to **తెలుగు** (`"గుంటూరులో మిర్చి ధర"`). Highlight translated labels, advice (`Wait 2-3 days` / `Sell today`), and SpeechSynthesis playback + Stop button.
- **1:50 – 2:30 | Market Comparison & History:** Scroll to the **Compare 5 Nearest Markets** table showing the highest-paying mandi highlighted with a **Best Price** badge. Show the **Recent Queries** panel persisted in SQLite and click an item to reload it.
- **2:30 – 3:00 | Error Resilience & Live Upgrade Path:** Enter `"xyz"` to demonstrate the friendly `"No price found for this crop today"` message. Briefly show `.env.example` and explain how adding `DATA_GOV_API_KEY`, `LLM_API_KEY`, and Twilio keys upgrades the same pipeline to live Agmarknet data, LLM parsing, and feature-phone voice calls.
