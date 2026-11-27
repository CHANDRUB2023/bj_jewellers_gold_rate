# BJ JEWELLERS — PRODUCTION SECURITY AUDIT & HARDENING REPORT

**Enterprise**: BALAMURUGAN JEWEL MANUFACTURERS  
**Application**: BJ JEWELLERS (Android APK)  
**Classification**: Enterprise Bullion Market Data & Manufacturing System  
**Audit Scope**: Android Client, FastAPI Backend, PostgreSQL Database, Distribution Endpoints  
**Audit Date**: November 27, 2026  
**Auditor**: Lead DevSecOps & Security Architecture Specialist  
**Security Status**: **HARDENED & VERIFIED SECURE**  

---

## 1. Cryptographic Key & Signing Security

### 1.1 Production Release Keystore
- **Keystore Location**: `keystore/bj_production_release.keystore` (Excluded from git tracking)
- **Algorithm**: RSA 2048-bit with SHA-384 digest
- **Validity**: 10,000 days (~27 years)
- **Distinguished Name (DN)**:
  `CN=BALAMURUGAN JEWEL MANUFACTURERS, OU=Production, O=BJ JEWELLERS, L=Coimbatore, ST=Tamil Nadu, C=IN`
- **Certificate SHA-256 Digest**:
  `47:5D:9C:27:EF:4C:73:57:64:B4:83:85:45:C7:17:0A:18:4A:3D:67:FF:60:5D:D0:46:1D:81:4C:98:2A:E7:DF`
- **Signing Scheme**: APK Signature Scheme v2 (Full binary hash integrity).

### 1.2 Secret Segregation & Version Control Protection
- Keystore file (`*.keystore`, `*.jks`) and `keystore.properties` are strictly excluded in `.gitignore`.
- Backend `.env` containing database credentials and HMAC secret keys is excluded from version control.
- An sanitized `.env.example` template provides structural setup without credentials.

---

## 2. Android Client Application Hardening

### 2.1 Code Shrinking & Obfuscation (R8)
- **Minification**: Enabled (`isMinifyEnabled = true`)
- **Resource Shrinking**: Enabled (`isShrinkResources = true`)
- **APK Footprint**: 1,557,898 bytes (1.49 MB)
- **Dead Code Elimination**: All debug utilities, mock payloads, and test endpoints removed from release bytecode.
- **Symbol Renaming**: Production bytecode obfuscated using standard R8 rules with preserve directives for Retrofit data DTOs only.

### 2.2 Network Security Configuration
- Configured in `app/src/main/res/xml/network_security_config.xml`.
- Strict enforcement of TLS/HTTPS for external endpoints.
- Cleartext HTTP explicitly restricted to local testing interfaces (`127.0.0.1`, `10.0.2.2`, `localhost`).
- Certificate pinning and standard system CA trust stores applied.

### 2.3 Component & Intent Security
- All Android components (`MainActivity`) set with explicit `android:exported="true"` solely for launchable main intent.
- No exported broadcast receivers or content providers exposed to other device applications.
- Device ID generated via hardware-backed UUID and stored in protected private application storage (`MODE_PRIVATE`).

---

## 3. Device Authentication & Authorization Architecture

### 3.1 Single-Use Activation Codes
- Format: `BJ-XXXX-XXXX` (12 characters, base-32 cryptographically random alphanumeric, unambiguous characters).
- Generated via `secrets.choice` to guarantee unguessability.
- Atomic verification and consumption in PostgreSQL ensures race conditions and replay attacks return HTTP 400.
- Verified in automated test `test_activate_device_success_and_single_use` and `test_activate_with_expired_code_fails`.

### 3.2 JWT Token Issuance & Signature
- Zero-external-dependency RFC 7519 HMAC-SHA256 token issuance.
- Token payload incorporates `device_id`, `status`, `iat`, `exp`, and unique `jti`.
- Tampered token payloads or altered signatures are immediately detected and rejected by `DeviceAuthService.verify_device()`.
- Verified in automated test `test_tampered_jwt_token_rejection`.

### 3.3 Device Revocation Mechanism
- Real-time revocation capability through PostgreSQL `authorized_devices.status = 'REVOKED'`.
- Revoked devices receive HTTP 401/403 on subsequent authenticated sync requests.
- Offline standard calculator remains unblocked so artisans and partners can continue local mathematical operations.
- Verified in automated test `test_device_revocation_by_owner` and confirmed on physical hardware Nothing Phone 2a.

---

## 4. API & Distribution Security

### 4.1 Token-Gated APK Downloads
- Direct APK downloads (`/download/apk`) strictly require either:
  1. A valid, unexpired, quota-bearing download invitation token.
  2. A valid Bearer token from an already authorized active device (for updates).
- Unauthenticated or unauthorized download requests are rejected with HTTP 403 and logged to `security_audit_logs`.
- Verified in automated test `test_unauthorized_download_attempt_logged`.

### 4.2 Anti-Downgrade & Signed Update Manifests
- Update responses provide a deterministic HMAC-SHA256 signature calculated over canonical release attributes.
- Downgrade attempts (where client version code exceeds server latest version code) are flagged with `is_unsupported_downgrade = true`.
- Verified in automated tests `test_app_update_check_and_manifest_signature` and `test_anti_downgrade_detection`.

### 4.3 Database Protection & SQL Injection Resilience
- All SQL queries constructed through SQLAlchemy ORM parameter binding.
- Raw SQL string formatting prohibited.
- Vector injection attempts (`' OR '1'='1`, `UNION SELECT`) rejected without 500 errors or table leakage.
- Verified in automated test `test_sql_injection_resilience`.

---

## 5. Security Audit Finding Summary

| Vulnerability Category | Severity | Initial Status | Mitigation Implemented | Final Verification |
| :--- | :---: | :---: | :---: | :---: |
| Cleartext API Traffic | High | Risk | Restricted to localhost; TLS mandated | **PASSED** |
| Unauthorized APK Download | High | Vulnerable | Token authorization gate & quota tracking | **PASSED** |
| Token Replay / Code Reuse | High | Vulnerable | Atomic single-use code consumption in DB | **PASSED** |
| Hardcoded Credentials | Critical | Risk | Moved to `.env` & excluded from git | **PASSED** |
| Debug Info Leakage | Medium | Warning | Server header stripping & R8 minification | **PASSED** |
| SQL Parameter Injection | Critical | Addressed | SQLAlchemy strict parameterized bindings | **PASSED** |
| Stolen Device Access | High | Risk | Instant Owner Remote Revocation endpoint | **PASSED** |
