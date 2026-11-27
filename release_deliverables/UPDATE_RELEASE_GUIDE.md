# BJ JEWELLERS — APPLICATION UPDATE RELEASE & DISTRIBUTION GUIDE

This guide explains how to release future versions of the BJ JEWELLERS Android application and how client devices receive secure updates.

---

## 1. How Client Devices Check for Updates

The BJ JEWELLERS app includes a built-in cryptographic update mechanism:
1. Users can open the sidebar, tap **Settings**, and tap **Check for Updates**.
2. The client queries `GET /api/v1/app/check-update?current_version_code=<VERSION>`.
3. If a newer release is registered on the server:
   - The app verifies the deterministic HMAC-SHA256 signature on the update manifest.
   - A modal dialog appears displaying the new version number, file size, release notes ("What's New"), and a gold **Download & Install** button.
   - Tapping the button downloads the new APK directly using the device's authorized Bearer token.
   - The device prompts the user to confirm the update. All existing device settings and activation status are preserved during upgrade.

---

## 2. Release Management Workflow for Business Administrators

When releasing a new version (e.g., Version 1.1.0, Build Code 2):

### Step 1: Bump Version in Android Project
In `app/build.gradle.kts`:
```kotlin
defaultConfig {
    versionCode = 2
    versionName = "1.1.0"
}
```

### Step 2: Build the Production Signed Release APK
Run the assembleRelease task:
```powershell
./gradlew app:assembleRelease
```
The APK will be compiled, minified with R8, and signed with `keystore/bj_production_release.keystore`.

### Step 3: Copy APK and Register Release in PostgreSQL
Run the registration command on the backend server:
```python
from app.db.session import SessionLocal
from app.services.app_update_service import AppUpdateService
import os, hashlib

apk_path = "storage/releases/bj-jewellers-v1.1.0.apk"
size_bytes = os.path.getsize(apk_path)
with open(apk_path, "rb") as f:
    sha256 = hashlib.sha256(f.read()).hexdigest()

db = SessionLocal()
AppUpdateService.register_release(
    db=db,
    version_name="1.1.0",
    version_code=2,
    release_notes="Enhanced order tracking and improved Tamil rate ticker.",
    apk_filename="bj-jewellers-v1.1.0.apk",
    apk_sha256=sha256,
    apk_size_bytes=size_bytes,
    signing_cert_fingerprint="47:5D:9C:27:EF:4C:73:57:64:B4:83:85:45:C7:17:0A:18:4A:3D:67:FF:60:5D:D0:46:1D:81:4C:98:2A:E7:DF",
    min_supported_version=1,
    is_critical=False,
)
```
Once registered, all authorized client devices will immediately detect the update on their next check.
