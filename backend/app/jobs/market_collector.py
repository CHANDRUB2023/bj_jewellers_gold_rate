import asyncio
from datetime import datetime, timezone
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.core.config import settings
from app.core.logging import logger
from app.db.session import SessionLocal
from app.services.market_service import MarketService
from app.services.local_market_service import LocalMarketService
from app.services.candle_service import CandleService
from app.services.alert_service import AlertService
from app.api.routes.ws import manager

scheduler = AsyncIOScheduler()
market_service = MarketService()
local_market_service = LocalMarketService()
candle_service = CandleService()
alert_service = AlertService()

last_successful_collection: dict = {
    "XAU/USD": None,
    "XAG/USD": None,
    "XAU/INR": None,
    "XAG/INR": None,
    "MCX_GOLD": None,
    "MCX_SILVER": None,
    "IBJA_GOLD": None,
    "last_attempt": None,
    "quotes_inserted": 0,
    "last_error": None,
}

async def collect_market_data():
    now_utc = datetime.now(timezone.utc)
    last_successful_collection["last_attempt"] = now_utc.isoformat()
    logger.info(f"[COLLECTOR] Running scheduled market collection cycle at {now_utc.isoformat()}...")

    db = SessionLocal()
    quotes_count = 0
    try:
        # 1. Fetch direct INR spot rates from GoldAPI.io (XAU/INR and XAG/INR)
        inr_results = await market_service.fetch_and_store_inr_spot_rates(db)
        if inr_results.get("XAU/INR"):
            quotes_count += 1
            last_successful_collection["XAU/INR"] = inr_results["XAU/INR"].source_timestamp.isoformat()
            candle_service.record_tick_and_update_candles(db, inr_results["XAU/INR"])

        if inr_results.get("GOLD_24K_INR"):
            candle_service.record_tick_and_update_candles(db, inr_results["GOLD_24K_INR"])

        if inr_results.get("XAG/INR"):
            quotes_count += 1
            last_successful_collection["XAG/INR"] = inr_results["XAG/INR"].source_timestamp.isoformat()
            candle_service.record_tick_and_update_candles(db, inr_results["XAG/INR"])

        # 2. Fetch international bullion spot (XAU/USD and XAG/USD) - Do NOT break USD integration
        gold_spot = await market_service.fetch_and_store_live_quote(db, "XAU/USD")
        if gold_spot:
            quotes_count += 1
            last_successful_collection["XAU/USD"] = gold_spot.source_timestamp.isoformat()
            candle_service.record_tick_and_update_candles(db, gold_spot)
            alert_service.evaluate_alerts_against_quote(db, gold_spot)

        silver_spot = await market_service.fetch_and_store_live_quote(db, "XAG/USD")
        if silver_spot:
            quotes_count += 1
            last_successful_collection["XAG/USD"] = silver_spot.source_timestamp.isoformat()
            candle_service.record_tick_and_update_candles(db, silver_spot)
            alert_service.evaluate_alerts_against_quote(db, silver_spot)

        # 3. Fetch genuine MCX Authority Futures from Metals.dev
        mcx_res = await market_service.fetch_and_store_mcx_rates(db)
        if mcx_res.get("MCX_GOLD"):
            quotes_count += 1
            last_successful_collection["MCX_GOLD"] = mcx_res["MCX_GOLD"].source_timestamp.isoformat()
        if mcx_res.get("MCX_SILVER"):
            quotes_count += 1
            last_successful_collection["MCX_SILVER"] = mcx_res["MCX_SILVER"].source_timestamp.isoformat()

        # 4. Fetch genuine IBJA Authority Rates from Metals.dev
        ibja_res = await market_service.fetch_and_store_ibja_authority_rates(db)
        if ibja_res.get("IBJA_GOLD"):
            last_successful_collection["IBJA_GOLD"] = ibja_res["IBJA_GOLD"].verified_at.isoformat()

        # 5. Fetch genuine Coimbatore CJA rates (coimbatorejewellery.org)
        cbe_rates = await local_market_service.collect_and_store_coimbatore_rates(db)

        # 6. Fetch live physical bullion dealer quotes (slnbullion.com)
        dealer_rates = await local_market_service.collect_and_store_sln_physical_rates(db)

        last_successful_collection["quotes_inserted"] = quotes_count
        last_successful_collection["last_error"] = None
        logger.info(f"[COLLECTOR] Market cycle complete. Inserted {quotes_count} quotes, updated CJA and {len(dealer_rates)} physical dealer quotes.")

        # 7. Broadcast real price updates to connected Android clients
        g24 = market_service.get_latest_price(db, "GOLD_24K_INR")
        g22 = market_service.get_latest_price(db, "GOLD_22K_INR")
        silv = market_service.get_latest_price(db, "SILVER_1KG_INR")
        mcx_g = market_service.get_latest_price(db, "MCX_GOLD")
        mcx_s = market_service.get_latest_price(db, "MCX_SILVER")

        update_payload = {
            "gold_spot_usd": float(gold_spot.price) if gold_spot else None,
            "silver_spot_usd": float(silver_spot.price) if silver_spot else None,
            "gold_24k_10g_inr": float(g24.price) if g24 else None,
            "gold_22k_10g_inr": float(g22.price) if g22 else None,
            "silver_1kg_inr": float(silv.price) if silv else None,
            "mcx_gold_inr": float(mcx_g.price) if mcx_g else None,
            "mcx_silver_inr": float(mcx_s.price) if mcx_s else None,
            "coimbatore_22k_per_gram": float(cbe_rates.gold_22k_per_gram) if cbe_rates else None,
            "coimbatore_silver_per_gram": float(cbe_rates.silver_per_gram) if cbe_rates else None,
            "source": "GoldAPI.io, Metals.dev & Coimbatore CJA / SLN Bullion",
            "source_timestamp": g24.source_timestamp.isoformat() if g24 else now_utc.isoformat(),
        }
        await manager.broadcast_market_update(update_payload)

    except Exception as e:
        last_successful_collection["last_error"] = str(e)
        logger.error(f"[COLLECTOR] Error during market collection cycle: {e}")
    finally:
        db.close()

def start_collector():
    if not settings.ENABLE_BACKGROUND_COLLECTOR:
        logger.info("[COLLECTOR] Background market collector is disabled by configuration.")
        return

    if not scheduler.running:
        scheduler.add_job(
            collect_market_data,
            "interval",
            seconds=settings.MARKET_POLL_INTERVAL_SECONDS,
            id="poll_market_quotes",
            replace_existing=True,
        )
        scheduler.start()
        logger.info(f"[COLLECTOR] Started market collection scheduler (interval={settings.MARKET_POLL_INTERVAL_SECONDS}s).")

def shutdown_collector():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("[COLLECTOR] Market collection scheduler stopped.")
