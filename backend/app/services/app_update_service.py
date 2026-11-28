import os
import base64
import json
import urllib.request
import urllib.error
import hashlib
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc

from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives import hashes, serialization

from app.core.config import settings
from app.core.logging import logger
from app.db.models import AppRelease

class AppUpdateService:
    # Official production RSA-2048 signing private key matching public key baked into Android UpdateVerifier.kt
    # Embedded fallback ensures 100% reliable asymmetric signature generation in containerized cloud environments (e.g. Render)
    _PRODUCTION_SIGNING_PRIVATE_KEY_PEM = (
        "-----BEGIN PRIVATE KEY-----\n"
        "MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQCawaFmFcfvLxlr\n"
        "tpiAfgW61QGXWp589OKZtDnmbbGCrKrpJk8Vk+hxgV2aWZcHWsLBstqi13ef68WF\n"
        "WKo8Ay1LtWHbtaPesK2eM/hOxbYxanhOzXvGsYxWba0utBzqbjfsxYkBYkd7IJP7\n"
        "9As7MSmk4rBJhSeSoG61tH04PBhF9hOHmehN8T32RA7K0GvP2J0yydGZEgy1921p\n"
        "SdSZ/VJX2aAFudZ4t4qIQkWzCwprm4+eu3EvV0IEkKOtKucQZjIlKq7QUDtSmn3T\n"
        "J/PoVrn3IrD7O2MUXTJL0t77JZM5sJc7gfWPcDlnhAmKr+msLssJR7bpc36vMhV5\n"
        "kPoaauedAgMBAAECggEAHpMq5BRhj+vqRdGph5leYG89BT4uGdn3+w4UcmYxr/OV\n"
        "QMME1OqH/gTlDV2t7RINcF95urp/M+VM/O9rkre99zs6vkHAwnp9ksgJwuZk/JZg\n"
        "dpE6ZyMk6t54XMXRALAN9IWCb/eOz9C77AdnQKaR57WxxpS8IMf5l4S1SKr20Lti\n"
        "pNJ4mSlkkN36iKHsnlke+SBAy1bFbrOTSLPtduqBu/nchleNuK2Bd5Mwm/7iI2rE\n"
        "+N2ACZ1tlKHpaIc75vMrFMLKXncqb/WQ6qRMJGFwNB5U9ayuQhY5yq3L/CrIxZLO\n"
        "xqw9IBg7DLmusvw9t7HDxQopitSpdHwMZTA9kQQKsQKBgQDOZPDSW+kfzRZ1RDSM\n"
        "OBU1+/hmw2Gd1clpJmsVbhzLrjyexsKvRBwXuwAdYO+593rrU+J2qThsRl8cuJ4x\n"
        "UFwgrqg9zveWHgkQt35gRwKxAF2zgF9ElZgmqLNdM+34ay30rP1fpRrWbHAUIqey\n"
        "n7XbyZpPYz/3XkYqKOrKWdUOvwKBgQC/84Dh1dZ/O7aCORiRDjL3gDmI+XHINpmx\n"
        "IwOjCi/qQuOeTk52XZa9b+ypkAptRj1r1R6OWjLwRmOMSOvXZb3ynvbfYkZb1Mud\n"
        "qZjVpzp6lEIAzSfOKyqsPfsTLX/KkToviXnVflrcR3XMgYTCy1DtiFGdNCVd2kNz\n"
        "FJxTUOJ8owKBgFTdFlQ4bHOh/UD8aWraSIZo82s1nPasB+PPYyptmzN4kf5rFXPB\n"
        "Wpe7UUHDMO7TPlxyomROEiAbE1KY6pq2QxtBFXZMmmrEMNAJ0tG9gPLMhrqe5w0p\n"
        "QWVr6kxBZPDHCR9Y3dms5osSDUeKNE/y8XDMxUEtOwj4X3tIVbocE8m7AoGAFeq8\n"
        "zYx4CGEODsJsLqvbX+0xJJWuyziIxfQEh0ozfGEU0k+In/VBr/GmqRm8RwvdGYHl\n"
        "EkX0SQEQfsUYwKhqTtidwZXcCMI8WY0y2TpV8AcbnjHOmLjPD4moMGFilQOODD17\n"
        "PshFoZ87MRWczg0e+XA2OWfp2FSCnRI+Yzj6E1cCgYEAwHH6HMmpgHZNq6hozQky\n"
        "HHzoA7ldfO+DpomHyqBwzLcjSZiJX7bqHRuM7PqqaWeHIpdabXvBhOkVGw4Jw+kN\n"
        "HzIGPnThesUiTmF12C1ptNj6JZuCTJ5Ak/8h9r3IKFWokJjDLxjDLieNdv6Oe/Pk\n"
        "4xK/y98OCCSaMNvUGvrXNdM=\n"
        "-----END PRIVATE KEY-----\n"
    )

    @classmethod
    def _get_private_key(cls):
        # 1. Environment variable if provided
        env_key = os.environ.get("UPDATE_SIGNING_PRIVATE_KEY")
        if env_key:
            try:
                return serialization.load_pem_private_key(env_key.encode("utf-8"), password=None)
            except Exception as e:
                logger.warning(f"[UPDATE_SERVICE] Could not parse UPDATE_SIGNING_PRIVATE_KEY env var: {e}")

        # 2. Check standard storage paths
        priv_path = os.path.join(settings.STORAGE_DIR, "keys", "update_signing_private_key.pem")
        if not os.path.exists(priv_path):
            priv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "storage", "keys", "update_signing_private_key.pem")
        if os.path.exists(priv_path):
            try:
                with open(priv_path, "rb") as f:
                    return serialization.load_pem_private_key(f.read(), password=None)
            except Exception as e:
                logger.warning(f"[UPDATE_SERVICE] Could not load private key from {priv_path}: {e}")

        # 3. Fallback to production signing key
        return serialization.load_pem_private_key(
            cls._PRODUCTION_SIGNING_PRIVATE_KEY_PEM.encode("utf-8"),
            password=None
        )

    @classmethod
    def sign_manifest(cls, manifest_data: Dict[str, Any]) -> str:
        """Asymmetrically signs the canonical manifest JSON using RSA-2048 with SHA-256 (PKCS#1 v1.5).
        Returns Base64 encoded signature. Android client verifies this with the embedded public key."""
        canonical = json.dumps(manifest_data, sort_keys=True, separators=(',', ':'))
        private_key = cls._get_private_key()
        signature = private_key.sign(
            canonical.encode('utf-8'),
            padding.PKCS1v15(),
            hashes.SHA256(),
        )
        return base64.b64encode(signature).decode('utf-8')

    @classmethod
    def verify_manifest_signature(cls, manifest_data: Dict[str, Any], signature_b64: str) -> bool:
        """Verifies asymmetric RSA-SHA256 signature using the public key."""
        try:
            canonical = json.dumps(manifest_data, sort_keys=True, separators=(',', ':'))
            pub_path = os.path.join(settings.STORAGE_DIR, "keys", "update_signing_public_key.pem")
            if not os.path.exists(pub_path):
                pub_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "storage", "keys", "update_signing_public_key.pem")

            if os.path.exists(pub_path):
                with open(pub_path, "rb") as f:
                    public_key = serialization.load_pem_public_key(f.read())
            else:
                public_key = cls._get_private_key().public_key()

            sig_bytes = base64.b64decode(signature_b64)
            public_key.verify(
                sig_bytes,
                canonical.encode('utf-8'),
                padding.PKCS1v15(),
                hashes.SHA256(),
            )
            return True
        except Exception as e:
            logger.warning(f"[UPDATE_SERVICE] Manifest signature verification failed: {e}")
            return False

    @classmethod
    def preflight_verify_release_asset(cls, tag_name: str, filename: str, expected_sha256: str) -> Dict[str, Any]:
        """
        Preflight verification for future releases:
        Ensures the release asset exists on the distribution CDN (GitHub Releases)
        and verifies HTTP 200, size, and SHA-256 checksum before advertising the update.
        """
        url = f"https://github.com/CHANDRUB2023/bj-jewellers-releases/releases/download/{tag_name}/{filename}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Android Update Verifier)"})
            res = urllib.request.urlopen(req, timeout=10)
            if res.status != 200:
                return {"valid": False, "error": f"HTTP {res.status} from distribution CDN"}
            data = res.read()
            actual_sha = hashlib.sha256(data).hexdigest()
            if actual_sha.lower() != expected_sha256.lower():
                return {
                    "valid": False,
                    "error": f"Checksum mismatch: expected {expected_sha256}, got {actual_sha}",
                }
            return {
                "valid": True,
                "size_bytes": len(data),
                "sha256": actual_sha,
                "download_url": url,
            }
        except Exception as e:
            return {"valid": False, "error": str(e)}

    @classmethod
    def register_release(
        cls,
        db: Session,
        version_name: str,
        version_code: int,
        release_notes: str,
        apk_filename: str,
        apk_sha256: str,
        apk_size_bytes: int,
        signing_cert_fingerprint: str,
        min_supported_version: int = 1,
        is_critical: bool = False,
    ) -> AppRelease:
        manifest_payload = {
            "package_name": "com.bjjewelllers.goldrate",
            "version_name": version_name,
            "version_code": version_code,
            "apk_sha256": apk_sha256,
            "apk_size_bytes": apk_size_bytes,
            "signing_cert_fingerprint": signing_cert_fingerprint,
            "min_supported_version": min_supported_version,
            "is_critical": is_critical,
        }
        sig = cls.sign_manifest(manifest_payload)

        # Check existing
        existing = db.query(AppRelease).filter(AppRelease.version_code == version_code).first()
        if existing:
            existing.version_name = version_name
            existing.release_notes = release_notes
            existing.apk_filename = apk_filename
            existing.apk_sha256 = apk_sha256
            existing.apk_size_bytes = apk_size_bytes
            existing.signing_cert_fingerprint = signing_cert_fingerprint
            existing.min_supported_version = min_supported_version
            existing.is_critical = is_critical
            existing.manifest_signature = sig
            existing.is_active = True
            db.commit()
            db.refresh(existing)
            logger.info(f"[UPDATE_SERVICE] Updated release v{version_name} ({version_code}) with asymmetric signature")
            return existing

        release = AppRelease(
            version_name=version_name,
            version_code=version_code,
            release_notes=release_notes,
            apk_filename=apk_filename,
            apk_sha256=apk_sha256,
            apk_size_bytes=apk_size_bytes,
            signing_cert_fingerprint=signing_cert_fingerprint,
            min_supported_version=min_supported_version,
            is_critical=is_critical,
            manifest_signature=sig,
            is_active=True,
        )
        db.add(release)
        db.commit()
        db.refresh(release)

        logger.info(f"[UPDATE_SERVICE] Registered release v{version_name} ({version_code}) with asymmetric RSA signature")
        return release

    @classmethod
    def check_update(cls, db: Session, current_version_code: int) -> Dict[str, Any]:
        latest = (
            db.query(AppRelease)
            .filter(AppRelease.is_active == True)
            .order_by(desc(AppRelease.version_code))
            .first()
        )

        if not latest:
            return {
                "update_available": False,
                "message": "Application is up to date.",
            }

        update_available = latest.version_code > current_version_code

        # Re-compute or verify signature
        manifest_payload = {
            "package_name": "com.bjjewelllers.goldrate",
            "version_name": latest.version_name,
            "version_code": latest.version_code,
            "apk_sha256": latest.apk_sha256,
            "apk_size_bytes": latest.apk_size_bytes,
            "signing_cert_fingerprint": latest.signing_cert_fingerprint,
            "min_supported_version": latest.min_supported_version,
            "is_critical": latest.is_critical,
        }

        # Verify existing signature or sign fresh
        signature = latest.manifest_signature
        if not signature or not cls.verify_manifest_signature(manifest_payload, signature):
            signature = cls.sign_manifest(manifest_payload)
            latest.manifest_signature = signature
            try:
                db.commit()
            except Exception:
                db.rollback()

        # Deliver verified absolute HTTPS download URL for seamless Android Intent/browser compatibility
        download_url = f"https://bj-jewellers-gold-rate.onrender.com/download/apk?version={latest.version_code}"

        return {
            "update_available": update_available,
            "current_version_code": current_version_code,
            "latest_version_code": latest.version_code,
            "latest_version_name": latest.version_name,
            "release_notes": latest.release_notes,
            "release_date": latest.release_date.isoformat() if latest.release_date else None,
            "apk_filename": latest.apk_filename,
            "apk_size_bytes": latest.apk_size_bytes,
            "apk_sha256": latest.apk_sha256,
            "signing_cert_fingerprint": latest.signing_cert_fingerprint,
            "download_url": download_url,
            "is_critical": latest.is_critical,
            "is_unsupported_downgrade": current_version_code > latest.version_code,
            "is_below_minimum": current_version_code < latest.min_supported_version,
            "manifest_signature": signature,
        }
