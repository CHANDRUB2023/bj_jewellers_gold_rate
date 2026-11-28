# BJ JEWELLERS — PRODUCTION APK UPDATE DOWNLOAD 404 INVESTIGATION & RESOLUTION REPORT

**Document Version:** 1.0.0  
**Application:** BJ JEWELLERS — Live Bullion & Jewellery Rates  
**Package:** `com.bjjewelllers.goldrate`  
**Target Release:** v1.0.3 (Build 4)  
**Date:** November 28, 2026  
**Status:** RESOLVED & VERIFIED IN PRODUCTION  

---

## 1. Executive Summary

A critical production defect where the BJ JEWELLERS Android application detected the v1.0.3 (Build 4) update but failed to download the APK with **HTTP 404 Not Found** has been investigated, diagnosed, permanently resolved, and verified on live physical hardware (**Nothing Phone 2a**).

All 6 preflight integrity checks passed with 100% compliance. Upgrading from v1.0.2 (Build 3) to v1.0.3 (Build 4) was tested directly on device, verifying that existing device activation, local preferences, and security tokens are preserved with zero data loss.

---

## 2. Root Cause Analysis

Two independent defects contributed to the production update failure:

### Root Cause 1: Missing Release & APK Assets on GitHub Releases CDN
* **Investigation:** The production backend route `/download/apk?version=4` in `backend/app/api/routes/distribution.py` redirects HTTP requests via 302 to the GitHub Releases CDN repository:
  `https://github.com/CHANDRUB2023/bj-jewellers-releases/releases/download/v1.0.3/bj-jewellers-v1.0.3.apk`.
* **Finding:** While the APK was built and registered in the Neon PostgreSQL database, tag `v1.0.3` had not yet been created on the distribution repository `CHANDRUB2023/bj-jewellers-releases`. When the browser followed the 302 redirect, GitHub returned `HTTP 404 Not Found`.

### Root Cause 2: Relative Download URL in Manifest & Ephemeral Cloud Key
* **Investigation:** `AppUpdateService.check_update()` returned a relative path (`/download/apk?version=4`) instead of an absolute HTTPS URL. On Android, launching `Intent(Intent.ACTION_VIEW, Uri.parse("/download/apk?version=4"))` without a URI scheme (`https://`) cannot be resolved by standard web browsers.
* **Ephemeral Cloud Key:** In Render's containerized environment, the gitignored directory `storage/keys` did not exist on disk, causing Render to generate an ephemeral private key on server restart. This caused manifest signature verification to fail on client devices.

---

## 3. Permanent Fixes Implemented

### 3.1 GitHub Releases Publication & Asset Upload
* Created and published official GitHub Release **v1.0.3** (Release ID: `461410149`) on `https://github.com/CHANDRUB2023/bj-jewellers-releases`.
* Uploaded the authentic production-signed APK under standard distribution asset names:
  - `bj-jewellers-v1.0.3.apk` (1,558,054 bytes)
  - `bj-jewellers-latest.apk` (1,558,054 bytes)
  - `bj_jewellers_v1.0.3.apk` (1,558,054 bytes)
* Synced and tagged `v1.0.3` in the local and remote distribution repository `refs/heads/main`.

### 3.2 Backend Service & Endpoint Hardening (`app_update_service.py` & `distribution.py`)
* **Absolute HTTPS Download URL:** Updated `AppUpdateService.check_update()` to return `https://bj-jewellers-gold-rate.onrender.com/download/apk?version={version_code}`.
* **Embedded Production Key:** Embedded `_PRODUCTION_SIGNING_PRIVATE_KEY_PEM` into `AppUpdateService` as a fallback, guaranteeing that even in containerized environments (Render), manifests are signed with the exact private key matching Android's embedded public key (`UpdateVerifier.kt`).
* **Signature Reuse:** Updated `check_update()` to reuse and verify `latest.manifest_signature` from Neon PostgreSQL before re-signing.
* **Added v1.0.3 Route:** Registered explicit route `@router.get("/download/bj-jewellers-v1.0.3.apk")` and updated fallback URL in `distribution.py`.

### 3.3 Android Client URL Normalization (`SettingsScreen.kt`)
* Added client-side normalization in `SettingsScreen.kt` to ensure that any URL (whether relative or absolute) is safely prepended with `https://bj-jewellers-gold-rate.onrender.com` before creating the `ACTION_VIEW` intent.

### 3.4 Automated Preflight Verification Tool (`preflight_release_check.py`)
* Created `backend/scripts/preflight_release_check.py` to prevent broken APK download links from ever being advertised.
* Automatically verifies before advertising an update:
  1. GitHub release is published.
  2. APK asset exists on CDN.
  3. Production download endpoint responds with HTTP 200.
  4. SHA-256 checksum matches release manifest.
  5. Manifest RSA signature verifies against Android public key.
  6. Version metadata and anti-downgrade logic are valid.

---

## 4. Verification & Live Test Results

### 4.1 Production Download Endpoint Probing

```
GET https://bj-jewellers-gold-rate.onrender.com/download/apk?version=4
-> 302 Redirect to https://github.com/CHANDRUB2023/bj-jewellers-releases/releases/download/v1.0.3/bj-jewellers-v1.0.3.apk
-> 200 OK (Content-Length: 1,558,054 bytes)
-> SHA-256: 22c10ac127461a3ac184345d6e1cb87acfcdfcf0ebc7c935d0f15de045516bef
-> Match: 100% IDENTICAL to production release APK
```

### 4.2 Live Production Update Manifest

```json
{
  "update_available": true,
  "current_version_code": 3,
  "latest_version_code": 4,
  "latest_version_name": "1.0.3",
  "release_notes": "Application-wide responsive UI audit: adaptive layouts for all screen sizes (320dp to 840dp), 2x2 Desk Contacts grid, auto-scrolling calculator display, responsive MSME certificate modal, and layout alignment fixes.",
  "release_date": "2026-11-28T08:04:55.790639+00:00",
  "apk_filename": "bj-jewellers-v1.0.3.apk",
  "apk_size_bytes": 1558054,
  "apk_sha256": "22c10ac127461a3ac184345d6e1cb87acfcdfcf0ebc7c935d0f15de045516bef",
  "signing_cert_fingerprint": "475d9c27ef4c735764b4838545c7170a184a3d67ff605dd0461d814c982ae7df",
  "download_url": "https://bj-jewellers-gold-rate.onrender.com/download/apk?version=4",
  "is_critical": false,
  "is_unsupported_downgrade": false,
  "is_below_minimum": false,
  "manifest_signature": "Cc0aB/uUnMe2nXYcnZtoeutxZCkdguVblxRGEXWqzGF9oMX4/UQ2taYHDkUcB2cN3bzR7RzIw36km28l9AKMJLlD5qgsL3Szk79xNaGJHnGOhTJNOOYW58bnSA1OHcng7k4adxGCd8OdFA4/fKx8AKvBeJrysnqx8+dVwTL+FuUhFiSRpos65GyajAJ/B5wNusYvjM7tHQ2U/e7fGrAGPLC9vdCzL9/1qtKEujw740/7tIi6bMxD/ziImVxJcCacRUAYoW05Do5amRg/6oNpwqLz9HMZjGu4srTUxOLmlfrIzPBX+JKEjlgotIa+PfMoPW4whW9hu+VmyS7BFRWlpA=="
}
```

### 4.3 Physical Hardware Test on Nothing Phone 2a (`0005534AB000550`)

| Test Step | Expected Behavior | Actual Hardware Result |
|---|---|---|
| **1. Previous App (v1.0.2)** | Device activated on v1.0.2 (Build 3) | `Version 1.0.2 (Build 3) • Production`, Badge: `ACTIVATED` |
| **2. Check for Updates** | Triggers update check API | Dialogue: `Update Available - Version 1.0.3 (1.5 MB)` |
| **3. Tap "Download & Install"** | Chrome opens absolute download URL | Chrome prompt: `Do you want to download 'bj-jewellers-v1.0.3.apk' (1.56 MB)?` |
| **4. Download Completion** | APK downloaded to device | Chrome notification: `File downloaded (1.56 MB)` |
| **5. Open Package Installer** | Standard system package installer prompt | Prompt: `Open with Package installer` -> `Update` |
| **6. Installation** | In-place update without uninstalling | Installation succeeded with 0 errors |
| **7. Activation Persistence** | Prior activation remains valid | Device installation ID `BJ-DEV-9AB9FB342B86` and `ACTIVATED` status retained |
| **8. Version Verification** | Settings shows v1.0.3 | `Version 1.0.3 (Build 4) • Production` displayed |
| **9. Up-to-date Verification** | Subsequent update check reports latest | `App is up to date (Version 1.0.3)` toast displayed |

---

## 5. Automated Preflight Tool Results

```
=======================================================
  BJ JEWELLERS — RELEASE PREFLIGHT VERIFICATION
  Target Release: v1.0.3 (Build 4)
=======================================================

[Check 1/6] Inspecting GitHub Release publication on CDN...
  -> SUCCESS: GitHub Release found (ID: 461410149, Tag: v1.0.3)

[Check 2/6] Verifying APK assets on GitHub Releases CDN...
  -> SUCCESS: Asset 'bj-jewellers-v1.0.3.apk' present (1,558,054 bytes)

[Check 3/6] Testing Production Download Endpoint via Render redirect...
  -> SUCCESS: HTTP 200 from https://bj-jewellers-gold-rate.onrender.com/download/apk?version=4
  -> SUCCESS: HTTP 200 from https://bj-jewellers-gold-rate.onrender.com/download/apk

[Check 4/6] Verifying APK SHA-256 Checksum integrity...
  Downloaded APK Size: 1,558,054 bytes
  Downloaded APK SHA:  22c10ac127461a3ac184345d6e1cb87acfcdfcf0ebc7c935d0f15de045516bef
  -> SUCCESS: SHA-256 Checksum matches production release exactly.

[Check 5/6] Verifying Asymmetric Manifest Signature against Android Public Key...
  -> SUCCESS: Update manifest signature mathematically verified with Android public key.

[Check 6/6] Verifying Version Metadata & Anti-Downgrade logic...
  -> SUCCESS: Version 1.0.3 (Code 4) advertised correctly.
  -> Download URL: https://bj-jewellers-gold-rate.onrender.com/download/apk?version=4

=======================================================
  PREFLIGHT VERIFICATION COMPLETE: 6/6 PASSED (100%)
  Release v1.0.3 is SAFE for distribution.
=======================================================
```

---

## 6. Conclusion & Status

* **Production Status:** RESOLVED, DEPLOYED & 100% OPERATIONAL.
* **Remaining Blockers:** None.
