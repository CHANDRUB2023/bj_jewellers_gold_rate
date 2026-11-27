from fastapi import APIRouter, Depends, HTTPException, Request, Header
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.device_auth_service import DeviceAuthService

router = APIRouter(prefix="/api/v1/auth", tags=["Device Authentication"])

class ActivateDeviceRequest(BaseModel):
    device_id: str = Field(..., min_length=4, max_length=100)
    activation_code: str = Field(..., min_length=4, max_length=32)
    device_label: Optional[str] = None
    public_key: Optional[str] = None
    pop_signature: Optional[str] = None
    timestamp: Optional[int] = None
    app_version: Optional[str] = None
    android_version: Optional[str] = None

class RefreshTokenRequest(BaseModel):
    refresh_token: str

@router.post("/activate")
async def activate_device(req: ActivateDeviceRequest, request: Request, db: Session = Depends(get_db)):
    ip_addr = request.client.host if request.client else "unknown"
    success, msg, data = DeviceAuthService.activate_device(
        db=db,
        device_id=req.device_id,
        code_str=req.activation_code,
        public_key=req.public_key,
        pop_signature=req.pop_signature,
        timestamp=req.timestamp,
        device_label=req.device_label,
        app_version=req.app_version,
        android_version=req.android_version,
        ip_address=ip_addr,
    )

    if not success or not data:
        raise HTTPException(status_code=400, detail=msg)

    return {
        "status": "success",
        "message": msg,
        **data,
    }

@router.post("/refresh")
async def refresh_token(req: RefreshTokenRequest, request: Request, db: Session = Depends(get_db)):
    ip_addr = request.client.host if request.client else "unknown"
    payload = DeviceAuthService.decode_token(req.refresh_token, from_settings := None or DeviceAuthService.__module__)
    from app.core.config import settings
    payload = DeviceAuthService.decode_token(req.refresh_token, settings.JWT_SECRET)

    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token.")

    device_id = payload.get("sub")
    from app.db.models import AuthorizedDevice
    device = db.query(AuthorizedDevice).filter(AuthorizedDevice.device_id == device_id).first()
    if not device or device.status != "ACTIVE":
        DeviceAuthService.log_security_event(db, "REFRESH_REJECTED", device_id, ip_addr, "Device revoked or inactive")
        raise HTTPException(status_code=403, detail="Device has been revoked. Please contact BJ JEWELLERS administration.")

    new_access_token = DeviceAuthService.generate_token(
        {"sub": device_id, "type": "access", "status": "ACTIVE"},
        settings.JWT_SECRET,
        settings.ACCESS_TOKEN_EXPIRE_MINUTES,
    )

    return {
        "access_token": new_access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    }

@router.get("/status")
async def check_device_status(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authorization token required.")

    token = authorization.split(" ")[1]
    device = DeviceAuthService.verify_device(db, token)
    if not device:
        raise HTTPException(status_code=401, detail="Device is not authorized or has been revoked.")

    return {
        "status": device.status,
        "device_id": device.device_id,
        "device_label": device.device_label,
        "activated_at": device.activated_at.isoformat() if device.activated_at else None,
        "last_seen_at": device.last_seen_at.isoformat() if device.last_seen_at else None,
    }
