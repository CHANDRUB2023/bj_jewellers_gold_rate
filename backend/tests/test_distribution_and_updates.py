import pytest
import hmac
import hashlib
import json
from datetime import datetime, timezone, timedelta
from fastapi.testclient import TestClient

from app.main import app
from app.db.session import SessionLocal, init_db
from app.db.models import AppRelease, DownloadInvitation, SecurityAuditLog
from app.services.distribution_service import DistributionService
from app.services.app_update_service import AppUpdateService
from app.core.config import settings

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def setup_db():
    init_db()

def test_download_invitation_quota_and_authorization():
    db = SessionLocal()
    try:
        invitation = DistributionService.create_invitation(
            db=db,
            recipient_name="Goldsmith Workshop Coimbatore",
            max_downloads=2,
            hours_valid=72,
        )
        token = invitation.token
        assert len(token) >= 32
        assert invitation.max_downloads == 2
        assert invitation.download_count == 0

        # Authorize download call
        res_auth = client.get(f"/api/v1/distribution/authorize?token={token}")
        assert res_auth.status_code == 200
        auth_data = res_auth.json()
        assert auth_data["status"] == "authorized"
        assert auth_data["recipient_name"] == "Goldsmith Workshop Coimbatore"

        # First APK download using token
        res_dl_1 = client.get(f"/download/apk?token={token}")
        assert res_dl_1.status_code == 200
        assert res_dl_1.headers["content-type"] == "application/vnd.android.package-archive"
        assert "attachment;" in res_dl_1.headers.get("content-disposition", "")

        # Check invitation download count incremented
        db.expire_all()
        reloaded = db.query(DownloadInvitation).filter(DownloadInvitation.token == token).first()
        assert reloaded.download_count >= 1

    finally:
        db.close()

def test_unauthorized_download_attempt_logged():
    res_unauth = client.get("/download/apk?token=completely-invalid-token-12345")
    assert res_unauth.status_code == 403

    db = SessionLocal()
    try:
        log = db.query(SecurityAuditLog).filter(
            SecurityAuditLog.event_type == "UNAUTHORIZED_DOWNLOAD_ATTEMPT"
        ).order_by(SecurityAuditLog.id.desc()).first()
        assert log is not None
        assert "invalid-token" in log.details
    finally:
        db.close()

def test_app_update_check_and_manifest_signature():
    # Check update for current version code 1
    res = client.get("/api/v1/app/check-update?current_version_code=1")
    assert res.status_code == 200
    manifest = res.json()

    assert "manifest_signature" in manifest
    assert "apk_sha256" in manifest
    assert "latest_version_code" in manifest
    assert manifest["latest_version_code"] >= 1

    # Verify HMAC signature
    sig = manifest["manifest_signature"]
    payload = {
        "package_name": "com.bjjewelllers.goldrate",
        "version_name": manifest["latest_version_name"],
        "version_code": manifest["latest_version_code"],
        "apk_sha256": manifest["apk_sha256"],
        "apk_size_bytes": manifest["apk_size_bytes"],
        "signing_cert_fingerprint": manifest["signing_cert_fingerprint"],
        "min_supported_version": 1,
        "is_critical": manifest["is_critical"],
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(',', ':'))
    expected_sig = hmac.new(
        settings.UPDATE_MANIFEST_SECRET.encode('utf-8'),
        canonical.encode('utf-8'),
        hashlib.sha256,
    ).hexdigest()
    assert sig == expected_sig

def test_app_update_detection_logic():
    db = SessionLocal()
    try:
        # Register a v1.1.0 (version_code=2)
        release_v2 = AppUpdateService.register_release(
            db=db,
            version_name="1.1.0",
            version_code=2,
            release_notes="New manufacturing order tracking feature.",
            apk_filename="bj-jewellers-v1.1.0.apk",
            apk_sha256="abcd1234ef0123456789abcdef0123456789abcdef0123456789abcdef012345",
            apk_size_bytes=1600000,
            signing_cert_fingerprint="47:5D:9C:27:EF:4C:73:57:64:B4:83:85:45:C7:17:0A:18:4A:3D:67:FF:60:5D:D0:46:1D:81:4C:98:2A:E7:DF",
            min_supported_version=1,
            is_critical=False,
        )

        res = client.get("/api/v1/app/check-update?current_version_code=1")
        assert res.status_code == 200
        manifest = res.json()
        assert manifest["update_available"] is True
        assert manifest["latest_version_code"] == 2
        assert manifest["latest_version_name"] == "1.1.0"
        assert manifest["download_url"].startswith("/download/apk")

    finally:
        # Clean up v2 release so v1.0.0 remains production latest
        db.query(AppRelease).filter(AppRelease.version_code == 2).delete()
        db.commit()
        db.close()

def test_anti_downgrade_detection():
    # If client sends a version code higher than server latest (e.g., version 99)
    res = client.get("/api/v1/app/check-update?current_version_code=99")
    assert res.status_code == 200
    manifest = res.json()
    assert manifest["is_unsupported_downgrade"] is True
    assert manifest["update_available"] is False
