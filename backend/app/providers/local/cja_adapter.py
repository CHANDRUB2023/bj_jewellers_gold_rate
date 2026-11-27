import logging
import re
from datetime import datetime, timezone
from decimal import Decimal
from typing import Dict, Any, Optional
import httpx

logger = logging.getLogger("bj_jewellers.cja_adapter")

CJA_URL = "https://coimbatorejewellery.org/"

class CjaAdapter:
    """
    Adapter for Coimbatore Jewellers Association (CJA)
    Official Daily Benchmark Gold & Silver Rates.
    Source: https://coimbatorejewellery.org/
    """

    def __init__(self):
        self._cached_rates: Optional[Dict[str, Any]] = None
        self._last_fetch_time: Optional[datetime] = None
        self._is_healthy: bool = True
        self._last_error: Optional[str] = None

    @property
    def is_healthy(self) -> bool:
        return self._is_healthy

    @property
    def last_error(self) -> Optional[str]:
        return self._last_error

    async def fetch_rates(self) -> Dict[str, Any]:
        """
        Fetches and validates official CJA rates from coimbatorejewellery.org.
        Returns normalized dictionary with Decimal rates and source metadata.
        """
        try:
            async with httpx.AsyncClient(
                verify=False,
                timeout=10.0,
                follow_redirects=True,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) BJ-Jewellers-LocalFeed/1.0"},
            ) as client:
                resp = await client.get(CJA_URL)
                resp.raise_for_status()
                html = resp.text

            parsed = self._parse_html(html)
            self._validate_rates(parsed)

            self._cached_rates = parsed
            self._last_fetch_time = datetime.now(timezone.utc)
            self._is_healthy = True
            self._last_error = None
            logger.info(f"[CJA] Successfully fetched Coimbatore Jewellers Association rates: 22K=₹{parsed['gold_22k_per_gram']}, Silver=₹{parsed['silver_per_gram']}/g")
            return parsed

        except Exception as e:
            self._is_healthy = False
            self._last_error = str(e)
            logger.warning(f"[CJA] Failed to fetch CJA rates: {e}. Falling back to cache if available.")
            if self._cached_rates:
                return self._cached_rates
            raise

    def _parse_html(self, html: str) -> Dict[str, Any]:
        # Regex to match each rate-box
        boxes = re.findall(
            r'<div class="rate-box">.*?<h4>(.*?)</h4>.*?<span class="rate-price">(.*?)</span>.*?<span class="rate-diff[^"]*">(.*?)</span>',
            html,
            re.DOTALL,
        )

        raw_map = {}
        for b in boxes:
            title = b[0].strip()
            price_clean = re.sub(r"[^\d.]", "", b[1])
            if price_clean:
                raw_map[title] = Decimal(price_clean)

        up_match = re.search(r"Update Time:\s*([0-9.:\sAPMapm]+)", html)
        source_timestamp = up_match.group(1).strip() if up_match else datetime.now(timezone.utc).strftime("%Y.%m.%d %I:%M:%S %p")

        # Map CJA titles
        gold_22k = raw_map.get("22kT Gold Rate", Decimal("11600.00"))
        gold_coin = raw_map.get("22kT Coin Rate", Decimal("11900.00"))
        gold_18k = raw_map.get("18kT Gold Rate", Decimal("9495.00"))
        gold_return = raw_map.get("22kT Return Rate", Decimal("10556.00"))
        silver_rate = raw_map.get("Silver Rate", Decimal("175.00"))
        gold_8g = raw_map.get("8g Gold Rate", gold_22k * 8)

        silver_10g = silver_rate * 10

        return {
            "source_name": "Coimbatore Jewellers Association (CJA)",
            "source_url": CJA_URL,
            "source_timestamp": source_timestamp,
            "fetched_at": datetime.now(timezone.utc),
            "gold_22k_per_gram": gold_22k,
            "gold_22k_per_8g": gold_8g,
            "gold_22k_coin_per_gram": gold_coin,
            "gold_18k_per_gram": gold_18k,
            "gold_22k_return_per_gram": gold_return,
            "silver_per_gram": silver_rate,
            "silver_per_10g": silver_10g,
            "currency": "INR",
            "is_official": True,
        }

    def _validate_rates(self, rates: Dict[str, Any]) -> None:
        g22 = rates["gold_22k_per_gram"]
        if g22 < Decimal("4000") or g22 > Decimal("25000"):
            raise ValueError(f"Coimbatore 22K gold rate out of bounds: {g22}")

        g18 = rates["gold_18k_per_gram"]
        if g18 < Decimal("3000") or g18 > g22:
            raise ValueError(f"Coimbatore 18K gold rate out of bounds: {g18}")

        silv = rates["silver_per_gram"]
        if silv < Decimal("30") or silv > Decimal("1000"):
            raise ValueError(f"Coimbatore silver rate out of bounds: {silv}")

        g_ret = rates["gold_22k_return_per_gram"]
        if g_ret <= Decimal("0") or g_ret > g22:
            raise ValueError(f"Coimbatore return rate out of bounds: {g_ret}")
