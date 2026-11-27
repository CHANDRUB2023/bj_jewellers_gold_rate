import os
import secrets
from datetime import datetime, timezone, timedelta
from typing import Optional, Tuple
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import logger
from app.db.models import DownloadInvitation, SecurityAuditLog

class DistributionService:

    @classmethod
    def create_invitation(
        cls,
        db: Session,
        recipient_name: Optional[str] = None,
        max_downloads: int = 5,
        hours_valid: int = 72,
    ) -> DownloadInvitation:
        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(hours=hours_valid)

        invitation = DownloadInvitation(
            token=token,
            recipient_name=recipient_name,
            download_count=0,
            max_downloads=max_downloads,
            is_revoked=False,
            expires_at=expires_at,
        )
        db.add(invitation)
        db.commit()
        db.refresh(invitation)

        logger.info(f"[DISTRIBUTION] Created download invitation for '{recipient_name}' (max={max_downloads}, expires={expires_at})")
        return invitation

    @classmethod
    def verify_and_consume_token(
        cls,
        db: Session,
        token: str,
        ip_address: Optional[str] = None,
    ) -> Tuple[bool, str, Optional[DownloadInvitation]]:
        invitation = db.query(DownloadInvitation).filter(DownloadInvitation.token == token).first()
        if not invitation:
            cls._log_event(db, "DOWNLOAD_REJECTED", ip_address, f"Unknown token: {token}")
            return False, "Invalid download authorization token.", None

        if invitation.is_revoked:
            cls._log_event(db, "DOWNLOAD_REJECTED", ip_address, f"Revoked token: {token}")
            return False, "This download invitation has been revoked.", None

        now = datetime.now(timezone.utc)
        if invitation.expires_at and invitation.expires_at < now:
            cls._log_event(db, "DOWNLOAD_REJECTED", ip_address, f"Expired token: {token}")
            return False, "Download link has expired. Please request a new invitation.", None

        if invitation.download_count >= invitation.max_downloads:
            cls._log_event(db, "DOWNLOAD_REJECTED", ip_address, f"Exhausted token: {token}")
            return False, "Download limit reached for this invitation.", None

        # Increment download count
        invitation.download_count += 1
        db.commit()
        db.refresh(invitation)

        cls._log_event(db, "DOWNLOAD_AUTHORIZED", ip_address, f"Download #{invitation.download_count} for '{invitation.recipient_name}'")
        return True, "Download authorized.", invitation

    @staticmethod
    def _log_event(db: Session, event_type: str, ip_address: Optional[str], details: str):
        try:
            log_entry = SecurityAuditLog(
                event_type=event_type,
                ip_address=ip_address,
                details=details,
            )
            db.add(log_entry)
            db.commit()
        except Exception as e:
            logger.error(f"[DISTRIBUTION] Audit log error: {e}")
