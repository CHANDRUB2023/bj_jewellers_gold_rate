import os
import base64
import json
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

    @staticmethod
    def _get_private_key():
        # Check standard storage paths
        priv_path = os.path.join(settings.STORAGE_DIR, "keys", "update_signing_private_key.pem")
        if not os.path.exists(priv_path):
            priv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "storage", "keys", "update_signing_private_key.pem")
        if not os.path.exists(priv_path):
            # Generate on the fly if missing
            keys_dir = os.path.dirname(priv_path)
            os.makedirs(keys_dir, exist_ok=True)
            new_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
            with open(priv_path, "wb") as f:
                f.write(new_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=serialization.NoEncryption(),
                ))
            pub_path = os.path.join(keys_dir, "update_signing_public_key.pem")
            with open(pub_path, "wb") as f:
                f.write(new_key.public_key().public_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PublicFormat.SubjectPublicKeyInfo,
                ))
            return new_key

        with open(priv_path, "rb") as f:
            return serialization.load_pem_private_key(f.read(), password=None)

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
            with open(pub_path, "rb") as f:
                public_key = serialization.load_pem_public_key(f.read())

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
        signature = cls.sign_manifest(manifest_payload)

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
            "download_url": f"/download/apk?version={latest.version_code}",
            "is_critical": latest.is_critical,
            "is_unsupported_downgrade": current_version_code > latest.version_code,
            "is_below_minimum": current_version_code < latest.min_supported_version,
            "manifest_signature": signature,
        }
