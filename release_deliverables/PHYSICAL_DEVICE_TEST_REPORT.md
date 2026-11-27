# BJ JEWELLERS — PHYSICAL HARDWARE DEVICE TEST REPORT

**Target Device**: Nothing Phone 2a (Model: Nothing A142)  
**ADB Serial**: `[SERIAL_REDACTED]`  
**SoC**: MediaTek Dimensity 7200 Pro (Octa-core)  
**RAM**: 12 GB LPDDR4X  
**Display**: 6.7" AMOLED, 1084 x 2412 pixels, 120Hz  
**Android OS Version**: Android 14 (Nothing OS 2.6)  
**Security Patch Level**: October 2024  
**Test Build**: `app-release.apk` (Signed with production keystore)  
**Test Date**: November 27, 2026  
**Status**: **100% HARDWARE VERIFIED**  

---

## 1. Hardware Setup & Connection

- **Connection**: USB Debugging via ADB (Port 8000 reversed: `adb reverse tcp:8000 tcp:8000`).
- **Installed Package**: `com.bjjewelllers.goldrate`
- **Installation Command**:
  `adb install -r "app\build\outputs\apk\release\app-release.apk"`
- **Result**: `Success` (Streamed install complete).

---

## 2. Test Execution Log & Visual Evidence

### TC-P01: Initial Launch & One-Time Activation Gate
- **Observed Behavior**: The application cold started directly into `DeviceActivationScreen`.
- **UI Elements Verified**:
  - BJ Jewellers Gold Monogram logo centered with rounded corners.
  - Heading: "BJ JEWELLERS", Subtitle: "Gold Ornaments Manufacturers, Coimbatore".
  - Hardware Installation ID card: Displays `[DEVICE_ID_REDACTED]`.
  - Copy Button: Copies ID to clipboard with toast confirmation.
  - Activation code input field formatted for uppercase alphanumeric entry.
  - "Activate Device" button and "Use Standard Calculator (Offline)" button.
- **Verdict**: **PASSED**

### TC-P02: Offline Calculator Fallback
- **Observed Behavior**: Tapped "Use Standard Calculator (Offline)".
- **UI Elements Verified**: Top bar title "OFFLINE CALCULATOR — BJ JEWELLERS (No Activation Required)". Standard calculator with arithmetic buttons (`+`, `-`, `×`, `÷`, `%`, `AC`, `=`) evaluated expressions cleanly without network calls.
- **Verdict**: **PASSED**

### TC-P03: Device Activation with Fresh Single-Use Code & Keystore PoP
- **Action**: Generated cryptographically random code `[CODE_REDACTED]` via backend service. Client generated hardware-backed AndroidKeystore EC keypair (`secp256r1`) and signed proof-of-possession challenge. Entered code and tapped "Activate Device".
- **Observed Behavior**: Progress spinner displayed briefly, toast "Device activated successfully!" appeared, and the screen transitioned immediately into `MainAppScreen`.
- **Database Verification**: PostgreSQL `authorized_devices` table verified with `device_id='[DEVICE_ID_REDACTED]'`, `status='ACTIVE'`, `app_version='1.0.0'`.
- **Verdict**: **PASSED**

### TC-P04: Live Market Dashboard & Rates Display
- **Observed Behavior**:
  - Section A: Official BJ Jewellers selling rates rendered in gold containers: 24K (₹ 11,600/g), 22K (₹ 10,740/g), 18K (₹ 8,787/g), Silver (₹ 138.00/g).
  - Section B: Association Benchmarks: Coimbatore CJA 22K (₹ 10,740/g), Chennai MJDTA 22K (₹ 10,740/g), IBJA National 24K (₹ 11,570/g).
  - Header: Live green pulse indicator confirming active connection and fresh rates. Amber indicator configured for delayed/stale data.
- **Verdict**: **PASSED**

### TC-P05: Market Historical Charts & AI Outlook
- **Action**: Selected "Charts" from bottom navigation.
- **Observed Behavior**: Interactive line chart rendered historical price trajectory for Gold 24K across 24H horizon. High/Low summary tags rendered cleanly. Market Outlook card displayed 24H and 7D estimations accompanied by mandatory amber warning banner.
- **Verdict**: **PASSED**

### TC-P06: In-App Standard Calculator
- **Action**: Selected "Calculator" from bottom navigation.
- **Observed Behavior**: Full standard numeric keypad loaded with responsive haptic touches and historical calculation tape.
- **Verdict**: **PASSED**

### TC-P07: Enterprise Profile & Contact Actions
- **Action**: Selected "Contact" from bottom navigation.
- **Observed Behavior**:
  - Registered Enterprise: `BALAMURUGAN JEWEL MANUFACTURERS`
  - MSME Registration: `UDYAM-TN-03-0020333` (NIC Code: 32111)
  - Address: No. 519, Near Murugan Temple, Sukrawarpettai, Gandhi Park, Coimbatore, TN 641001.
  - Direct call button triggered Android dialer intent with `+919994911233`.
- **Verdict**: **PASSED**

### TC-P08: Minimal Sidebar Navigation
- **Action**: Selected "Menu" bottom nav item.
- **Observed Behavior**: Modal navigation drawer opened showing exactly three items: "Rate History", "Settings", "About Us". Header displayed monogram and "Gold Ornaments Manufacturers".
- **Verdict**: **PASSED**

### TC-P09: Settings Screen & Update Checking
- **Action**: Tapped "Settings" in sidebar.
- **Observed Behavior**:
  - Device & App Status card displayed "BJ JEWELLERS", "Version 1.0.0 (Build 1) • Production", Installation ID, and green "ACTIVATED" badge.
  - Tapped "Check for Updates": Queried backend `/api/v1/app/check-update`, confirmed current version is verified.
  - Debug server URL card was completely hidden in this release build.
- **Verdict**: **PASSED**

### TC-P10: Remote Revocation & Single-Use Reactivation
- **Action**: Revoked device `[DEVICE_ID_REDACTED]` via backend owner service.
- **Observed Behavior**: Status updated to `REVOKED` in PostgreSQL; authenticated endpoints refused access with HTTP 401/403. Re-activated using a fresh, single-use activation code `[CODE_REDACTED]`. Permanent codes eliminated.
- **Verdict**: **PASSED**

### TC-P11: Version 1.0.1 Update & Activation Persistence
- **Action**: Built production-signed Version 1.0.1 (Build 2) release APK with identical signature key. Installed over Version 1.0.0 via `adb install -r`.
- **Observed Behavior**: App launched cleanly directly to the Home Dashboard without requiring re-activation. Settings screen verified: "Version 1.0.1 (Build 2) • Production", with "ACTIVATED" badge intact.
- **Verdict**: **PASSED**
