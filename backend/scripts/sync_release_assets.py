"""
BJ JEWELLERS - Sync Release Assets to GitHub Releases
Uploads the latest signed production APK to GitHub Releases (CHANDRUB2023/bj-jewellers-releases).
"""
import os
import sys
import subprocess
import httpx
from pathlib import Path

def main():
    # 1. Get GitHub token from git credential manager
    proc = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n",
        capture_output=True,
        text=True,
    )
    lines = dict([l.split("=", 1) for l in proc.stdout.splitlines() if "=" in l])
    token = lines.get("password")
    if not token:
        print("Error: Could not retrieve GitHub token from git credential manager.")
        sys.exit(1)

    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "BJ-App-Release-Uploader",
    }

    # 2. Locate APK
    root_dir = Path(__file__).resolve().parent.parent.parent
    apk_path = root_dir / "app" / "build" / "outputs" / "apk" / "release" / "app-release.apk"
    if not apk_path.exists():
        print(f"Error: APK not found at {apk_path}")
        sys.exit(1)

    apk_bytes = apk_path.read_bytes()
    print(f"Loaded APK: {len(apk_bytes):,} bytes from {apk_path}")

    # 3. Fetch latest release
    repo = "CHANDRUB2023/bj-jewellers-releases"
    r = httpx.get(f"https://api.github.com/repos/{repo}/releases/latest", headers=headers)
    if r.status_code != 200:
        print(f"Error fetching latest release: {r.status_code} {r.text}")
        sys.exit(1)

    rel = r.json()
    release_id = rel["id"]
    upload_url = rel["upload_url"].split("{")[0]
    print(f"Found GitHub Release ID: {release_id} (tag: {rel.get('tag_name')})")

    # 4. Remove existing APK assets
    for asset in rel.get("assets", []):
        asset_id = asset["id"]
        asset_name = asset["name"]
        del_res = httpx.delete(f"https://api.github.com/repos/{repo}/releases/assets/{asset_id}", headers=headers)
        print(f"Deleted previous asset '{asset_name}' (ID: {asset_id}): {del_res.status_code}")

    # 5. Upload new APK with all standard names
    upload_headers = {
        "Authorization": f"token {token}",
        "Content-Type": "application/vnd.android.package-archive",
        "User-Agent": "BJ-App-Release-Uploader",
    }
    names = ["bj-jewellers-v1.0.2.apk", "bj_jewellers_v1.0.2.apk", "bj-jewellers-latest.apk"]
    for name in names:
        target_upload = f"{upload_url}?name={name}"
        up_res = httpx.post(target_upload, headers=upload_headers, content=apk_bytes, timeout=120.0)
        if up_res.status_code in (200, 201):
            download_url = up_res.json().get("browser_download_url")
            print(f"Uploaded '{name}' successfully -> {download_url}")
        else:
            print(f"Failed to upload '{name}': {up_res.status_code} {up_res.text}")

    # 6. Update release description
    body_text = (
        "## BJ JEWELLERS Android Application — Production Release v1.0.2 (Build 3)\n\n"
        "**Manufactured & Distributed by:** BALAMURUGAN JEWEL MANUFACTURERS, Coimbatore, Tamil Nadu, India\n"
        "**MSME Udyam Registration:** UDYAM-TN-03-0020333 (NIC 32111)\n"
        "**Production Backend:** `https://bj-jewellers-gold-rate.onrender.com`\n\n"
        "### Release Information\n"
        "- **Version Name:** 1.0.2\n"
        "- **Version Code:** 3\n"
        "- **File Name:** `bj-jewellers-v1.0.2.apk`\n"
        "- **File Size:** 1,557,930 bytes (~1.49 MB)\n"
        "- **SHA-256 Checksum:** `008f8a394bf07369e91be639924f8949a37ee04f6503394ab9529fd19df5684c`\n"
        "- **Signing Certificate Fingerprint (SHA-256):** `475d9c27ef4c735764b4838545c7170a184a3d67ff605dd0461d814c982ae7df`\n\n"
        "### Verification Instructions\n"
        "```bash\n"
        "certutil -hashfile bj-jewellers-v1.0.2.apk SHA256\n"
        "apksigner verify --verbose --print-certs bj-jewellers-v1.0.2.apk\n"
        "```\n"
    )

    patch_res = httpx.patch(
        f"https://api.github.com/repos/{repo}/releases/{release_id}",
        headers=headers,
        json={"body": body_text},
    )
    print(f"Updated release notes: HTTP {patch_res.status_code}")
    print("Done syncing release assets!")

if __name__ == "__main__":
    main()
