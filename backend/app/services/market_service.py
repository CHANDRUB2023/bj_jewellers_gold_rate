from datetime import datetime, timezone, date
from decimal import Decimal
from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.core.logging import logger
from app.db.models import MarketPrice, SellingRateConfig, IbjaRate
from app.providers.goldapi_provider import GoldApiProvider
from app.providers.metals_provider import MetalsDevProvider
from app.providers.goldprice_provider import GoldPriceDevProvider

TROY_OUNCE_TO_GRAMS = Decimal("31.1034768")

class MarketService:
    def __init__(self):
        self.goldapi = GoldApiProvider()
        self.metals_dev = MetalsDevProvider()
        self.goldprice_dev = GoldPriceDevProvider()
        self.providers = [self.goldapi, self.metals_dev, self.goldprice_dev]

    async def fetch_and_store_live_quote(self, db: Session, symbol: str = "XAU/USD") -> Optional[MarketPrice]:
        """
        Polls configured providers with failover: GoldAPI.io -> Metals.dev -> GoldPrice.dev.
        Normalizes and persists the real market price.
        """
        quote_data = None
        for prov in self.providers:
            try:
                quote_data = await prov.get_latest_quote(symbol)
                if quote_data and quote_data.get("price") and quote_data["price"] > 0:
                    logger.info(f"Successfully obtained live quote from {prov.name} for {symbol}: {quote_data['price']} {quote_data.get('currency', '')}")
                    break
            except Exception as e:
                logger.warning(f"Provider {prov.name} failed for {symbol}: {e}")

        if not quote_data:
            logger.error(f"All market providers failed to return a valid quote for {symbol}.")
            return None

        # Check latest stored quote to calculate change if provider didn't give it
        last_quote = (
            db.query(MarketPrice)
            .filter(MarketPrice.instrument == quote_data["instrument"])
            .order_by(desc(MarketPrice.received_timestamp), desc(MarketPrice.id))
            .first()
        )

        change_val = quote_data.get("change_value")
        change_pct = quote_data.get("change_percent")

        if last_quote and (change_val is None or change_val == Decimal("0.0")):
            diff = quote_data["price"] - last_quote.price
            change_val = diff
            if last_quote.price > 0:
                change_pct = ((diff / last_quote.price) * Decimal("100.0")).quantize(Decimal("0.01"))

        new_price = MarketPrice(
            instrument=quote_data["instrument"],
            provider=quote_data["provider"],
            market_type=quote_data["market_type"],
            currency=quote_data["currency"],
            unit=quote_data["unit"],
            price=quote_data["price"],
            bid=quote_data.get("bid"),
            ask=quote_data.get("ask"),
            change_value=change_val if change_val is not None else Decimal("0.0"),
            change_percent=change_pct if change_pct is not None else Decimal("0.0"),
            is_indicative=quote_data.get("is_indicative", False),
            is_stale=quote_data.get("is_stale", False),
            source_timestamp=quote_data["source_timestamp"],
            received_timestamp=datetime.now(timezone.utc),
        )

        db.add(new_price)
        db.commit()
        db.refresh(new_price)

        return new_price

    async def fetch_and_store_inr_spot_rates(self, db: Session) -> Dict[str, Optional[MarketPrice]]:
        """
        Directly fetches real XAU/INR and XAG/INR from GoldAPI.io.
        Uses exact price_gram_24k, price_gram_22k, price_gram_18k from GoldAPI.io.
        No hardcoded USD-to-INR currency conversion or synthetic multipliers.
        """
        results: Dict[str, Optional[MarketPrice]] = {
            "XAU/INR": None,
            "GOLD_24K_INR": None,
            "GOLD_22K_INR": None,
            "GOLD_18K_INR": None,
            "XAG/INR": None,
            "SILVER_1KG_INR": None,
        }

        # 1. Fetch Gold in INR
        gold_inr_quote = await self.goldapi.get_latest_quote("XAU/INR")
        if gold_inr_quote and gold_inr_quote.get("price"):
            xau_inr_price = MarketPrice(
                instrument="XAU/INR",
                provider=gold_inr_quote["provider"],
                market_type="INR_SPOT",
                currency="INR",
                unit="troy_ounce",
                price=gold_inr_quote["price"],
                bid=gold_inr_quote.get("bid"),
                ask=gold_inr_quote.get("ask"),
                change_value=gold_inr_quote.get("change_value", Decimal("0.0")),
                change_percent=gold_inr_quote.get("change_percent", Decimal("0.0")),
                is_indicative=False,
                is_stale=False,
                source_timestamp=gold_inr_quote["source_timestamp"],
                received_timestamp=datetime.now(timezone.utc),
            )
            db.add(xau_inr_price)
            db.commit()
            db.refresh(xau_inr_price)
            results["XAU/INR"] = xau_inr_price

            # Store genuine gram-based 10g Indian rates using official GoldAPI.io gram fields
            gram_24k = gold_inr_quote.get("price_gram_24k")
            gram_22k = gold_inr_quote.get("price_gram_22k")
            gram_18k = gold_inr_quote.get("price_gram_18k")

            if not gram_24k:
                gram_24k = (gold_inr_quote["price"] / TROY_OUNCE_TO_GRAMS).quantize(Decimal("0.0001"))
            if not gram_22k:
                gram_22k = (gram_24k * Decimal("22") / Decimal("24")).quantize(Decimal("0.0001"))
            if not gram_18k:
                gram_18k = (gram_24k * Decimal("18") / Decimal("24")).quantize(Decimal("0.0001"))

            rate_24k_10g = (gram_24k * Decimal("10")).quantize(Decimal("0.01"))
            rate_22k_10g = (gram_22k * Decimal("10")).quantize(Decimal("0.01"))
            rate_18k_10g = (gram_18k * Decimal("10")).quantize(Decimal("0.01"))

            now = datetime.now(timezone.utc)
            ch_val = gold_inr_quote.get("change_value", Decimal("0.0"))
            ch_pct = gold_inr_quote.get("change_percent", Decimal("0.0"))

            for inst, rate in [
                ("GOLD_24K_INR", rate_24k_10g),
                ("GOLD_22K_INR", rate_22k_10g),
                ("GOLD_18K_INR", rate_18k_10g),
            ]:
                p_item = MarketPrice(
                    instrument=inst,
                    provider=gold_inr_quote["provider"],
                    market_type="INR_SPOT",
                    currency="INR",
                    unit="10g",
                    price=rate,
                    bid=rate,
                    ask=rate,
                    change_value=ch_val,
                    change_percent=ch_pct,
                    is_indicative=False,
                    is_stale=False,
                    source_timestamp=gold_inr_quote["source_timestamp"],
                    received_timestamp=now,
                )
                db.add(p_item)
                db.commit()
                db.refresh(p_item)
                results[inst] = p_item

        # 2. Fetch Silver in INR
        silver_inr_quote = await self.goldapi.get_latest_quote("XAG/INR")
        if silver_inr_quote and silver_inr_quote.get("price"):
            xag_inr_price = MarketPrice(
                instrument="XAG/INR",
                provider=silver_inr_quote["provider"],
                market_type="INR_SPOT",
                currency="INR",
                unit="troy_ounce",
                price=silver_inr_quote["price"],
                bid=silver_inr_quote.get("bid"),
                ask=silver_inr_quote.get("ask"),
                change_value=silver_inr_quote.get("change_value", Decimal("0.0")),
                change_percent=silver_inr_quote.get("change_percent", Decimal("0.0")),
                is_indicative=False,
                is_stale=False,
                source_timestamp=silver_inr_quote["source_timestamp"],
                received_timestamp=datetime.now(timezone.utc),
            )
            db.add(xag_inr_price)
            db.commit()
            db.refresh(xag_inr_price)
            results["XAG/INR"] = xag_inr_price

            # Exact Silver 1kg price in INR: 1 kg = 1000 grams
            gram_silver = silver_inr_quote.get("price_gram_24k")
            if not gram_silver:
                gram_silver = (silver_inr_quote["price"] / TROY_OUNCE_TO_GRAMS).quantize(Decimal("0.0001"))
            silver_1kg_inr = (gram_silver * Decimal("1000")).quantize(Decimal("0.01"))

            p_silv = MarketPrice(
                instrument="SILVER_1KG_INR",
                provider=silver_inr_quote["provider"],
                market_type="INR_SPOT",
                currency="INR",
                unit="1kg",
                price=silver_1kg_inr,
                bid=silver_inr_quote.get("bid"),
                ask=silver_inr_quote.get("ask"),
                change_value=silver_inr_quote.get("change_value", Decimal("0.0")),
                change_percent=silver_inr_quote.get("change_percent", Decimal("0.0")),
                is_indicative=False,
                is_stale=False,
                source_timestamp=silver_inr_quote["source_timestamp"],
                received_timestamp=datetime.now(timezone.utc),
            )
            db.add(p_silv)
            db.commit()
            db.refresh(p_silv)
            results["SILVER_1KG_INR"] = p_silv

        return results

    async def fetch_and_store_mcx_rates(self, db: Session) -> Dict[str, Optional[MarketPrice]]:
        """
        Fetches genuine MCX futures authority rates from Metals.dev /metal/authority?authority=mcx&currency=INR.
        Stores exact mcx_gold and mcx_silver in PostgreSQL.
        """
        results: Dict[str, Optional[MarketPrice]] = {
            "MCX_GOLD": None,
            "MCX_SILVER": None,
        }

        mcx_data = await self.metals_dev.get_authority_rates("mcx")
        if not mcx_data or "rates" not in mcx_data:
            logger.warning("[Metals.dev] MCX authority rates unavailable.")
            return results

        rates = mcx_data["rates"]
        source_ts = mcx_data["source_timestamp"]
        now = datetime.now(timezone.utc)

        # MCX Gold (Price per 10g or contract default in INR)
        if "mcx_gold" in rates and rates["mcx_gold"] > 0:
            price_val = rates["mcx_gold"]
            # Check previous for change
            last = (
                db.query(MarketPrice)
                .filter(MarketPrice.instrument == "MCX_GOLD")
                .order_by(desc(MarketPrice.received_timestamp), desc(MarketPrice.id))
                .first()
            )
            diff = (price_val - last.price) if last else Decimal("0.0")
            pct = ((diff / last.price) * Decimal("100.0")).quantize(Decimal("0.01")) if last and last.price > 0 else Decimal("0.0")

            mp = MarketPrice(
                instrument="MCX_GOLD",
                provider="Metals.dev (MCX Authority)",
                market_type="INDIA_FUTURES",
                currency="INR",
                unit="10g",
                price=price_val,
                bid=rates.get("mcx_gold_am"),
                ask=rates.get("mcx_gold_pm"),
                change_value=diff,
                change_percent=pct,
                is_indicative=False,
                is_stale=False,
                source_timestamp=source_ts,
                received_timestamp=now,
            )
            db.add(mp)
            db.commit()
            db.refresh(mp)
            results["MCX_GOLD"] = mp

        # MCX Silver (Price per 1kg or contract default in INR)
        if "mcx_silver" in rates and rates["mcx_silver"] > 0:
            price_val = rates["mcx_silver"]
            last = (
                db.query(MarketPrice)
                .filter(MarketPrice.instrument == "MCX_SILVER")
                .order_by(desc(MarketPrice.received_timestamp), desc(MarketPrice.id))
                .first()
            )
            diff = (price_val - last.price) if last else Decimal("0.0")
            pct = ((diff / last.price) * Decimal("100.0")).quantize(Decimal("0.01")) if last and last.price > 0 else Decimal("0.0")

            mp = MarketPrice(
                instrument="MCX_SILVER",
                provider="Metals.dev (MCX Authority)",
                market_type="INDIA_FUTURES",
                currency="INR",
                unit="1kg",
                price=price_val,
                bid=rates.get("mcx_silver_am"),
                ask=rates.get("mcx_silver_pm"),
                change_value=diff,
                change_percent=pct,
                is_indicative=False,
                is_stale=False,
                source_timestamp=source_ts,
                received_timestamp=now,
            )
            db.add(mp)
            db.commit()
            db.refresh(mp)
            results["MCX_SILVER"] = mp

        return results

    async def fetch_and_store_ibja_authority_rates(self, db: Session) -> Dict[str, Optional[IbjaRate]]:
        """
        Fetches genuine IBJA authority rates from Metals.dev /metal/authority?authority=ibja&currency=INR.
        Updates ibja_rates in PostgreSQL.
        """
        results: Dict[str, Optional[IbjaRate]] = {
            "IBJA_GOLD": None,
            "IBJA_SILVER": None,
        }

        ibja_data = await self.metals_dev.get_authority_rates("ibja")
        if not ibja_data or "rates" not in ibja_data:
            logger.warning("[Metals.dev] IBJA authority rates unavailable.")
            return results

        rates = ibja_data["rates"]
        source_ts = ibja_data["source_timestamp"]
        today = source_ts.date() if isinstance(source_ts, datetime) else date.today()

        if "ibja_gold" in rates and rates["ibja_gold"] > 0:
            gold_rate = rates["ibja_gold"]
            existing = (
                db.query(IbjaRate)
                .filter(
                    IbjaRate.benchmark_name == "IBJA",
                    IbjaRate.metal == "GOLD",
                    IbjaRate.purity == "999",
                    IbjaRate.rate_date == today,
                )
                .first()
            )
            if existing:
                existing.rate_per_10g = gold_rate
                existing.verified_at = datetime.now(timezone.utc)
                db.commit()
                db.refresh(existing)
                results["IBJA_GOLD"] = existing
            else:
                new_row = IbjaRate(
                    rate_date=today,
                    session="AM",
                    benchmark_name="IBJA",
                    metal="GOLD",
                    purity="999",
                    rate_per_10g=gold_rate,
                    official_source="India Bullion and Jewellers Association (Metals.dev Feed)",
                    verified_at=datetime.now(timezone.utc),
                )
                db.add(new_row)
                db.commit()
                db.refresh(new_row)
                results["IBJA_GOLD"] = new_row

        if "ibja_silver" in rates and rates["ibja_silver"] > 0:
            silv_rate = rates["ibja_silver"]
            existing = (
                db.query(IbjaRate)
                .filter(
                    IbjaRate.benchmark_name == "IBJA",
                    IbjaRate.metal == "SILVER",
                    IbjaRate.purity == "999",
                    IbjaRate.rate_date == today,
                )
                .first()
            )
            if existing:
                existing.rate_per_10g = silv_rate
                existing.verified_at = datetime.now(timezone.utc)
                db.commit()
                db.refresh(existing)
                results["IBJA_SILVER"] = existing
            else:
                new_row = IbjaRate(
                    rate_date=today,
                    session="AM",
                    benchmark_name="IBJA",
                    metal="SILVER",
                    purity="999",
                    rate_per_10g=silv_rate,
                    official_source="India Bullion and Jewellers Association (Metals.dev Feed)",
                    verified_at=datetime.now(timezone.utc),
                )
                db.add(new_row)
                db.commit()
                db.refresh(new_row)
                results["IBJA_SILVER"] = new_row

        return results

    def get_latest_price(self, db: Session, symbol: str) -> Optional[MarketPrice]:
        return (
            db.query(MarketPrice)
            .filter(MarketPrice.instrument == symbol)
            .order_by(desc(MarketPrice.received_timestamp), desc(MarketPrice.id))
            .first()
        )

    def get_price_history(self, db: Session, symbol: str, limit: int = 100, offset: int = 0) -> List[MarketPrice]:
        return (
            db.query(MarketPrice)
            .filter(MarketPrice.instrument == symbol)
            .order_by(desc(MarketPrice.source_timestamp))
            .offset(offset)
            .limit(limit)
            .all()
        )

    def get_or_create_selling_configs(self, db: Session) -> List[SellingRateConfig]:
        configs = db.query(SellingRateConfig).all()
        if not configs:
            defaults = [
                SellingRateConfig(metal="GOLD", purity="24K", base_spread_inr=Decimal("0.0"), making_charge_percent=Decimal("0.0"), gst_percent=Decimal("3.0")),
                SellingRateConfig(metal="GOLD", purity="22K", base_spread_inr=Decimal("150.0"), making_charge_percent=Decimal("8.0"), gst_percent=Decimal("3.0")),
                SellingRateConfig(metal="GOLD", purity="18K", base_spread_inr=Decimal("120.0"), making_charge_percent=Decimal("10.0"), gst_percent=Decimal("3.0")),
                SellingRateConfig(metal="SILVER", purity="999", base_spread_inr=Decimal("500.0"), making_charge_percent=Decimal("5.0"), gst_percent=Decimal("3.0")),
            ]
            db.add_all(defaults)
            db.commit()
            configs = db.query(SellingRateConfig).all()
        return configs
