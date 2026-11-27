import pytest
import base64
from datetime import datetime, timezone, timedelta
from fastapi.testclient import TestClient
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes, serialization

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

def test_activation_code_max_validity_cap():
    db = SessionLocal()
    try:
        # Attempt to create an unbounded/permanent code with 100,000 hours
        code = DeviceAuthService.create_activation_code(
            db=db,
            label="Attempted Permanent Code",
            hours_valid=100000,
        )
        act = db.query(ActivationCode).filter(ActivationCode.code == code).first()
        assert act is not None
        max_allowed_expiry = datetime.now(timezone.utc) + timedelta(hours=721)
        assert act.expires_at <= max_allowed_expiry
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

def test_device_reactivation_with_fresh_single_use_code():
    db = SessionLocal()
    try:
        device_id = "BJ-TEST-DEV-REACTIVATE"

        # 1. Initial activation
        code1 = DeviceAuthService.create_activation_code(db, "Reactivate Unit", 72)
        res1 = client.post("/api/v1/auth/activate", json={
            "device_id": device_id,
            "activation_code": code1,
            "app_version": "1.0.0",
        })
        assert res1.status_code == 200

        # 2. Revoke device
        DeviceAuthService.revoke_device(db, device_id, reason="Suspected lost")
        dev = db.query(AuthorizedDevice).filter(AuthorizedDevice.device_id == device_id).first()
        assert dev.status == "REVOKED"

        # 3. Owner issues a fresh, unexpired single-use code
        code2 = DeviceAuthService.create_activation_code(db, "Reactivate Unit Recovered", 72)

        # 4. Device reactivates with fresh code
        res2 = client.post("/api/v1/auth/activate", json={
            "device_id": device_id,
            "activation_code": code2,
            "app_version": "1.0.0",
        })
        assert res2.status_code == 200
        new_token = res2.json()["access_token"]
        assert new_token is not None

        # 5. Device is ACTIVE again
        db.expire_all()
        dev_reloaded = db.query(AuthorizedDevice).filter(AuthorizedDevice.device_id == device_id).first()
        assert dev_reloaded.status == "ACTIVE"
        assert dev_reloaded.revoked_at is None

        # Status endpoint succeeds with new token
        res_status = client.get(
            f"/api/v1/auth/status?device_id={device_id}",
            headers={"Authorization": f"Bearer {new_token}"},
        )
        assert res_status.status_code == 200
        assert res_status.json()["status"] == "ACTIVE"
    finally:
        db.close()

def test_keystore_proof_of_possession_verification():
    # Generate an EC keypair (P-256) simulating AndroidKeyStore
    priv_key = ec.generate_private_key(ec.SECP256R1())
    pub_der = priv_key.public_key().public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    pub_b64 = base64.b64encode(pub_der).decode('utf-8')

    db = SessionLocal()
    try:
        code = DeviceAuthService.create_activation_code(db, "KeyStore POP Unit", 72)
        device_id = "BJ-TEST-DEV-KEYSTORE-POP"
        timestamp = 1795758000

        # Sign challenge: "device_id:code:timestamp"
        challenge_data = f"{device_id}:{code}:{timestamp}"
        signature = priv_key.sign(
            challenge_data.encode('utf-8'),
            ec.ECDSA(hashes.SHA256()),
        )
        sig_b64 = base64.b64encode(signature).decode('utf-8')

        # 1. Activation with valid proof-of-possession must succeed
        res = client.post("/api/v1/auth/activate", json={
            "device_id": device_id,
            "activation_code": code,
            "public_key": pub_b64,
            "pop_signature": sig_b64,
            "timestamp": timestamp,
            "app_version": "1.0.0",
        })
        assert res.status_code == 200
        assert res.json()["status"] in ["ACTIVE", "success"]

        # Verify public key saved in DB
        db.expire_all()
        dev = db.query(AuthorizedDevice).filter(AuthorizedDevice.device_id == device_id).first()
        assert dev.public_key == pub_b64

        # 2. Activation attempt with tampered proof-of-possession signature must fail
        code_tamper = DeviceAuthService.create_activation_code(db, "Tampered POP Unit", 72)
        bad_sig = base64.b64encode(b"completely_invalid_signature_bytes_12345678").decode('utf-8')
        res_bad = client.post("/api/v1/auth/activate", json={
            "device_id": "BJ-TEST-DEV-TAMPERED-POP",
            "activation_code": code_tamper,
            "public_key": pub_b64,
            "pop_signature": bad_sig,
            "timestamp": timestamp,
            "app_version": "1.0.0",
        })
        assert res_bad.status_code == 400
        assert "proof-of-possession" in res_bad.json()["detail"].lower()
    finally:
        db.close()
