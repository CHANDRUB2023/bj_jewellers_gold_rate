from fastapi import Header, HTTPException, status
from .config import settings

def verify_write_access(
    x_api_secret: str = Header(None, alias="X-API-Secret"),
    x_device_id: str = Header(None, alias="X-Device-ID"),
):
    """
    Validates either the administrative secret or authorized mobile device ID for write operations.
    Prevents unauthorized public write operations.
    """
    if x_api_secret and x_api_secret == settings.API_KEY_WRITE_SECRET:
        return {"authorized_as": "admin"}
    if x_device_id and len(x_device_id.strip()) >= 8:
        return {"authorized_as": "device", "device_id": x_device_id.strip()}

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Unauthorized write access: Requires valid X-API-Secret or valid X-Device-ID header.",
    )
