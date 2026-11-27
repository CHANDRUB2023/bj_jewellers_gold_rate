import asyncio
from abc import ABC, abstractmethod
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any
import httpx
from app.core.logging import logger

class BaseProvider(ABC):
    def __init__(self, name: str, base_url: str):
        self.name = name
        self.base_url = base_url
        self.timeout = httpx.Timeout(10.0, connect=5.0)
        self.quota_exhausted: bool = False
        self.quota_exhausted_until: Optional[datetime] = None

    def is_available(self) -> bool:
        if self.quota_exhausted:
            if self.quota_exhausted_until and datetime.now(timezone.utc) >= self.quota_exhausted_until:
                logger.info(f"[{self.name}] Cooldown window expired. Resuming quota checks.")
                self.quota_exhausted = False
                self.quota_exhausted_until = None
                return True
            return False
        return True

    def mark_quota_exhausted(self, cooldown_seconds: int = 3600):
        self.quota_exhausted = True
        self.quota_exhausted_until = datetime.now(timezone.utc) + timedelta(seconds=cooldown_seconds)
        logger.warning(
            f"[{self.name}] Quota exhausted / HTTP 429 received. Circuit broken until "
            f"{self.quota_exhausted_until.isoformat()} ({cooldown_seconds}s cooldown). Skipping upstream polling."
        )

    async def fetch_with_retry(
        self,
        endpoint: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        max_retries: int = 2,
        backoff_factor: float = 1.5,
    ) -> Optional[Dict[str, Any]]:
        if not self.is_available():
            logger.debug(f"[{self.name}] Skipping request to {endpoint} - provider is in quota cooldown until {self.quota_exhausted_until}")
            return None

        url = f"{self.base_url}{endpoint}" if not endpoint.startswith("http") else endpoint
        headers = headers or {}
        headers.setdefault("User-Agent", "BJJewellers-MarketBackend/1.0")

        delay = 1.0
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for attempt in range(1, max_retries + 1):
                try:
                    logger.debug(f"[{self.name}] Fetching {url} (attempt {attempt}/{max_retries})")
                    response = await client.get(url, headers=headers, params=params)

                    if response.status_code == 200:
                        return response.json()

                    text_lower = response.text.lower()
                    is_quota_error = (
                        response.status_code == 429
                        or (response.status_code in (400, 403) and any(k in text_lower for k in ("quota", "exhausted", "exceeded", "limit reached")))
                    )

                    if is_quota_error:
                        # Extract Retry-After if provided by provider
                        retry_after = response.headers.get("Retry-After")
                        cooldown = 14400  # 4 hours cooldown for exhausted monthly plan
                        if retry_after:
                            try:
                                cooldown = int(retry_after)
                            except ValueError:
                                cooldown = 14400
                        self.mark_quota_exhausted(cooldown_seconds=max(cooldown, 1800))
                        return None
                    else:
                        logger.warning(f"[{self.name}] Unexpected status {response.status_code}: {response.text[:200]}")
                        return None
                except (httpx.ConnectError, httpx.TimeoutException, httpx.NetworkError) as net_err:
                    logger.warning(f"[{self.name}] Network error on attempt {attempt}: {net_err}")
                    if attempt < max_retries:
                        await asyncio.sleep(delay)
                        delay *= backoff_factor
                except Exception as e:
                    logger.error(f"[{self.name}] Unhandled error fetching {url}: {e}")
                    return None
        return None

    @abstractmethod
    async def get_latest_quote(self, symbol: str = "XAU/USD") -> Optional[Dict[str, Any]]:
        """Fetch and normalize latest quote for given symbol."""
        pass
