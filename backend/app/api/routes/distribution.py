import os
from fastapi import APIRouter, Depends, HTTPException, Request, Query, Header
from fastapi.responses import FileResponse, JSONResponse
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.config import settings
from app.core.logging import logger
from app.db.session import get_db
from app.db.models import AppRelease, DownloadInvitation, SecurityAuditLog

router = APIRouter(tags=["Public & Private Distribution"])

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
async def download_apk(
    version: Optional[int] = Query(None, description="Optional version code to download"),
    request: Request = None,
    db: Session = Depends(get_db),
):
    """
    Direct Public APK Download Endpoint.
    Delivers the latest owner-approved, production-signed Android APK immediately.
    No login, invitation or token required.
    """
    ip_addr = request.client.host if request and request.client else "unknown"
    user_agent = request.headers.get("user-agent", "unknown")

    # Query only active, owner-published releases
    query = db.query(AppRelease).filter(AppRelease.is_active == True)
    if version:
        query = query.filter(AppRelease.version_code == version)
    release = query.order_by(desc(AppRelease.version_code)).first()

    if not release:
        logger.warning(f"[DISTRIBUTION] No active published release found in database.")
        raise HTTPException(
            status_code=404,
            detail="No published release is currently available. Please check back shortly.",
        )

    # Determine APK path on disk
    apk_paths_to_check = [
        # Storage directory
        os.path.join(settings.STORAGE_DIR, "releases", release.apk_filename),
        # Built project release APK
        os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "app", "build", "outputs", "apk", "release", "app-release.apk"),
    ]

    found_path = None
    for p in apk_paths_to_check:
        if os.path.exists(p):
            found_path = p
            break

    if not found_path:
        logger.error(f"[DISTRIBUTION] Release APK file not found at checked paths: {apk_paths_to_check}")
        raise HTTPException(
            status_code=404,
            detail="Release APK artifact is currently undergoing verification. Please retry shortly.",
        )

    # Audit log the successful download
    try:
        log_entry = SecurityAuditLog(
            event_type="PUBLIC_APK_DOWNLOAD",
            ip_address=ip_addr,
            user_agent=user_agent[:250],
            details=f"Downloaded {release.apk_filename} (v{release.version_name}, Code {release.version_code}, Size: {release.apk_size_bytes} bytes)",
        )
        db.add(log_entry)
        db.commit()
    except Exception as e:
        logger.warning(f"[DISTRIBUTION] Failed to record download audit log: {e}")

    filename = release.apk_filename or "bj-jewellers-v1.0.1.apk"
    return FileResponse(
        path=found_path,
        media_type="application/vnd.android.package-archive",
        filename=filename,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "public, max-age=3600",
        },
    )
