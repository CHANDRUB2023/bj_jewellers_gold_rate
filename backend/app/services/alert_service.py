from datetime import datetime, timezone
from typing import List
from sqlalchemy.orm import Session
from app.core.logging import logger
from app.db.models import PriceAlert, MarketPrice

class AlertService:
    def evaluate_alerts_against_quote(self, db: Session, quote: MarketPrice) -> List[PriceAlert]:
        triggered_alerts = []
        active_alerts = (
            db.query(PriceAlert)
            .filter(
                PriceAlert.instrument == quote.instrument,
                PriceAlert.is_active == True,
            )
            .all()
        )

        for alert in active_alerts:
            condition_met = False
            if alert.condition.upper() == "ABOVE" and quote.price >= alert.target_price:
                condition_met = True
            elif alert.condition.upper() == "BELOW" and quote.price <= alert.target_price:
                condition_met = True

            if condition_met:
                alert.is_active = False
                alert.triggered_at = datetime.now(timezone.utc)
                triggered_alerts.append(alert)
                logger.info(
                    f"[ALERT TRIGGERED] Alert ID {alert.id} for {alert.instrument} {alert.condition} {alert.target_price} (Current: {quote.price})"
                )

        if triggered_alerts:
            db.commit()

        return triggered_alerts
