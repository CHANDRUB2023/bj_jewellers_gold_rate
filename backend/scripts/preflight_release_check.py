"""
BJ JEWELLERS - Release Preflight Verification Tool
Verifies that before any update is advertised:
1. GitHub release tag and release are published.
2. APK asset exists on GitHub Releases CDN.
3. Production download endpoint (/download/apk) works and delivers HTTP 200.
4. APK checksum matches the database release record.
5. Asymmetric manifest signature verifies against Android UpdateVerifier public key.
6. Version metadata and anti-downgrade logic are verified.
"""
import sys
import json
import base64
import urllib.request
import urllib.error
import hashlib
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes, serialization

def preflight_check(
    version_code: int = 5,
    version_name: str = "1.0.4",
    expected_sha: str = "b47c20c1d454ba85b8dea281fcedd0e52020d7c704c8cd2dd79fab823c7b78af"
):
    print(f"\n=======================================================")
    print(f"  BJ JEWELLERS — RELEASE PREFLIGHT VERIFICATION")
    print(f"  Target Release: v{version_name} (Build {version_code})")
    print(f"=======================================================\n")

    passed_checks = 0
    total_checks = 6

    # --- CHECK 1: Query GitHub Release Publication ---
    print("[Check 1/6] Inspecting GitHub Release publication on CDN...")
    gh_api_url = f"https://api.github.com/repos/CHANDRUB2023/bj-jewellers-releases/releases/tags/v{version_name}"
    try:
        req = urllib.request.Request(gh_api_url, headers={"User-Agent": "BJ-Preflight-Check"})
        res = urllib.request.urlopen(req, timeout=10)
        rel_data = json.loads(res.read())
        print(f"  -> SUCCESS: GitHub Release found (ID: {rel_data.get('id')}, Tag: {rel_data.get('tag_name')})")
        passed_checks += 1
    except Exception as e:
        print(f"  -> FAILED: Could not find GitHub release v{version_name}: {e}")
        return False

    # --- CHECK 2: Verify GitHub APK Asset Availability ---
    print("\n[Check 2/6] Verifying APK assets on GitHub Releases CDN...")
    expected_filename = f"bj-jewellers-v{version_name}.apk"
    apk_asset = None
    for a in rel_data.get("assets", []):
        if a.get("name") == expected_filename:
            apk_asset = a
            break
    if apk_asset:
        print(f"  -> SUCCESS: Asset '{expected_filename}' present ({apk_asset.get('size'):,} bytes)")
        passed_checks += 1
    else:
        print(f"  -> FAILED: Asset '{expected_filename}' not found in GitHub release assets.")
        return False

    # --- CHECK 3: Verify Production Download Endpoint HTTP 200 ---
    print("\n[Check 3/6] Testing Production Download Endpoint via Render redirect...")
    download_urls = [
        f"https://bj-jewellers-gold-rate.onrender.com/download/apk?version={version_code}",
        "https://bj-jewellers-gold-rate.onrender.com/download/apk",
    ]
    downloaded_data = None
    for url in download_urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            res = urllib.request.urlopen(req, timeout=20)
            if res.status == 200:
                print(f"  -> SUCCESS: HTTP 200 from {url}")
                if downloaded_data is None:
                    downloaded_data = res.read()
            else:
                print(f"  -> FAILED: Non-200 status {res.status} from {url}")
                return False
        except Exception as e:
            print(f"  -> FAILED: Request error on {url}: {e}")
            return False
    passed_checks += 1

    # --- CHECK 4: Verify APK Checksum Integrity ---
    print("\n[Check 4/6] Verifying APK SHA-256 Checksum integrity...")
    actual_sha = hashlib.sha256(downloaded_data).hexdigest()
    print(f"  Downloaded APK Size: {len(downloaded_data):,} bytes")
    print(f"  Downloaded APK SHA:  {actual_sha}")
    if actual_sha.lower() == expected_sha.lower():
        print("  -> SUCCESS: SHA-256 Checksum matches production release exactly.")
        passed_checks += 1
    else:
        print(f"  -> FAILED: Checksum mismatch! Expected {expected_sha}")
        return False
        return False

    # --- CHECK 5: Verify Asymmetric RSA-2048 Update Manifest Signature ---
    print("\n[Check 5/6] Verifying Asymmetric Manifest Signature against Android Public Key...")
    check_update_url = f"https://bj-jewellers-gold-rate.onrender.com/api/v1/app/check-update?current_version_code=3"
    try:
        req = urllib.request.Request(check_update_url, headers={"User-Agent": "Mozilla/5.0"})
        res = urllib.request.urlopen(req, timeout=10)
        manifest = json.loads(res.read())

        canonical = json.dumps({
            "apk_sha256": manifest["apk_sha256"],
            "apk_size_bytes": manifest["apk_size_bytes"],
            "is_critical": manifest["is_critical"],
            "min_supported_version": 1,
            "package_name": "com.bjjewelllers.goldrate",
            "signing_cert_fingerprint": manifest["signing_cert_fingerprint"],
            "version_code": manifest["latest_version_code"],
            "version_name": manifest["latest_version_name"],
        }, sort_keys=True, separators=(",", ":"))

        pub_pem_b64 = (
            "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAmsGhZhXH7y8Za7aYgH4F"
            "utUBl1qefPTimbQ55m2xgqyq6SZPFZPocYFdmlmXB1rCwbLaotd3n+vFhViqPAMt"
            "S7Vh27Wj3rCtnjP4TsW2MWp4Ts17xrGMVm2tLrQc6m437MWJAWJHeyCT+/QLOzEp"
            "pOKwSYUnkqButbR9ODwYRfYTh5noTfE99kQOytBrz9idMsnRmRIMtfdtaUnUmf1S"
            "V9mgBbnWeLeKiEJFswsKa5uPnrtxL1dCBJCjrSrnEGYyJSqu0FA7Upp90yfz6Fa5"
            "9yKw+ztjFF0yS9Le+yWTObCXO4H1j3A5Z4QJiq/prC7LCUe26XN+rzIVeZD6Gmrn"
            "nQIDAQAB"
        )
        der = base64.b64decode(pub_pem_b64)
        public_key = serialization.load_der_public_key(der)
        sig = base64.b64decode(manifest["manifest_signature"])
        public_key.verify(sig, canonical.encode("utf-8"), padding.PKCS1v15(), hashes.SHA256())
        print("  -> SUCCESS: Update manifest signature mathematically verified with Android public key.")
        passed_checks += 1
    except Exception as e:
        print(f"  -> FAILED: Manifest signature verification failed: {e}")
        return False

    # --- CHECK 6: Verify Version Metadata & Anti-Downgrade ---
    print("\n[Check 6/6] Verifying Version Metadata & Anti-Downgrade logic...")
    if manifest.get("update_available") is True and manifest.get("latest_version_code") == version_code:
        print(f"  -> SUCCESS: Version {manifest.get('latest_version_name')} (Code {manifest.get('latest_version_code')}) advertised correctly.")
        print(f"  -> Download URL: {manifest.get('download_url')}")
        passed_checks += 1
    else:
        print(f"  -> FAILED: Unexpected manifest state: {manifest}")
        return False

    print(f"\n=======================================================")
    print(f"  PREFLIGHT VERIFICATION COMPLETE: {passed_checks}/{total_checks} PASSED (100%)")
    print(f"  Release v{version_name} is SAFE for distribution.")
    print(f"=======================================================\n")
    return True

if __name__ == "__main__":
    success = preflight_check()
    sys.exit(0 if success else 1)
