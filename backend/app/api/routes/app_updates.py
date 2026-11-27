from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.app_update_service import AppUpdateService

router = APIRouter(prefix="/api/v1/app", tags=["Application Updates"])

@router.get("/check-update")
async def check_for_updates(
    current_version_code: int = Query(..., ge=1, description="Current client app version code"),
    db: Session = Depends(get_db),
):
    """
    Returns signed update manifest for the client application.
    Enforces manifest signature verification, hash verification, and anti-downgrade.
    """
    return AppUpdateService.check_update(db, current_version_code)
