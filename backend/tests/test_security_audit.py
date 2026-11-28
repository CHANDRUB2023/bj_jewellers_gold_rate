import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.db.session import SessionLocal, init_db
from app.db.models import SecurityAuditLog
from app.services.device_auth_service import DeviceAuthService

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def setup_db():
    init_db()

def test_sql_injection_resilience():
    # Attempt SQL injection vectors across various endpoints
    sqli_vectors = [
        "' OR '1'='1",
        "'; DROP TABLE authorized_devices; --",
        "1 UNION SELECT 1, 'admin', 'pass' --",
        "admin'--",
    ]
    for vector in sqli_vectors:
        # Auth status
        res = client.get(f"/api/v1/auth/status?device_id={vector}")
        assert res.status_code in [200, 400, 401, 403, 404]  # Safe rejection, never unhandled 500 error or SQL dump

        # History endpoint
        res2 = client.get(f"/api/v1/rates/history?instrument={vector}")
        assert res2.status_code in [200, 400, 422]

def test_path_traversal_prevention_on_download():
    traversal_vectors = [
        "../../etc/passwd",
        "..\\..\\windows\\system32\\cmd.exe",
        "....//....//app.env",
    ]
    for path in traversal_vectors:
        res = client.get(f"/download/apk?version={path}")
        assert res.status_code in [400, 403, 404, 422]
        assert "password" not in res.text.lower()

def test_tampered_jwt_token_rejection():
    db = SessionLocal()
    try:
        # Valid activation
        code = DeviceAuthService.create_activation_code(db, "Tamper Device", 24)
        res = client.post("/api/v1/auth/activate", json={
            "device_id": "BJ-TEST-TAMPER-001",
            "activation_code": code,
            "app_version": "1.0.0",
        })
        assert res.status_code == 200
        token = res.json()["access_token"]

        # Tamper token (modify signature portion)
        parts = token.split(".")
        tampered_token = f"{parts[0]}.{parts[1]}.badsignature123"

        # Verify device with tampered token
        verified = DeviceAuthService.verify_device(db, tampered_token)
        assert verified is None
    finally:
        db.close()

def test_security_headers_on_responses():
    res = client.get("/health")
    assert res.status_code == 200
    headers = res.headers
    # Check that headers do not leak internal server details
    assert "x-powered-by" not in headers or "fastapi" not in headers.get("x-powered-by", "").lower()

def test_public_website_pages_render():
    res_home = client.get("/")
    assert res_home.status_code == 200
    assert "BJ JEWELLERS" in res_home.text
    assert "BALAMURUGAN JEWEL MANUFACTURERS" in res_home.text

    res_dl = client.get("/download")
    assert res_dl.status_code == 200
    assert "Download" in res_dl.text

    res_policy = client.get("/privacy-policy")
    assert res_policy.status_code == 200
    assert "Privacy Policy" in res_policy.text

    res_privacy = client.get("/privacy")
    assert res_privacy.status_code == 200
    assert "Privacy Policy" in res_privacy.text

    res_terms = client.get("/terms")
    assert res_terms.status_code == 200
    assert "Terms" in res_terms.text

    res_terms_cond = client.get("/terms-and-conditions")
    assert res_terms_cond.status_code == 200
    assert "Terms" in res_terms_cond.text

