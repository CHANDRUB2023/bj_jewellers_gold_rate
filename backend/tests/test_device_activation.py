import pytest
from datetime import datetime, timezone, timedelta
from fastapi.testclient import TestClient

from app.main import app
from app.db.session import SessionLocal, init_db
from app.db.models import AuthorizedDevice, ActivationCode, SecurityAuditLog
from app.services.device_auth_service import DeviceAuthService

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def setup_db():
    init_db()

def test_generate_activation_code_format():
    db = SessionLocal()
    try:
        code = DeviceAuthService.create_activation_code(
            db=db,
            label="Artisan Unit 1",
            hours_valid=720,
        )
        assert code.startswith("BJ-")
        assert len(code) == 12  # BJ-XXXX-XXXX

        act = db.query(ActivationCode).filter(ActivationCode.code == code).first()
        assert act is not None
        assert act.is_used is False
        assert act.device_label == "Artisan Unit 1"
    finally:
        db.close()

def test_activate_device_success_and_single_use():
    db = SessionLocal()
    try:
        code = DeviceAuthService.create_activation_code(
            db=db,
            label="Showroom Tablet",
            hours_valid=168,
        )
        device_id = "BJ-TEST-DEV-001"

        # 1. First activation must succeed
        payload = {
            "device_id": device_id,
            "activation_code": code,
            "device_label": "Showroom Tablet",
            "app_version": "1.0.0",
            "android_version": "14",
        }
        res = client.post("/api/v1/auth/activate", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert data["status"] in ["ACTIVE", "success"]
        assert "access_token" in data
        assert "refresh_token" in data

        access_token = data["access_token"]

        # 2. Check DB state: code must now be marked used
        db.expire_all()
        reloaded_code = db.query(ActivationCode).filter(ActivationCode.code == code).first()
        assert reloaded_code.is_used is True
        assert reloaded_code.used_by_device_id == device_id

        # 3. Second activation attempt with the SAME code must fail (Single-use enforcement)
        res_replay = client.post("/api/v1/auth/activate", json={
            "device_id": "BJ-TEST-DEV-002",
            "activation_code": code,
            "app_version": "1.0.0",
        })
        assert res_replay.status_code == 400
        assert "already" in res_replay.json()["detail"].lower()

        # 4. Status endpoint verification
        res_status = client.get(
            f"/api/v1/auth/status?device_id={device_id}",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert res_status.status_code == 200
        status_data = res_status.json()
        assert status_data["status"] == "ACTIVE"

    finally:
        db.close()

def test_activate_with_expired_code_fails():
    db = SessionLocal()
    try:
        code = DeviceAuthService.create_activation_code(
            db=db,
            label="Expired Unit",
            hours_valid=1,
        )
        code_obj = db.query(ActivationCode).filter(ActivationCode.code == code).first()
        code_obj.expires_at = datetime.now(timezone.utc) - timedelta(hours=1)
        db.commit()

        res = client.post("/api/v1/auth/activate", json={
            "device_id": "BJ-TEST-DEV-EXPIRED",
            "activation_code": code,
            "app_version": "1.0.0",
        })
        assert res.status_code == 400
        assert "expired" in res.json()["detail"].lower()
    finally:
        db.close()

def test_activate_with_invalid_code_fails():
    res = client.post("/api/v1/auth/activate", json={
        "device_id": "BJ-TEST-DEV-INVALID",
        "activation_code": "BJ-FAKE-CODE",
        "app_version": "1.0.0",
    })
    assert res.status_code == 400
    assert "invalid" in res.json()["detail"].lower()

def test_device_revocation_by_owner():
    db = SessionLocal()
    try:
        code = DeviceAuthService.create_activation_code(
            db=db,
            label="Revocable Device",
            hours_valid=168,
        )
        device_id = "BJ-TEST-DEV-REVOKE"

        # Activate
        res = client.post("/api/v1/auth/activate", json={
            "device_id": device_id,
            "activation_code": code,
            "app_version": "1.0.0",
        })
        assert res.status_code == 200
        token = res.json()["access_token"]
        refresh_token = res.json()["refresh_token"]

        # Revoke device
        revoked = DeviceAuthService.revoke_device(db, device_id, reason="Lost tablet")
        assert revoked is True

        db.expire_all()
        dev_obj = db.query(AuthorizedDevice).filter(AuthorizedDevice.device_id == device_id).first()
        assert dev_obj.status == "REVOKED"

        # Check status endpoint reflects revocation or unauthorized token
        res_status = client.get(
            f"/api/v1/auth/status?device_id={device_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert res_status.status_code in [401, 403]

        # Refresh token must fail for revoked device
        res_refresh = client.post("/api/v1/auth/refresh", json={
            "refresh_token": refresh_token,
            "device_id": device_id,
        })
        assert res_refresh.status_code == 403

    finally:
        db.close()
