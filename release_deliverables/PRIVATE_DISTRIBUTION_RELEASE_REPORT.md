# BJ JEWELLERS — PRIVATE DISTRIBUTION RELEASE PACKAGE REPORT

**Enterprise**: BALAMURUGAN JEWEL MANUFACTURERS  
**Application Name**: BJ JEWELLERS  
**Package Identifier**: `com.bjjewelllers.goldrate`  
**Version**: 1.0.0 (Version Code: 1)  
**Distribution Channel**: Private Enterprise Direct Distribution (Google Play Store Not Required)  
**Release Date**: November 27, 2026  
**Status**: **OFFICIALLY RELEASED & ARCHIVED**  

---

## 1. Verified Release Binary Artifacts

| Property | Value |
| :--- | :--- |
| **Release APK Filename** | `bj-jewellers-v1.0.0.apk` |
| **Internal Project Location** | `app/build/outputs/apk/release/app-release.apk` |
| **Distribution Storage Location** | `backend/storage/releases/bj-jewellers-v1.0.0.apk` |
| **File Size** | **1,557,898 bytes** (1.49 MB) |
| **SHA-256 Checksum** | `2697f02e4dca0ac32d3b0962999f7c88061ff6693b1e99084b8525c56a313e30` |
| **Signing Key Alias** | `bjjewellers` |
| **Signing Certificate DN** | `CN=BALAMURUGAN JEWEL MANUFACTURERS, OU=Production, O=BJ JEWELLERS, L=Coimbatore, ST=Tamil Nadu, C=IN` |
| **Certificate SHA-256 Fingerprint** | `47:5D:9C:27:EF:4C:73:57:64:B4:83:85:45:C7:17:0A:18:4A:3D:67:FF:60:5D:D0:46:1D:81:4C:98:2A:E7:DF` |
| **Signing Scheme** | APK Signature Scheme v2 (Full binary hash integrity) |
| **Minimum Android SDK** | API 26 (Android 8.0 Oreo) |
| **Target Android SDK** | API 35 (Android 15) |

---

## 2. Private Distribution Architecture & Workflow

### 2.1 Owner Invitation Generation
1. Enterprise administrators access the private Owner Management Portal at `/admin/portal`.
2. A single-use or quota-limited download invitation is generated (e.g., for an artisan workshop or partner showroom).
3. The generated download link contains a cryptographically random 32-byte URL-safe token:
   `https://bj-jewellers.com/download?token=SECURE_INVITATION_TOKEN`

### 2.2 Authorized APK Download
1. Recipient opens the link on their mobile device or desktop browser.
2. The server verifies token validity, expiration, and remaining download quota.
3. Upon clicking "Download Official APK", the client initiates streamed binary transfer with `Content-Disposition: attachment; filename="bj-jewellers-v1.0.0.apk"`.
4. The remaining download count is decremented in PostgreSQL `download_invitations`.
5. When quota reaches zero or expiration passes, further download attempts are rejected with HTTP 403 and logged to `security_audit_logs`.

### 2.3 One-Time Device Activation
1. Upon installing and launching the APK, the device presents the `DeviceActivationScreen`.
2. The user shares their generated Device Installation ID (`BJ-DEV-XXXXXXXXXXXX`) with the business owner.
3. The owner issues a single-use activation code (`BJ-XXXX-XXXX`).
4. Entering the code binds the device hardware ID in PostgreSQL `authorized_devices` and transitions the app to the live market dashboard.

### 2.4 In-App Signed Update Mechanism
1. The app periodically or on manual user tap ("Settings -> Check for Updates") queries `/api/v1/app/check-update`.
2. The backend responds with an HMAC-SHA256 signed manifest containing the latest version, size, SHA-256 checksum, and release notes.
3. If an update is available, the app displays the official update dialog allowing direct download and install.
