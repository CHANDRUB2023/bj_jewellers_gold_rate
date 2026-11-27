import os
from fastapi import APIRouter, Depends, HTTPException, Request, Query, Header
from fastapi.responses import FileResponse
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.config import settings
from app.core.logging import logger
from app.db.session import get_db
from app.db.models import AppRelease, DownloadInvitation, SecurityAuditLog
from app.services.distribution_service import DistributionService
from app.services.device_auth_service import DeviceAuthService

router = APIRouter(tags=["Private Distribution"])

@router.get("/api/v1/distribution/authorize")
async def authorize_download(
    token: str = Query(..., description="Download invitation token"),
    request: Request = None,
    db: Session = Depends(get_db),
):
    ip_addr = request.client.host if request and request.client else "unknown"
    valid, msg, invitation = DistributionService.verify_and_consume_token(db, token, ip_addr)
    if not valid or not invitation:
        raise HTTPException(status_code=403, detail=msg)

    # Return download url with one-time verification
    return {
        "status": "authorized",
        "message": "Download authorized.",
        "recipient_name": invitation.recipient_name,
        "remaining_downloads": invitation.max_downloads - invitation.download_count,
        "download_url": f"/download/apk?token={token}",
    }

@router.get("/download/apk")
async def download_apk(
    token: Optional[str] = Query(None, description="Download invitation token"),
    version: Optional[int] = Query(None, description="Version code to download"),
    authorization: Optional[str] = Header(None),
    request: Request = None,
    db: Session = Depends(get_db),
):
    ip_addr = request.client.host if request and request.client else "unknown"
    authorized = False

    # 1. Check if authorized via invitation token
    if token:
        valid, msg, invitation = DistributionService.verify_and_consume_token(db, token, ip_addr)
        if valid and invitation:
            authorized = True

    # 2. Or check if authorized via existing active device token (for in-app updates!)
    if not authorized and authorization and authorization.startswith("Bearer "):
        bearer_token = authorization.split(" ")[1]
        device = DeviceAuthService.verify_device(db, bearer_token)
        if device:
            authorized = True

    if not authorized:
        # Log unauthorized attempt
        try:
            log_entry = SecurityAuditLog(
                event_type="UNAUTHORIZED_DOWNLOAD_ATTEMPT",
                ip_address=ip_addr,
                details=f"Token: {token}, Path: {request.url.path if request else ''}",
            )
            db.add(log_entry)
            db.commit()
        except Exception:
            pass
        raise HTTPException(
            status_code=403,
            detail="Unauthorized download request. Valid invitation token or authorized device token required.",
        )

    # Find release
    query = db.query(AppRelease).filter(AppRelease.is_active == True)
    if version:
        query = query.filter(AppRelease.version_code == version)
    release = query.order_by(desc(AppRelease.version_code)).first()

    # Determine APK path on disk
    apk_paths_to_check = [
        # Storage dir
        os.path.join(settings.STORAGE_DIR, "releases", release.apk_filename if release else "app-release.apk"),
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
            detail="Release APK artifact is currently undergoing signing verification. Please retry shortly.",
        )

    filename = release.apk_filename if release else "bj-jewellers-v1.0.0.apk"
    return FileResponse(
        path=found_path,
        media_type="application/vnd.android.package-archive",
        filename=filename,
        headers={
            "Cache-Control": "no-store, no-cache, must-revalidate",
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Content-Type-Options": "nosniff",
        },
    )
