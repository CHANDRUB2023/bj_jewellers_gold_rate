from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, Dict, Any
from app.core.config import settings
from app.core.logging import logger
from .base_provider import BaseProvider

class GoldPriceDevProvider(BaseProvider):
    def __init__(self):
        super().__init__(name="GoldPrice.dev", base_url="https://api.goldprice.dev/v1")

    async def get_latest_quote(self, symbol: str = "XAU/USD") -> Optional[Dict[str, Any]]:
        if not settings.GOLDPRICE_DEV_API_KEY:
            logger.warning("[GoldPrice.dev] API key not configured.")
            return None

        # Clean symbol: XAU/USD -> XAU-USD-SPOT
        parts = symbol.replace("/", "-").replace("_", "-").split("-")
        metal = parts[0].upper()
        curr = parts[1].upper() if len(parts) > 1 else "USD"

        endpoint = f"/spot/{metal}-{curr}-SPOT"
        headers = {"X-API-Key": settings.GOLDPRICE_DEV_API_KEY}

        data = await self.fetch_with_retry(endpoint, headers=headers)
        if not data or "price" not in data:
            return None

        try:
            if "computed_at" in data:
                source_ts = datetime.fromisoformat(data["computed_at"]).astimezone(timezone.utc)
            else:
                source_ts = datetime.now(timezone.utc)
        except Exception:
            source_ts = datetime.now(timezone.utc)

        price_dec = Decimal(str(data["price"]))

        return {
            "instrument": f"{metal}/{curr}",
            "provider": self.name,
            "market_type": "GLOBAL_SPOT",
            "currency": curr,
            "unit": data.get("unit", "troy_ounce"),
            "price": price_dec,
            "bid": price_dec,
            "ask": price_dec,
            "change_value": Decimal("0.0"),
            "change_percent": Decimal("0.0"),
            "is_indicative": False,
            "is_stale": bool(data.get("is_stale", False)),
            "source_timestamp": source_ts,
            "raw": data,
        }
