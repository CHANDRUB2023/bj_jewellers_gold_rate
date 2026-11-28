import os
from fastapi import APIRouter, Depends, HTTPException, Request, Query, Header
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.config import settings
from app.core.logging import logger
from app.db.session import get_db
from app.db.models import AppRelease, DownloadInvitation, SecurityAuditLog

router = APIRouter(tags=["Public & Private Distribution"])

GITHUB_RELEASE_DOWNLOAD_BASE = "https://github.com/CHANDRUB2023/bj-jewellers-releases/releases/download"
FALLBACK_APK_DOWNLOAD_URL = "https://github.com/CHANDRUB2023/bj-jewellers-releases/releases/download/v1.0.4/bj-jewellers-v1.0.4.apk"

@router.get("/api/v1/distribution/authorize")
async def authorize_download_legacy(
    token: Optional[str] = Query(None, description="Legacy invitation token"),
    request: Request = None,
    db: Session = Depends(get_db),
):
    """Legacy endpoint preserved for backwards compatibility. Returns direct authorized access."""
    recipient = "Valued Customer / Partner"
    if token:
        inv = db.query(DownloadInvitation).filter(DownloadInvitation.token == token).first()
        if inv:
            recipient = inv.recipient_name
    return {
        "status": "authorized",
        "recipient_name": recipient,
        "message": "Direct download authorized for BJ JEWELLERS production release.",
        "download_url": "/download/apk",
    }

@router.get("/download/apk")
@router.head("/download/apk")
@router.get("/download/bj-jewellers-v1.0.4.apk")
@router.get("/download/bj-jewellers-v1.0.3.apk")
@router.get("/download/bj-jewellers-v1.0.2.apk")
@router.get("/download/bj-jewellers-latest.apk")
@router.get("/api/distribution/download-apk")
@router.get("/api/v1/distribution/download-apk")
async def download_apk(
    version: Optional[int] = Query(None, description="Optional version code to download"),
    request: Request = None,
    db: Session = Depends(get_db),
):
    """
    Direct Public APK Download Endpoint.
    Delivers the latest owner-approved, production-signed Android APK immediately.
    Redirects seamlessly to the persistent, CDN-backed GitHub Releases distribution repository.
    No login, invitation or token required.
    """
    ip_addr = request.client.host if request and request.client else "unknown"
    user_agent = request.headers.get("user-agent", "unknown") if request else "unknown"

    # Query only active, owner-published releases
    query = db.query(AppRelease).filter(AppRelease.is_active == True)
    if version:
        query = query.filter(AppRelease.version_code == version)
    release = query.order_by(desc(AppRelease.version_code)).first()

    # Determine persistent GitHub release CDN URL
    if release:
        tag = f"v{release.version_name}"
        filename = release.apk_filename or f"bj-jewellers-{tag}.apk"
        github_download_url = f"{GITHUB_RELEASE_DOWNLOAD_BASE}/{tag}/{filename}"
        release_info = f"{filename} (v{release.version_name}, Code {release.version_code}, Size: {release.apk_size_bytes} bytes)"
    else:
        github_download_url = FALLBACK_APK_DOWNLOAD_URL
        release_info = "bj-jewellers-v1.0.2.apk (v1.0.2, Code 3, Size: 1557930 bytes)"

    # Audit log the download event
    try:
        log_entry = SecurityAuditLog(
            event_type="PUBLIC_APK_DOWNLOAD",
            ip_address=ip_addr,
            user_agent=user_agent[:250],
            details=f"Downloaded {release_info} via GitHub Releases CDN redirect",
        )
        db.add(log_entry)
        db.commit()
    except Exception as e:
        logger.warning(f"[DISTRIBUTION] Failed to record download audit log: {e}")

    # Check if local file serving is explicitly requested (e.g. offline testing)
    serve_local = request.query_params.get("local") == "1" if request else False
    if serve_local:
        apk_paths_to_check = [
            os.path.join(settings.STORAGE_DIR, "releases", release.apk_filename if release else "bj-jewellers-v1.0.2.apk"),
            os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "app", "build", "outputs", "apk", "release", "app-release.apk"),
        ]
        for p in apk_paths_to_check:
            if os.path.exists(p):
                filename = release.apk_filename if release else "bj-jewellers-v1.0.2.apk"
                return FileResponse(
                    path=p,
                    media_type="application/vnd.android.package-archive",
                    filename=filename,
                    headers={
                        "Content-Disposition": f'attachment; filename="{filename}"',
                        "X-Content-Type-Options": "nosniff",
                        "Cache-Control": "public, max-age=3600",
                    },
                )

    # Production cloud distribution: 302 redirect directly to GitHub Releases APK
    return RedirectResponse(
        url=github_download_url,
        status_code=302,
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
        },
    )
