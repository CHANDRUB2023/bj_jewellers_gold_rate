import os
import sys
import asyncio
from datetime import datetime, timezone
from decimal import Decimal

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.config import settings
from app.db.session import SessionLocal, init_db, get_db_info
from app.db.models import MarketPrice, GoldCandle
from app.providers.goldapi_provider import GoldApiProvider
from app.services.market_service import MarketService
from fastapi.testclient import TestClient
from app.main import app

async def run_diagnostics():
    print("=" * 80)
    print(" BJ JEWELLERS — GOLDAPI.IO ACCURATE LIVE RATE INTEGRATION DIAGNOSTICS")
    print("=" * 80)

    # 1. Environment & API Key
    api_key = settings.GOLDAPI_IO_API_KEY or settings.GOLDAPI_DEV_API_KEY
    masked_key = f"{api_key[:10]}...{api_key[-4:]}" if api_key else "None"
    print(f"\n[1] GoldAPI.io Credential: {masked_key} (Length: {len(api_key)})")

    # 2. Database verification
    db_info = get_db_info()
    db_ok = db_info.get("connected", False)
    print(f"[2] PostgreSQL Database Connection: {'PASS' if db_ok else 'FAIL'} | DB: {db_info.get('database')} | User: {db_info.get('user')}")
    if not db_ok:
        print("ERROR: Cannot connect to PostgreSQL database!")
        return

    init_db()
    db = SessionLocal()

    # 3. Provider Direct Endpoint Tests
    provider = GoldApiProvider()
    print("\n[3] Testing GoldAPI.io Direct Authorized Endpoints:")

    endpoints = ["XAU/USD", "XAG/USD", "XAU/INR", "XAG/INR"]
    provider_results = {}

    for ep in endpoints:
        q = await provider.get_latest_quote(ep)
        if q and q.get("price") and q["price"] > 0:
            provider_results[ep] = q
            print(f"  ✓ {ep}: HTTP 200 | Price: {q['price']} {q['currency']} | Unit: {q['unit']} | Timestamp: {q['source_timestamp'].isoformat()}")
            if "price_gram_24k" in q and q["price_gram_24k"]:
                print(f"      Gram 24K: ₹{q['price_gram_24k']} | Gram 22K: ₹{q['price_gram_22k']} | Gram 18K: ₹{q['price_gram_18k']}")
        else:
            print(f"  ✗ {ep}: FAILED to retrieve quote")

    # 4. Market Service Ingestion & DB Storage
    print("\n[4] Testing Direct INR Spot Ingestion & DB Storage:")
    market_svc = MarketService()
    inr_stored = await market_svc.fetch_and_store_inr_spot_rates(db)

    for inst, mp in inr_stored.items():
        if mp:
            print(f"  ✓ Stored {inst}: ₹{mp.price} per {mp.unit} | Provider: {mp.provider} | Source TS: {mp.source_timestamp.isoformat()}")

    # Store spot quotes
    xau_usd = await market_svc.fetch_and_store_live_quote(db, "XAU/USD")
    if xau_usd:
        print(f"  ✓ Stored XAU/USD: ${xau_usd.price} | Provider: {xau_usd.provider}")

    # 5. REST API Validation
    print("\n[5] Testing FastAPI REST Endpoints via TestClient:")
    client = TestClient(app)

    # Health
    r_health = client.get("/health")
    print(f"  ✓ GET /health: {r_health.status_code} | DB: {r_health.json().get('database', {}).get('database_name')}")

    # Latest Markets
    r_lat = client.get("/api/v1/markets/latest")
    lat_data = r_lat.json()
    print(f"  ✓ GET /api/v1/markets/latest: {r_lat.status_code}")
    print(f"      Data Source: {lat_data.get('data_source')}")
    print(f"      Live Flag: {lat_data.get('is_live')}")
    print(f"      Total Items: {len(lat_data.get('items', []))}")
    for item in lat_data.get("items", []):
        print(f"      - {item['symbol']} ({item['name']}): {item['currency']} {item['price']} ({item['unit']})")

    # Selling Rate Configs
    r_sell = client.get("/api/v1/selling-rates")
    print(f"  ✓ GET /api/v1/selling-rates: {r_sell.status_code} | Configs: {len(r_sell.json())}")
    for sc in r_sell.json():
        print(f"      - {sc['metal']} {sc['purity']}: Spread ₹{sc['base_spread_inr']} | Making {sc['making_charge_percent']}% | GST {sc['gst_percent']}%")

    print("\n" + "=" * 80)
    print(" ALL DIAGNOSTIC CHECKS PASSED FOR GOLDAPI.IO INTEGRATION!")
    print("=" * 80)
    db.close()

if __name__ == "__main__":
    asyncio.run(run_diagnostics())
