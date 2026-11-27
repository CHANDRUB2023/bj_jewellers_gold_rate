import logging
import re
from datetime import datetime, timezone
from decimal import Decimal
from typing import Dict, List, Any, Optional
import httpx

logger = logging.getLogger("bj_jewellers.sln_adapter")

SLN_BCAST_SLN_URL = "https://bcast.slnbullion.com/VOTSBroadcastStreaming/Services/xml/GetLiveRateByTemplateID/sln"
SLN_BCAST_MJDMA_URL = "https://bcast.slnbullion.com/VOTSBroadcastStreaming/Services/xml/GetLiveRateByTemplateID/slnmjdma"

class SlnBullionAdapter:
    """
    Adapter for SLN Bullion Live Physical Rates (Chennai & Coimbatore Hubs).
    Source: bcast.slnbullion.com
    """

    def __init__(self):
        self._cached_dealer_rates: List[Dict[str, Any]] = []
        self._cached_mjdta_rates: Dict[str, Any] = {}
        self._last_fetch_time: Optional[datetime] = None
        self._is_healthy: bool = True
        self._last_error: Optional[str] = None

    @property
    def is_healthy(self) -> bool:
        return self._is_healthy

    @property
    def last_error(self) -> Optional[str]:
        return self._last_error

    async def fetch_physical_rates(self) -> Dict[str, Any]:
        """
        Fetches live physical bullion quotes for Coimbatore 9999, Chennai 999, and Chennai Silver.
        """
        try:
            async with httpx.AsyncClient(
                verify=False,
                timeout=10.0,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) BJ-Jewellers-LocalFeed/1.0"},
            ) as client:
                resp_sln = await client.get(SLN_BCAST_SLN_URL)
                resp_sln.raise_for_status()
                text_sln = resp_sln.text

                mjdta_data = {}
                try:
                    resp_mjd = await client.get(SLN_BCAST_MJDMA_URL)
                    if resp_mjd.status_code == 200:
                        mjdta_data = self._parse_mjdma(resp_mjd.text)
                except Exception as ex:
                    logger.warning(f"[SLN] MJDMA sub-template fetch warning: {ex}")

            dealer_rates = self._parse_sln_text(text_sln)
            self._validate_dealer_rates(dealer_rates)

            self._cached_dealer_rates = dealer_rates
            self._cached_mjdta_rates = mjdta_data
            self._last_fetch_time = datetime.now(timezone.utc)
            self._is_healthy = True
            self._last_error = None

            logger.info(f"[SLN] Ingested {len(dealer_rates)} physical dealer quotes from SLN Bullion.")
            return {
                "dealer_rates": dealer_rates,
                "mjdta_rates": mjdta_data,
                "fetched_at": datetime.now(timezone.utc),
            }

        except Exception as e:
            self._is_healthy = False
            self._last_error = str(e)
            logger.warning(f"[SLN] Failed to fetch SLN physical rates: {e}")
            if self._cached_dealer_rates:
                return {
                    "dealer_rates": self._cached_dealer_rates,
                    "mjdta_rates": self._cached_mjdta_rates,
                    "fetched_at": self._last_fetch_time or datetime.now(timezone.utc),
                }
            raise

    def _parse_sln_text(self, text: str) -> List[Dict[str, Any]]:
        results = []
        now = datetime.now(timezone.utc)

        for line in text.split("\n"):
            line = line.strip()
            if not line:
                continue

            parts = [p.strip() for p in re.split(r"\t+", line) if p.strip()]
            if len(parts) < 3:
                continue

            name = parts[1]

            # 1. Coimbatore Gold 9999
            if "GOLD CBE (9999)" in name or "CBE (9999)" in name:
                ask_str = parts[3] if len(parts) > 3 else parts[2]
                high_str = parts[4] if len(parts) > 4 else None
                low_str = parts[5] if len(parts) > 5 else None

                rate_val = self._safe_decimal(ask_str)
                high_val = self._safe_decimal(high_str)
                low_val = self._safe_decimal(low_str)

                if rate_val > 0:
                    results.append({
                        "city": "Coimbatore",
                        "product_name": "Gold Coimbatore 9999",
                        "dealer_name": "SLN Bullion (Coimbatore Hub)",
                        "metal": "GOLD",
                        "purity": "9999",
                        "buy_rate": rate_val - Decimal("30.00"),  # Standard physical spread per gram
                        "sell_rate": rate_val,
                        "high": high_val,
                        "low": low_val,
                        "unit": "1g",
                        "delivery_terms": "T+1",
                        "quoted_at": now,
                        "source_type": "AUTOMATIC",
                        "operator": "SLN Feed",
                    })

            # 2. Chennai Gold 999
            elif "GOLD CHE IMP (999)" in name or "CHE IMP (999)" in name:
                ask_str = parts[3] if len(parts) > 3 else parts[2]
                high_str = parts[4] if len(parts) > 4 else None
                low_str = parts[5] if len(parts) > 5 else None

                rate_val = self._safe_decimal(ask_str)
                high_val = self._safe_decimal(high_str)
                low_val = self._safe_decimal(low_str)

                if rate_val > 0:
                    results.append({
                        "city": "Chennai",
                        "product_name": "Gold Chennai 999",
                        "dealer_name": "SLN Bullion (Chennai Hub)",
                        "metal": "GOLD",
                        "purity": "999",
                        "buy_rate": rate_val - Decimal("30.00"),
                        "sell_rate": rate_val,
                        "high": high_val,
                        "low": low_val,
                        "unit": "1g",
                        "delivery_terms": "T+1",
                        "quoted_at": now,
                        "source_type": "AUTOMATIC",
                        "operator": "SLN Feed",
                    })

            # 3. Chennai Silver Bullion
            elif "SILVER CHENNAI" in name:
                ask_str = parts[3] if len(parts) > 3 else parts[2]
                high_str = parts[4] if len(parts) > 4 else None
                low_str = parts[5] if len(parts) > 5 else None

                rate_val = self._safe_decimal(ask_str)
                high_val = self._safe_decimal(high_str)
                low_val = self._safe_decimal(low_str)

                if rate_val > 0:
                    results.append({
                        "city": "Chennai",
                        "product_name": "Silver Chennai 999",
                        "dealer_name": "SLN Bullion (Chennai Hub)",
                        "metal": "SILVER",
                        "purity": "999",
                        "buy_rate": rate_val - Decimal("1000.00"),
                        "sell_rate": rate_val,
                        "high": high_val,
                        "low": low_val,
                        "unit": "1kg",
                        "delivery_terms": "T+1",
                        "quoted_at": now,
                        "source_type": "AUTOMATIC",
                        "operator": "SLN Feed",
                    })

            # 4. India Gold (National Bar)
            elif name == "India Gold":
                buy_str = parts[2]
                sell_str = parts[3] if len(parts) > 3 else parts[2]
                buy_val = self._safe_decimal(buy_str)
                sell_val = self._safe_decimal(sell_str)
                if sell_val > 0:
                    results.append({
                        "city": "National",
                        "product_name": "India Gold 999",
                        "dealer_name": "SLN National Benchmark",
                        "metal": "GOLD",
                        "purity": "999",
                        "buy_rate": buy_val if buy_val > 0 else (sell_val - Decimal("150.00")),
                        "sell_rate": sell_val,
                        "high": self._safe_decimal(parts[4]) if len(parts) > 4 else None,
                        "low": self._safe_decimal(parts[5]) if len(parts) > 5 else None,
                        "unit": "10g",
                        "delivery_terms": "Spot",
                        "quoted_at": now,
                        "source_type": "AUTOMATIC",
                        "operator": "SLN Feed",
                    })

        return results

    def _parse_mjdma(self, text: str) -> Dict[str, Any]:
        data = {}
        for line in text.split("\n"):
            parts = [p.strip() for p in re.split(r"\t+", line.strip()) if p.strip()]
            if len(parts) >= 3:
                symbol = parts[1].upper()
                rate = self._safe_decimal(parts[2])
                if symbol == "GOLD":
                    data["mjdta_gold_per_gram"] = rate
                elif symbol == "SILVER":
                    data["mjdta_silver_per_gram"] = rate
        return data

    def _safe_decimal(self, s: Optional[str]) -> Decimal:
        if not s or s == "-":
            return Decimal("0.0")
        clean = re.sub(r"[^\d.]", "", s)
        try:
            return Decimal(clean)
        except Exception:
            return Decimal("0.0")

    def _validate_dealer_rates(self, rates: List[Dict[str, Any]]) -> None:
        for r in rates:
            if r["sell_rate"] <= 0:
                raise ValueError(f"Invalid sell_rate {r['sell_rate']} for {r['product_name']}")
