from decimal import Decimal
from datetime import datetime, timezone, date
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import SessionLocal, init_db
from app.db.models import MarketPrice, IbjaRate, LocalRate
from app.core.config import settings

client = TestClient(app)

def setup_module():
    init_db()
    db = SessionLocal()
    # Seed sample records for test validation
    now = datetime.now(timezone.utc)
    if not db.query(MarketPrice).filter(MarketPrice.instrument == "XAU/USD").first():
        db.add(MarketPrice(
            instrument="XAU/USD",
            provider="TestProvider",
            market_type="GLOBAL_SPOT",
            currency="USD",
            unit="troy_ounce",
            price=Decimal("3670.50"),
            bid=Decimal("3670.00"),
            ask=Decimal("3671.00"),
            change_value=Decimal("5.50"),
            change_percent=Decimal("0.15"),
            is_indicative=False,
            is_stale=False,
            source_timestamp=now,
            received_timestamp=now,
        ))
    if not db.query(IbjaRate).first():
        db.add(IbjaRate(
            rate_date=date.today(),
            session="AM",
            metal="GOLD",
            purity="24K (999)",
            rate_per_10g=Decimal("102500.00"),
            official_source="IBJA Published Daily Benchmark",
        ))
    if not db.query(LocalRate).first():
        db.add(LocalRate(
            city="Chennai",
            dealer_name="T. Nagar Bullion Trade",
            metal="GOLD",
            purity="22K",
            buy_rate=Decimal("93800.00"),
            sell_rate=Decimal("95200.00"),
            unit="10g",
            quoted_at=now,
            verified=True,
        ))
    db.commit()
    db.close()

def test_get_markets_latest():
    res = client.get("/api/v1/markets/latest")
    assert res.status_code == 200
    data = res.json()
    assert "data_source" in data
    assert "latest_update_utc" in data

def test_get_candles():
    res = client.get("/api/v1/candles?instrument=XAU/USD&interval=1h")
    assert res.status_code == 200
    data = res.json()
    assert "candles" in data
    assert isinstance(data["candles"], list)

def test_get_ibja_latest():
    res = client.get("/api/v1/ibja/latest")
    assert res.status_code == 200
    assert isinstance(res.json(), list)

def test_get_local_rates():
    res = client.get("/api/v1/local-rates?city=Chennai")
    assert res.status_code == 200
    assert isinstance(res.json(), list)

def test_unauthorized_write_fails():
    res = client.post("/api/v1/alerts", json={
        "instrument": "XAU/USD",
        "target_price": "3700.00",
        "condition": "ABOVE",
    })
    # Must fail with 401 Unauthorized because write operations require X-Device-ID or X-API-Secret
    assert res.status_code == 401

def test_authorized_write_succeeds():
    res = client.post(
        "/api/v1/alerts",
        headers={"X-Device-ID": "test_device_12345"},
        json={
            "instrument": "XAU/USD",
            "target_price": "3700.00",
            "condition": "ABOVE",
            "device_id": "test_device_12345",
        },
    )
    assert res.status_code == 201
    assert res.json()["target_price"] == "3700.0000"
