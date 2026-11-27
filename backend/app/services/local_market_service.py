import logging
from datetime import datetime, timezone, date
from decimal import Decimal
from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.db.models import CoimbatoreRate, LocalRate, RateAuditLog, IbjaRate
from app.providers.local.cja_adapter import CjaAdapter
from app.providers.local.sln_bullion_adapter import SlnBullionAdapter
from app.api.routes.ws import manager

logger = logging.getLogger("bj_jewellers.local_market_service")

class LocalMarketService:
    def __init__(self):
        self.cja_adapter = CjaAdapter()
        self.sln_adapter = SlnBullionAdapter()

    async def collect_and_store_coimbatore_rates(
        self, db: Session, source_type: str = "AUTOMATIC", operator: str = "system"
    ) -> Optional[CoimbatoreRate]:
        """
        Ingests official Coimbatore Jewellers Association (CJA) rates and updates PostgreSQL.
        """
        try:
            cja_data = await self.cja_adapter.fetch_rates()
            today = date.today()

            latest = (
                db.query(CoimbatoreRate)
                .order_by(desc(CoimbatoreRate.id))
                .first()
            )

            # Check if values changed
            changed = (
                not latest
                or latest.gold_22k_per_gram != cja_data["gold_22k_per_gram"]
                or latest.silver_per_gram != cja_data["silver_per_gram"]
                or latest.gold_18k_per_gram != cja_data["gold_18k_per_gram"]
            )

            if changed:
                # Log audit
                if latest:
                    self._create_audit(
                        db,
                        category="COIMBATORE_CJA",
                        product_name="Coimbatore 22K Gold",
                        old_val=latest.gold_22k_per_gram,
                        new_val=cja_data["gold_22k_per_gram"],
                        source_type=source_type,
                        source_name="coimbatorejewellery.org",
                        operator=operator,
                        notes=f"Auto CJA tick at {cja_data['source_timestamp']}",
                    )

                new_row = CoimbatoreRate(
                    rate_date=today,
                    gold_22k_per_gram=cja_data["gold_22k_per_gram"],
                    gold_22k_per_8g=cja_data["gold_22k_per_8g"],
                    gold_22k_coin_per_gram=cja_data["gold_22k_coin_per_gram"],
                    gold_18k_per_gram=cja_data["gold_18k_per_gram"],
                    gold_22k_return_per_gram=cja_data["gold_22k_return_per_gram"],
                    silver_per_gram=cja_data["silver_per_gram"],
                    silver_per_10g=cja_data["silver_per_10g"],
                    source_timestamp=cja_data["source_timestamp"],
                    source_name=cja_data["source_name"],
                    source_type=source_type,
                    operator=operator,
                    is_active=True,
                )
                db.add(new_row)
                db.commit()
                db.refresh(new_row)
                logger.info(f"[LOCAL_SERVICE] Saved new Coimbatore CJA rates ID={new_row.id}")

                # Broadcast immediately to Android clients via WebSocket
                await self._broadcast_coimbatore_rates(new_row)
                return new_row

            return latest

        except Exception as e:
            logger.error(f"[LOCAL_SERVICE] Failed to collect Coimbatore rates: {e}", exc_info=True)
            return self.get_latest_coimbatore_rates(db)

    async def collect_and_store_sln_physical_rates(
        self, db: Session, source_type: str = "AUTOMATIC", operator: str = "system"
    ) -> List[LocalRate]:
        """
        Ingests live physical bullion dealer rates for Coimbatore 9999, Chennai 999, and Chennai Silver.
        """
        try:
            sln_result = await self.sln_adapter.fetch_physical_rates()
            dealer_items = sln_result.get("dealer_rates", [])
            saved_rows = []

            for item in dealer_items:
                existing = (
                    db.query(LocalRate)
                    .filter(
                        LocalRate.city == item["city"],
                        LocalRate.product_name == item["product_name"],
                    )
                    .first()
                )

                if existing:
                    old_sell = existing.sell_rate
                    if old_sell != item["sell_rate"]:
                        self._create_audit(
                            db,
                            category="PHYSICAL_BULLION",
                            product_name=item["product_name"],
                            old_val=old_sell,
                            new_val=item["sell_rate"],
                            source_type=source_type,
                            source_name="slnbullion.com",
                            operator=operator,
                            notes=f"Delivery: {item['delivery_terms']}, High: {item.get('high')}, Low: {item.get('low')}",
                        )

                    existing.buy_rate = item["buy_rate"]
                    existing.sell_rate = item["sell_rate"]
                    existing.high = item.get("high")
                    existing.low = item.get("low")
                    existing.unit = item["unit"]
                    existing.delivery_terms = item["delivery_terms"]
                    existing.quoted_at = item["quoted_at"]
                    existing.source_type = source_type
                    existing.operator = operator
                    db.commit()
                    db.refresh(existing)
                    saved_rows.append(existing)
                else:
                    new_row = LocalRate(
                        city=item["city"],
                        product_name=item["product_name"],
                        dealer_name=item["dealer_name"],
                        metal=item["metal"],
                        purity=item["purity"],
                        buy_rate=item["buy_rate"],
                        sell_rate=item["sell_rate"],
                        high=item.get("high"),
                        low=item.get("low"),
                        unit=item["unit"],
                        delivery_terms=item["delivery_terms"],
                        quoted_at=item["quoted_at"],
                        source_type=source_type,
                        operator=operator,
                        verified=True,
                    )
                    db.add(new_row)
                    db.commit()
                    db.refresh(new_row)
                    saved_rows.append(new_row)

            # Update MJDTA if parsed from broadcast
            mjdta = sln_result.get("mjdta_rates", {})
            if mjdta.get("mjdta_gold_per_gram") and mjdta["mjdta_gold_per_gram"] > 0:
                self._update_mjdta(db, mjdta["mjdta_gold_per_gram"], mjdta.get("mjdta_silver_per_gram", Decimal("175.00")))

            # Broadcast update
            await self._broadcast_physical_rates(saved_rows)
            return saved_rows

        except Exception as e:
            logger.error(f"[LOCAL_SERVICE] Failed to ingest SLN physical rates: {e}", exc_info=True)
            return self.get_latest_local_rates(db)

    def manual_override_coimbatore(
        self,
        db: Session,
        g22: Decimal,
        g18: Decimal,
        g_coin: Decimal,
        g_return: Decimal,
        silver: Decimal,
        operator: str,
        notes: str = "Manual admin override",
    ) -> CoimbatoreRate:
        """
        Authenticated manual entry/override for Coimbatore rates.
        """
        latest = self.get_latest_coimbatore_rates(db)
        old_val = latest.gold_22k_per_gram if latest else None

        self._create_audit(
            db,
            category="COIMBATORE_CJA",
            product_name="Coimbatore 22K Gold (Manual)",
            old_val=old_val,
            new_val=g22,
            source_type="MANUAL",
            source_name="Admin Portal",
            operator=operator,
            notes=notes,
        )

        now_str = datetime.now(timezone.utc).strftime("%Y.%m.%d %I:%M:%S %p")
        new_row = CoimbatoreRate(
            rate_date=date.today(),
            gold_22k_per_gram=g22,
            gold_22k_per_8g=g22 * 8,
            gold_22k_coin_per_gram=g_coin,
            gold_18k_per_gram=g18,
            gold_22k_return_per_gram=g_return,
            silver_per_gram=silver,
            silver_per_10g=silver * 10,
            source_timestamp=f"Manual Override: {now_str}",
            source_name="BJ Jewellers Admin Verified",
            source_type="MANUAL",
            operator=operator,
            is_active=True,
        )
        db.add(new_row)
        db.commit()
        db.refresh(new_row)
        return new_row

    def manual_override_local_dealer(
        self,
        db: Session,
        city: str,
        product_name: str,
        buy_rate: Decimal,
        sell_rate: Decimal,
        unit: str,
        delivery_terms: str,
        operator: str,
        notes: str = "Manual dealer entry",
    ) -> LocalRate:
        """
        Authenticated manual entry/override for local physical bullion dealer rates.
        """
        existing = (
            db.query(LocalRate)
            .filter(LocalRate.city == city, LocalRate.product_name == product_name)
            .first()
        )

        old_val = existing.sell_rate if existing else None
        self._create_audit(
            db,
            category="PHYSICAL_BULLION",
            product_name=product_name,
            old_val=old_val,
            new_val=sell_rate,
            source_type="MANUAL",
            source_name="Admin Portal",
            operator=operator,
            notes=notes,
        )

        now = datetime.now(timezone.utc)
        if existing:
            existing.buy_rate = buy_rate
            existing.sell_rate = sell_rate
            existing.unit = unit
            existing.delivery_terms = delivery_terms
            existing.quoted_at = now
            existing.source_type = "MANUAL"
            existing.operator = operator
            db.commit()
            db.refresh(existing)
            return existing
        else:
            metal = "SILVER" if "silver" in product_name.lower() else "GOLD"
            purity = "999" if "999" in product_name else "9999"
            new_row = LocalRate(
                city=city,
                product_name=product_name,
                dealer_name="Admin Verified Dealer",
                metal=metal,
                purity=purity,
                buy_rate=buy_rate,
                sell_rate=sell_rate,
                unit=unit,
                delivery_terms=delivery_terms,
                quoted_at=now,
                source_type="MANUAL",
                operator=operator,
                verified=True,
            )
            db.add(new_row)
            db.commit()
            db.refresh(new_row)
            return new_row

    def get_latest_coimbatore_rates(self, db: Session) -> Optional[CoimbatoreRate]:
        return db.query(CoimbatoreRate).order_by(desc(CoimbatoreRate.id)).first()

    def get_latest_local_rates(self, db: Session) -> List[LocalRate]:
        return db.query(LocalRate).order_by(desc(LocalRate.quoted_at), desc(LocalRate.id)).limit(10).all()

    def get_audit_logs(self, db: Session, limit: int = 50) -> List[RateAuditLog]:
        return db.query(RateAuditLog).order_by(desc(RateAuditLog.created_at)).limit(limit).all()

    def _create_audit(
        self,
        db: Session,
        category: str,
        product_name: str,
        old_val: Optional[Decimal],
        new_val: Decimal,
        source_type: str,
        source_name: str,
        operator: str,
        notes: Optional[str] = None,
    ):
        log = RateAuditLog(
            category=category,
            product_name=product_name,
            old_value=old_val,
            new_value=new_val,
            source_type=source_type,
            source_name=source_name,
            operator=operator,
            notes=notes,
        )
        db.add(log)
        db.commit()

    def _update_mjdta(self, db: Session, gold_g: Decimal, silv_g: Decimal):
        today = date.today()
        # Gold 22K (rate per 10g)
        g_10g = gold_g * 10
        silv_10g = silv_g * 10

        existing_g = (
            db.query(IbjaRate)
            .filter(
                IbjaRate.benchmark_name == "MJDTA",
                IbjaRate.metal == "GOLD",
                IbjaRate.rate_date == today,
            )
            .first()
        )
        if existing_g:
            existing_g.rate_per_10g = g_10g
            existing_g.verified_at = datetime.now(timezone.utc)
        else:
            db.add(
                IbjaRate(
                    rate_date=today,
                    session="AM",
                    benchmark_name="MJDTA",
                    metal="GOLD",
                    purity="22K",
                    rate_per_10g=g_10g,
                    official_source="Madras Jewellers & Diamond Traders Association",
                )
            )

        existing_s = (
            db.query(IbjaRate)
            .filter(
                IbjaRate.benchmark_name == "MJDTA",
                IbjaRate.metal == "SILVER",
                IbjaRate.rate_date == today,
            )
            .first()
        )
        if existing_s:
            existing_s.rate_per_10g = silv_10g
            existing_s.verified_at = datetime.now(timezone.utc)
        else:
            db.add(
                IbjaRate(
                    rate_date=today,
                    session="AM",
                    benchmark_name="MJDTA",
                    metal="SILVER",
                    purity="999",
                    rate_per_10g=silv_10g,
                    official_source="Madras Jewellers & Diamond Traders Association",
                )
            )
        db.commit()

    async def _broadcast_coimbatore_rates(self, rate: CoimbatoreRate):
        msg = {
            "event": "coimbatore_rate_update",
            "source_type": rate.source_type,
            "operator": rate.operator,
            "source_timestamp": rate.source_timestamp,
            "gold_22k_per_gram": float(rate.gold_22k_per_gram),
            "gold_22k_per_8g": float(rate.gold_22k_per_8g),
            "gold_22k_coin_per_gram": float(rate.gold_22k_coin_per_gram),
            "gold_18k_per_gram": float(rate.gold_18k_per_gram),
            "gold_22k_return_per_gram": float(rate.gold_22k_return_per_gram),
            "silver_per_gram": float(rate.silver_per_gram),
            "silver_per_10g": float(rate.silver_per_10g),
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        }
        await manager.broadcast(msg)

    async def _broadcast_physical_rates(self, rates: List[LocalRate]):
        items = []
        for r in rates:
            items.append({
                "city": r.city,
                "product_name": r.product_name,
                "buy_rate": float(r.buy_rate),
                "sell_rate": float(r.sell_rate),
                "high": float(r.high) if r.high else None,
                "low": float(r.low) if r.low else None,
                "unit": r.unit,
                "delivery_terms": r.delivery_terms,
                "source_type": r.source_type,
            })
        msg = {
            "event": "physical_bullion_update",
            "rates": items,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        }
        await manager.broadcast(msg)
