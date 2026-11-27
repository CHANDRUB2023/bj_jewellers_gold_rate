import time
from typing import Optional, Dict, Any
import httpx
from app.core.logging import logger

class GitHubReleaseService:
    REPO_OWNER = "CHANDRUB2023"
    REPO_NAME = "bj-jewellers-releases"
    API_URL = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/releases/latest"

    _cached_data: Optional[Dict[str, Any]] = None
    _cache_timestamp: float = 0
    CACHE_TTL_SECONDS: int = 300 # 5 minutes

    @classmethod
    async def get_latest_github_release(cls) -> Optional[Dict[str, Any]]:
        now = time.time()
        if cls._cached_data and (now - cls._cache_timestamp < cls.CACHE_TTL_SECONDS):
            return cls._cached_data

        try:
            headers = {
                "Accept": "application/vnd.github.v3+json",
                "User-Agent": "BJ-Jewellers-Backend/1.0",
            }
            async with httpx.AsyncClient(timeout=5.0) as client:
                res = await client.get(cls.API_URL, headers=headers)
                if res.status_code == 200:
                    data = res.json()
                    assets = data.get("assets", [])
                    apk_asset = None
                    for a in assets:
                        if a.get("name", "").endswith(".apk"):
                            apk_asset = a
                            break

                    parsed = {
                        "tag_name": data.get("tag_name", "v1.0.1"),
                        "name": data.get("name", "BJ JEWELLERS v1.0.1"),
                        "published_at": data.get("published_at"),
                        "body": data.get("body", "Official production release."),
                        "html_url": data.get("html_url"),
                        "download_url": apk_asset.get("browser_download_url") if apk_asset else None,
                        "download_count": apk_asset.get("download_count", 0) if apk_asset else 0,
                        "apk_size_bytes": apk_asset.get("size", 0) if apk_asset else 0,
                        "asset_name": apk_asset.get("name", "bj-jewellers.apk") if apk_asset else None,
                    }
                    cls._cached_data = parsed
                    cls._cache_timestamp = now
                    logger.info(f"[GITHUB_RELEASES] Successfully fetched latest release: {parsed['tag_name']}")
                    return parsed
                elif res.status_code == 404:
                    logger.warning("[GITHUB_RELEASES] No published release found on GitHub repo yet.")
                else:
                    logger.warning(f"[GITHUB_RELEASES] GitHub API returned HTTP {res.status_code}")
        except Exception as e:
            logger.warning(f"[GITHUB_RELEASES] Error querying GitHub Releases API: {e}")

        return cls._cached_data
