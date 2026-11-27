import hmac
import hashlib
import base64
import json
import secrets
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import select

from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes, serialization

from app.core.config import settings
from app.core.logging import logger
from app.db.models import AuthorizedDevice, ActivationCode, SecurityAuditLog, utc_now

def _base64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode('utf-8')

def _base64url_decode(data_str: str) -> bytes:
    padding = '=' * (4 - (len(data_str) % 4))
    return base64.urlsafe_b64decode(data_str + padding)

class DeviceAuthService:

    @staticmethod
    def generate_token(payload: Dict[str, Any], secret: str, expires_in_minutes: int) -> str:
        header = {"alg": "HS256", "typ": "JWT"}
        now = datetime.now(timezone.utc)
        payload_copy = payload.copy()
        payload_copy["iat"] = int(now.timestamp())
        payload_copy["exp"] = int((now + timedelta(minutes=expires_in_minutes)).timestamp())
        payload_copy["jti"] = secrets.token_hex(12)

        header_b64 = _base64url_encode(json.dumps(header, separators=(',', ':')).encode('utf-8'))
        payload_b64 = _base64url_encode(json.dumps(payload_copy, separators=(',', ':')).encode('utf-8'))
        signing_input = f"{header_b64}.{payload_b64}".encode('utf-8')

        sig = hmac.new(secret.encode('utf-8'), signing_input, hashlib.sha256).digest()
        sig_b64 = _base64url_encode(sig)

        return f"{header_b64}.{payload_b64}.{sig_b64}"

    @staticmethod
    def decode_token(token: str, secret: str) -> Optional[Dict[str, Any]]:
        try:
            parts = token.split('.')
            if len(parts) != 3:
                return None

            header_b64, payload_b64, sig_b64 = parts
            signing_input = f"{header_b64}.{payload_b64}".encode('utf-8')
            expected_sig = hmac.new(secret.encode('utf-8'), signing_input, hashlib.sha256).digest()
            actual_sig = _base64url_decode(sig_b64)

            if not hmac.compare_digest(expected_sig, actual_sig):
                return None

            payload = json.loads(_base64url_decode(payload_b64).decode('utf-8'))
            now_ts = int(datetime.now(timezone.utc).timestamp())
            if payload.get("exp") and payload["exp"] < now_ts:
                return None

            return payload
        except Exception as e:
            logger.warning(f"[DEVICE_AUTH] Token decode error: {e}")
            return None

    @classmethod
    def verify_proof_of_possession(cls, public_key_b64: str, data_to_verify: str, signature_b64: str) -> bool:
        """Verifies cryptographic proof-of-possession signed by Android KeyStore hardware key."""
        try:
            pub_key_bytes = base64.b64decode(public_key_b64)
            public_key = serialization.load_der_public_key(pub_key_bytes)
            sig_bytes = base64.b64decode(signature_b64)

            public_key.verify(
                sig_bytes,
                data_to_verify.encode('utf-8'),
                ec.ECDSA(hashes.SHA256())
            )
            return True
        except Exception as e:
            logger.warning(f"[DEVICE_AUTH] Proof-of-possession verification failed: {e}")
            return False

    @classmethod
    def create_activation_code(cls, db: Session, label: Optional[str] = None, hours_valid: int = 72) -> str:
        """Generates a cryptographically random, single-use activation code.
        Enforces a strict maximum validity of 720 hours (30 days) to prevent permanent codes."""
        # Enforce strict maximum validity: minimum 1 hour, maximum 720 hours (30 days)
        effective_hours = min(max(1, hours_valid), 720)

        chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
        p1 = "".join(secrets.choice(chars) for _ in range(4))
        p2 = "".join(secrets.choice(chars) for _ in range(4))
        code = f"BJ-{p1}-{p2}"

        expires_at = datetime.now(timezone.utc) + timedelta(hours=effective_hours)
        act_code = ActivationCode(
            code=code,
            device_label=label,
            is_used=False,
            expires_at=expires_at,
        )
        db.add(act_code)
        db.commit()
        db.refresh(act_code)

        logger.info(f"[DEVICE_AUTH] Generated single-use activation code: {code} (label='{label}', expires={expires_at})")
        return code

    @classmethod
    def activate_device(
        cls,
        db: Session,
        device_id: str,
        code_str: str,
        public_key: Optional[str] = None,
        pop_signature: Optional[str] = None,
        timestamp: Optional[int] = None,
        device_label: Optional[str] = None,
        app_version: Optional[str] = None,
        android_version: Optional[str] = None,
        ip_address: Optional[str] = None,
    ) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        clean_code = code_str.strip().upper()
        now = datetime.now(timezone.utc)

        # 1. Look up activation code
        act_code = db.query(ActivationCode).filter(ActivationCode.code == clean_code).first()
        if not act_code:
            cls.log_security_event(db, "ACTIVATION_FAILED", device_id, ip_address, f"Unknown code: {clean_code}")
            return False, "Invalid activation code. Please contact BJ JEWELLERS administration.", None

        if act_code.is_used:
            cls.log_security_event(db, "ACTIVATION_FAILED", device_id, ip_address, f"Already used code: {clean_code}")
            return False, "Activation code has already been redeemed.", None

        if act_code.expires_at and act_code.expires_at < now:
            cls.log_security_event(db, "ACTIVATION_FAILED", device_id, ip_address, f"Expired code: {clean_code}")
            return False, "Activation code has expired. Please request a new code.", None

        # 2. Verify Android KeyStore Proof of Possession if provided
        if public_key and pop_signature:
            # Data signed by device: "device_id:code:timestamp" or "device_id:code"
            signed_payload = f"{device_id}:{clean_code}:{timestamp}" if timestamp else f"{device_id}:{clean_code}"
            valid_pop = cls.verify_proof_of_possession(public_key, signed_payload, pop_signature)
            if not valid_pop:
                # Also try without timestamp in case of clock difference
                valid_pop = cls.verify_proof_of_possession(public_key, f"{device_id}:{clean_code}", pop_signature)

            if not valid_pop:
                cls.log_security_event(db, "POP_VERIFICATION_FAILED", device_id, ip_address, "Hardware proof of possession signature invalid")
                return False, "Cryptographic proof-of-possession verification failed.", None

        # 3. Mark code used
        act_code.is_used = True
        act_code.used_by_device_id = device_id
        act_code.used_at = now

        # 4. Create or reactivate AuthorizedDevice
        device = db.query(AuthorizedDevice).filter(AuthorizedDevice.device_id == device_id).first()
        is_reactivation = False
        if not device:
            device = AuthorizedDevice(
                device_id=device_id,
                device_label=device_label or act_code.device_label or f"Device-{device_id[:8]}",
                public_key=public_key,
                status="ACTIVE",
                app_version=app_version,
                android_version=android_version,
                activated_at=now,
                last_seen_at=now,
            )
            db.add(device)
        else:
            if device.status == "REVOKED":
                is_reactivation = True
            device.status = "ACTIVE"
            device.device_label = device_label or act_code.device_label or device.device_label
            if public_key:
                device.public_key = public_key
            device.app_version = app_version or device.app_version
            device.android_version = android_version or device.android_version
            device.revoked_at = None
            device.revocation_reason = None
            device.last_seen_at = now

        db.commit()
        db.refresh(device)

        # 5. Generate access & refresh tokens
        access_token = cls.generate_token(
            {"sub": device_id, "type": "access", "status": "ACTIVE"},
            settings.JWT_SECRET,
            settings.ACCESS_TOKEN_EXPIRE_MINUTES,
        )
        refresh_token = cls.generate_token(
            {"sub": device_id, "type": "refresh"},
            settings.JWT_SECRET,
            settings.ACCESS_TOKEN_EXPIRE_MINUTES * 2,
        )

        event_name = "DEVICE_REACTIVATED" if is_reactivation else "ACTIVATION_SUCCESS"
        cls.log_security_event(db, event_name, device_id, ip_address, f"Device {'reactivated' if is_reactivation else 'activated'} successfully with code {clean_code}")

        return True, "Device activated successfully.", {
            "status": "ACTIVE",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "device_id": device_id,
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }

    @classmethod
    def verify_device(cls, db: Session, token: str) -> Optional[AuthorizedDevice]:
        payload = cls.decode_token(token, settings.JWT_SECRET)
        if not payload or payload.get("type") != "access":
            return None

        device_id = payload.get("sub")
        if not device_id:
            return None

        device = db.query(AuthorizedDevice).filter(AuthorizedDevice.device_id == device_id).first()
        if not device or device.status != "ACTIVE":
            return None

        # Update last seen
        try:
            device.last_seen_at = datetime.now(timezone.utc)
            db.commit()
        except Exception:
            pass

        return device

    @classmethod
    def revoke_device(cls, db: Session, device_id: str, reason: str = "Owner revoked access", revoked_by: str = "owner") -> bool:
        device = db.query(AuthorizedDevice).filter(AuthorizedDevice.device_id == device_id).first()
        if not device:
            return False

        device.status = "REVOKED"
        device.revoked_at = datetime.now(timezone.utc)
        device.revocation_reason = reason
        db.commit()

        cls.log_security_event(db, "DEVICE_REVOKED", device_id, None, f"Revoked: {reason} by {revoked_by}")
        logger.warning(f"[DEVICE_AUTH] Revoked device '{device_id}' - Reason: {reason}")
        return True

    @classmethod
    def log_security_event(cls, db: Session, event_type: str, device_id: Optional[str], ip_address: Optional[str], details: Optional[str]):
        try:
            log_entry = SecurityAuditLog(
                event_type=event_type,
                device_id=device_id,
                ip_address=ip_address,
                details=details,
            )
            db.add(log_entry)
            db.commit()
        except Exception as e:
            logger.error(f"[SECURITY_AUDIT] Failed to write audit log: {e}")
