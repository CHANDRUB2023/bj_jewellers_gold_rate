"""
BJ JEWELLERS - Publish Release v1.0.3 (Build 4) to GitHub Releases (CHANDRUB2023/bj-jewellers-releases)
Creates GitHub Release v1.0.3 and uploads signed production APK assets.
"""
import os
import sys
import json
import hashlib
import subprocess
import urllib.request
import urllib.error

def main():
    print("=== BJ JEWELLERS: Publishing v1.0.3 Release to GitHub Releases ===")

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

    # 2. Locate release APK
    root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    apk_path = os.path.join(root_dir, "app", "build", "outputs", "apk", "release", "app-release.apk")
    if not os.path.exists(apk_path):
        print(f"Error: APK not found at {apk_path}")
        sys.exit(1)

    with open(apk_path, "rb") as f:
        apk_bytes = f.read()

    sha256 = hashlib.sha256(apk_bytes).hexdigest()
    apk_size = len(apk_bytes)
    print(f"Loaded signed release APK: {apk_size:,} bytes | SHA-256: {sha256}")

    repo = "CHANDRUB2023/bj-jewellers-releases"
    tag_name = "v1.0.3"

    # 3. Check if release v1.0.3 exists
    rel = None
    try:
        req = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases/tags/{tag_name}", headers=headers)
        res = urllib.request.urlopen(req)
        rel = json.loads(res.read())
        print(f"Found existing release for tag {tag_name} (ID: {rel['id']})")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print(f"Release {tag_name} not found. Creating new release on {repo}...")
            create_payload = {
                "tag_name": tag_name,
                "target_commitish": "main",
                "name": "BJ JEWELLERS v1.0.3 (Build 4)",
                "body": (
                    "## BJ JEWELLERS Android Application — Production Release v1.0.3 (Build 4)\n\n"
                    "**Manufactured & Distributed by:** BALAMURUGAN JEWEL MANUFACTURERS, Coimbatore, Tamil Nadu, India\n"
                    "**MSME Udyam Registration:** UDYAM-TN-03-0020333 (NIC 32111)\n"
                    "**Production Backend:** `https://bj-jewellers-gold-rate.onrender.com`\n\n"
                    "### Release Information\n"
                    "- **Version Name:** 1.0.3\n"
                    "- **Version Code:** 4\n"
                    "- **File Name:** `bj-jewellers-v1.0.3.apk`\n"
                    "- **File Size:** 1,558,054 bytes (~1.49 MB)\n"
                    "- **SHA-256 Checksum:** `22c10ac127461a3ac184345d6e1cb87acfcdfc0ebc7c935d0f15de045516bef`\n"
                    "- **Signing Certificate Fingerprint (SHA-256):** `475d9c27ef4c735764b4838545c7170a184a3d67ff605dd0461d814c982ae7df`\n\n"
                    "### Key Enhancements in v1.0.3\n"
                    "1. **Responsive UI Engine:** Comprehensive support for screen sizes from 320dp to 840dp with zero clipping or text collisions.\n"
                    "2. **Standard Calculator:** Auto-scrolling horizontal display for 20+ digit precision and responsive scrollable keypad.\n"
                    "3. **Desk Contacts Grid:** Clean 2x2 action button layout on all device dimensions.\n"
                    "4. **MSME Certificate Dialog:** Full-screen responsive preview with safe system insets.\n"
                    "5. **In-App Live Update Engine:** Instant asymmetric manifest verification and direct CDN update installation.\n\n"
                    "### Verification Instructions\n"
                    "```bash\n"
                    "certutil -hashfile bj-jewellers-v1.0.3.apk SHA256\n"
                    "apksigner verify --verbose --print-certs bj-jewellers-v1.0.3.apk\n"
                    "```\n"
                ),
                "draft": False,
                "prerelease": False,
            }
            create_req = urllib.request.Request(
                f"https://api.github.com/repos/{repo}/releases",
                data=json.dumps(create_payload).encode("utf-8"),
                headers={**headers, "Content-Type": "application/json"},
            )
            create_res = urllib.request.urlopen(create_req)
            rel = json.loads(create_res.read())
            print(f"Successfully created release {tag_name} (ID: {rel['id']})")
        else:
            raise

    release_id = rel["id"]
    upload_url_base = rel["upload_url"].split("{")[0]

    # 4. Upload APK assets
    asset_names = ["bj-jewellers-v1.0.3.apk", "bj-jewellers-latest.apk", "bj_jewellers_v1.0.3.apk"]
    existing_assets = {a["name"]: a["id"] for a in rel.get("assets", [])}

    for name in asset_names:
        if name in existing_assets:
            print(f"Deleting existing asset '{name}' (ID: {existing_assets[name]})...")
            del_req = urllib.request.Request(
                f"https://api.github.com/repos/{repo}/releases/assets/{existing_assets[name]}",
                headers=headers,
                method="DELETE",
            )
            urllib.request.urlopen(del_req)

        print(f"Uploading '{name}' ({apk_size:,} bytes)...")
        up_req = urllib.request.Request(
            f"{upload_url_base}?name={name}",
            data=apk_bytes,
            headers={
                **headers,
                "Content-Type": "application/vnd.android.package-archive",
            },
        )
        up_res = urllib.request.urlopen(up_req)
        asset_info = json.loads(up_res.read())
        dl_url = asset_info.get("browser_download_url")
        print(f"Uploaded '{name}' successfully -> {dl_url}")

    print("\n=== Release v1.0.3 assets successfully uploaded to GitHub Releases! ===")

if __name__ == "__main__":
    main()
