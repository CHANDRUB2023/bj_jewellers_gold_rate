import asyncio
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
import httpx
from app.core.logging import logger

class BaseProvider(ABC):
    def __init__(self, name: str, base_url: str):
        self.name = name
        self.base_url = base_url
        self.timeout = httpx.Timeout(10.0, connect=5.0)

    async def fetch_with_retry(
        self,
        endpoint: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        max_retries: int = 3,
        backoff_factor: float = 1.5,
    ) -> Optional[Dict[str, Any]]:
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
                    elif response.status_code == 429:
                        logger.warning(f"[{self.name}] Rate limit exceeded (429). Backing off for {delay}s.")
                        await asyncio.sleep(delay)
                        delay *= backoff_factor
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
