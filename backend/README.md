# BJ JEWELLERS — Bullion Market Data Backend

A production-grade, secure FastAPI backend and market data ingestion pipeline for the **BJ JEWELLERS** Android application.

---

## 1. System Architecture

```
[GoldAPI.io / Metals.dev / GoldPrice.dev]
                    │
                    ▼  (Every 5 mins / On-Demand)
           FastAPI Ingestion Pipeline
                    │
           Normalize & Calculate (INR, 24K, 22K, 18K)
                    │
                    ▼
     PostgreSQL Database (`bj_jewellers`) [Managed in pgAdmin 4]
        (Auto-fallback to SQLite `bj_jewellers_dev.db`)
                    │
     ┌──────────────┴──────────────┐
     ▼                             ▼
REST Endpoints (/api/v1/...)   WebSocket (/ws/markets)
     │                             │
     └──────────────┬──────────────┘
                    ▼
          BJ JEWELLERS Android App
     (Retrofit + Coroutines + StateFlow + Offline Cache)
```

---

## 2. Prerequisites & Setup

### A. Python Environment
Python 3.12 is already configured with an isolated virtual environment at `backend/venv`.

To activate:
```powershell
cd "C:\goldrate bj jewellers app\backend"
.\venv\Scripts\Activate.ps1
```

To install/verify dependencies:
```powershell
pip install -r requirements.txt
```

### B. PostgreSQL & pgAdmin 4 Setup
The backend is configured to store all tick data, resampled candles, IBJA rates, local dealer rates, alerts, and purchases in PostgreSQL:

1. Open **pgAdmin 4**.
2. Connect to your local PostgreSQL server (port 5432).
3. Open the Query Tool and execute:
   ```sql
   -- Run contents of setup_db.sql
   CREATE DATABASE bj_jewellers;
   ```
   Or execute the complete schema script:
   `backend/setup_db.sql`
4. Update your PostgreSQL password in `backend/.env`:
   ```ini
   DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/bj_jewellers
   ```
   > **Note on Fallback Stability:** If PostgreSQL is temporarily stopping or credentials are not yet supplied in `.env`, the backend will automatically and seamlessly fall back to the local SQLite database (`backend/bj_jewellers_dev.db`) so development and testing never stall.

### C. Live Provider API Keys
Stored securely in `backend/.env` (excluded from git):
- **GoldAPI.io**: Real-time XAU/USD, XAG/USD, XAU/INR, and XAG/INR live rates with official gram fields.
- **Metals.dev**: Real-time precious metals quote and LBMA morning/evening benchmark fixes.
- **GoldPrice.dev**: High-frequency spot ticks.

---

## 3. Running the Server

Start the server listening on all network interfaces (`0.0.0.0`) so both Android emulators and local Wi-Fi physical phones can connect:

```powershell
cd "C:\goldrate bj jewellers app\backend"
.\venv\Scripts\uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

- **Interactive Swagger Documentation**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc Documentation**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
- **Health Check**: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

---

## 4. Database Migrations (Alembic)

Alembic is configured to track database migrations:

```powershell
cd "C:\goldrate bj jewellers app\backend"
# Run pending migrations
.\venv\Scripts\alembic upgrade head

# Generate a new migration after model changes
.\venv\Scripts\alembic revision --autogenerate -m "Description"
```

---

## 5. Automated Tests

Run the test suite verifying health, normalization formulas, and API endpoints:

```powershell
cd "C:\goldrate bj jewellers app\backend"
$env:ENABLE_BACKGROUND_COLLECTOR="false"
.\venv\Scripts\pytest
```

---

## 6. Android App Connection

1. **Android Emulator**:
   - The Android Emulator routes host `localhost` via special IP `10.0.2.2`.
   - The app's `NetworkClient` defaults to `http://10.0.2.2:8000/`.

2. **Physical Android Device (Over Wi-Fi)**:
   - Ensure your phone and development PC are connected to the same Wi-Fi network.
   - Find your PC's Wi-Fi IP address (run `ipconfig` in PowerShell, e.g. `192.168.1.100`).
   - Open **BJ JEWELLERS** app -> Navigate to **Settings** -> **Backend Server Connection**.
   - Enter `http://192.168.1.100:8000/` and tap **Apply & Test Connection**.
   - The app will display a green checkmark `✓ Connected: BJ JEWELLERS Market Backend` and immediately stream live market rates.
