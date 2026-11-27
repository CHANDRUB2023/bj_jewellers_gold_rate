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
- **Consistency**: Both Version 1.0.0 and Version 1.0.1 signed with identical certificate credentials.

### 1.2 Asymmetric Update Manifest Signing (RSA-2048)
- **Architecture**: Asymmetric RSA-2048 PKCS#1 v1.5 with SHA-256 digest replaces symmetric shared secrets.
- **Private Key**: `storage/keys/update_signing_private_key.pem` stored securely on the backend server; excluded from git via `.gitignore`.
- **Public Key**: `storage/keys/update_signing_public_key.pem` embedded into the Android client (`UpdateVerifier.kt`).
- **Client Verification**: Android app verifies manifest signature prior to prompting for update download.
- **Verification**: Verified in automated tests `test_app_update_check_and_manifest_signature` and `UpdateVerifier.verifyManifestSignature()`.

### 1.3 Secret Segregation & Version Control Protection
- Keystore files (`*.keystore`, `*.jks`, `keystore.properties`), RSA private keys (`*.pem`), and backend `.env` are strictly excluded in `.gitignore`.
- Gitleaks / regex secret audit executed across entire tracked codebase: **0 hardcoded secrets or credentials detected**.
- Sanitized `.env.example` provides structural template without active secrets.

---

## 2. Android Client Application Hardening

### 2.1 Hardware-Backed Device Keystore Authentication (Proof-of-Possession)
- **Key Storage**: Hardware-backed Android KeyStore (`secp256r1` / NIST P-256 Elliptic Curve).
- **Proof-of-Possession**: Device generates a cryptographic challenge signature `SHA256withECDSA` over `"$deviceId:$code:$timestamp"` during activation.
- **Server Verification**: Backend verifies ECDSA signature using device public key. Cloned device IDs without matching private key in hardware Keystore are rejected.
- **Verification**: Automated test `test_keystore_proof_of_possession_verification PASSED`.

### 2.2 Code Shrinking, Obfuscation & Lint Verification
- **Minification**: Enabled (`isMinifyEnabled = true`)
- **Resource Shrinking**: Enabled (`isShrinkResources = true`)
- **APK Footprint**: 1,557,902 bytes (1.48 MB)
- **Dead Code Elimination**: All debug utilities, mock payloads, and test endpoints removed from release bytecode.
- **Symbol Renaming**: Production bytecode obfuscated using standard R8 rules with preserve directives for Retrofit data DTOs only.
- **Android Lint**: Full `lintRelease` audit completed with **BUILD SUCCESSFUL** and 0 fatal errors.

### 2.3 Network Security Configuration
- Configured in `app/src/main/res/xml/network_security_config.xml`.
- Strict enforcement of TLS/HTTPS for external endpoints.
- Cleartext HTTP explicitly restricted to local testing interfaces (`127.0.0.1`, `10.0.2.2`, `localhost`).

---

## 3. Device Authentication & Authorization Architecture

### 3.1 Invalidation of Legacy Codes & Strict Validity Cap
- **Invalidation**: All legacy permanent activation codes (including exposed development codes) permanently invalidated and flagged as used in PostgreSQL.
- **Strict Validity Cap**: `create_activation_code` enforces a hard cap of maximum 30 days (720 hours). No unbounded or permanent codes can be generated.
- **Verification**: Automated test `test_activation_code_max_validity_cap PASSED`.

### 3.2 Owner-Authorized Reactivation
- When an authorized device is revoked, owner can reactivate it by issuing a fresh, expiring, single-use activation code.
- Device status updates to `ACTIVE`, revocation cleared, and `DEVICE_REACTIVATED` security event logged.
- Verification: Automated test `test_device_reactivation_with_fresh_single_use_code PASSED`.

### 3.3 JWT Token Issuance & Tamper Rejection
- Zero-external-dependency RFC 7519 HMAC-SHA256 token issuance.
- Token payload incorporates `device_id`, `status`, `iat`, `exp`, and unique `jti`.
- Tampered token payloads or altered signatures are immediately detected and rejected.
- Verified in automated test `test_tampered_jwt_token_rejection PASSED`.

### 3.4 Device Revocation & Offline Safe Fallback
- Real-time revocation capability through PostgreSQL `authorized_devices.status = 'REVOKED'`.
- Revoked devices receive HTTP 401/403 on subsequent authenticated sync requests.
- Offline standard calculator remains unblocked so artisans and partners can continue local mathematical operations.
- Verified in automated test `test_device_revocation_by_owner PASSED`.

---

## 4. API & Distribution Security

### 4.1 Token-Gated APK Downloads
- Direct APK downloads (`/download/apk`) strictly require valid invitation token or active device bearer token.
- Unauthorized download requests are rejected with HTTP 403 and logged to `security_audit_logs`.
- Verified in automated test `test_unauthorized_download_attempt_logged PASSED`.

### 4.2 Database Protection & SQL Injection Resilience
- All SQL queries constructed through SQLAlchemy ORM parameter binding.
- Vector injection attempts (`' OR '1'='1`, `UNION SELECT`) rejected without 500 errors or table leakage.
- Verified in automated test `test_sql_injection_resilience PASSED`.

---

## 5. Security Audit Finding Summary

| Vulnerability Category | Severity | Initial Status | Mitigation Implemented | Final Verification |
| :--- | :---: | :---: | :---: | :---: |
| Exposed Permanent Activation Code | Critical | Blocker | Permanently invalidated in DB; 30-day cap enforced | **RESOLVED & VERIFIED** |
| Shared Symmetric Update Secret | High | Blocker | Replaced with Asymmetric RSA-2048 PKCS#1 v1.5 | **RESOLVED & VERIFIED** |
| Deterministic Device ID Spoofing | High | Blocker | Hardware Android Keystore EC Proof-of-Possession | **RESOLVED & VERIFIED** |
| Stale Market Rates Green Indicator | Medium | Blocker | Amber visual indicator for stale/delayed benchmarks | **RESOLVED & VERIFIED** |
| Cleartext API Traffic | High | Risk | Restricted to localhost; TLS mandated | **PASSED** |
| Unauthorized APK Download | High | Vulnerable | Token authorization gate & quota tracking | **PASSED** |
| Token Replay / Code Reuse | High | Vulnerable | Atomic single-use code consumption in DB | **PASSED** |
| Hardcoded Credentials in Source | Critical | Risk | Git secret audit: 0 hardcoded secrets | **PASSED** |
| SQL Parameter Injection | Critical | Addressed | SQLAlchemy strict parameterized bindings | **PASSED** |
| Stolen Device Access | High | Risk | Instant Owner Remote Revocation endpoint | **PASSED** |
