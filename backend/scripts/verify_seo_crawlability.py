"""
BJ JEWELLERS - Comprehensive SEO & Google Crawlability Verification Suite
Validates metadata, canonical tags, JSON-LD schema, robots.txt, sitemap.xml,
301 redirects, Google Search Console verification support, and private route noindex headers.
"""
import sys
import os
import json
import xml.etree.ElementTree as ET

# Ensure backend directory is in python path
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from fastapi.testclient import TestClient
from app.main import app

def run_seo_tests():
    client = TestClient(app)
    passed = 0
    total = 0

    def check(title, condition, detail=""):
        nonlocal passed, total
        total += 1
        if condition:
            passed += 1
            print(f"  [PASS] {title}")
        else:
            print(f"  [FAIL] {title} - {detail}")

    print("=======================================================")
    print("  BJ JEWELLERS — SEO & SEARCH ENGINE CRAWLABILITY AUDIT")
    print("=======================================================")

    # 1. Robots.txt
    print("\n--- 1. Testing /robots.txt ---")
    r_robots = client.get("/robots.txt")
    check("robots.txt HTTP 200", r_robots.status_code == 200)
    check("robots.txt Content-Type text/plain", "text/plain" in r_robots.headers.get("content-type", ""))
    robots_text = r_robots.text
    check("robots.txt allows public site", "Allow: /" in robots_text)
    check("robots.txt disallows /owner/", "Disallow: /owner/" in robots_text)
    check("robots.txt disallows /admin/", "Disallow: /admin/" in robots_text)
    check("robots.txt disallows /api/", "Disallow: /api/" in robots_text)
    check("robots.txt has absolute sitemap URL", "Sitemap: https://bj-jewellers-gold-rate.onrender.com/sitemap.xml" in robots_text)

    # 2. Sitemap.xml
    print("\n--- 2. Testing /sitemap.xml ---")
    r_sitemap = client.get("/sitemap.xml")
    check("sitemap.xml HTTP 200", r_sitemap.status_code == 200)
    check("sitemap.xml Content-Type xml", "xml" in r_sitemap.headers.get("content-type", ""))
    try:
        root = ET.fromstring(r_sitemap.content)
        locs = [elem.text for elem in root.iter() if elem.tag.endswith("loc")]
        check("sitemap.xml has URLs", len(locs) >= 8, f"Found {len(locs)}")
        all_absolute = all(loc.startswith("https://bj-jewellers-gold-rate.onrender.com") for loc in locs)
        check("All sitemap URLs are absolute production URLs", all_absolute)
        check("Homepage in sitemap", "https://bj-jewellers-gold-rate.onrender.com/" in locs)
        check("Download in sitemap", "https://bj-jewellers-gold-rate.onrender.com/download" in locs)
        check("No owner URLs in sitemap", not any("/owner" in loc for loc in locs))
    except Exception as e:
        check("sitemap.xml valid XML", False, str(e))

    # 3. Homepage Metadata & Schema
    print("\n--- 3. Testing Homepage (/) SEO & JSON-LD Structured Data ---")
    r_home = client.get("/")
    check("Homepage HTTP 200", r_home.status_code == 200)
    html = r_home.text
    check("Homepage Title contains 'BJ Jewellers'", "BJ Jewellers" in html or "BJ JEWELLERS" in html)
    check("Homepage Title contains 'Coimbatore'", "Coimbatore" in html)
    check("Homepage Title contains 'Balamurugan Jewel Manufacturers'", "Balamurugan Jewel Manufacturers" in html or "BALAMURUGAN JEWEL MANUFACTURERS" in html)
    check("Meta description present", '<meta name="description"' in html)
    check("Canonical tag points to production root", '<link rel="canonical" href="https://bj-jewellers-gold-rate.onrender.com/">' in html)
    check("Robots tag allows indexing", '<meta name="robots" content="index, follow' in html)
    check("Open Graph og:title present", '<meta property="og:title"' in html)
    check("Open Graph og:image is absolute URL", 'https://bj-jewellers-gold-rate.onrender.com/static/og-preview.png' in html)
    check("Favicon link present", '/favicon.ico' in html or '/static/favicon.ico' in html)

    # JSON-LD Verification
    check("JSON-LD script present", '<script type="application/ld+json">' in html)
    try:
        json_ld_raw = html.split('<script type="application/ld+json">')[1].split('</script>')[0].strip()
        data = json.loads(json_ld_raw)
        graph = data.get("@graph", [data])
        types = [item.get("@type") for item in graph]
        check("JSON-LD has LocalBusiness/JewelryStore", any("LocalBusiness" in t or "JewelryStore" in t for t in types if isinstance(t, (list, str))))
        check("JSON-LD has Organization", any("Organization" in t for t in types if isinstance(t, (list, str))))
        check("JSON-LD has WebSite", any("WebSite" in t for t in types if isinstance(t, (list, str))))
        check("JSON-LD has SoftwareApplication", any("SoftwareApplication" in t for t in types if isinstance(t, (list, str))))

        # Verify business address & phone
        all_text = json.dumps(data)
        check("JSON-LD has Sukrawarpettai address", "Sukrawarpettai" in all_text)
        check("JSON-LD has 641001 postal code", "641001" in all_text)
        check("JSON-LD has +91 8825425541 contact", "8825425541" in all_text)
        check("JSON-LD has UDYAM registration", "UDYAM-TN-03-0020333" in all_text)
    except Exception as e:
        check("JSON-LD schema parses validly", False, str(e))

    # 4. Canonical URLs and titles on subpages
    print("\n--- 4. Testing Subpages & Canonical URLs ---")
    subpages = [
        ("/features", "https://bj-jewellers-gold-rate.onrender.com/features"),
        ("/download", "https://bj-jewellers-gold-rate.onrender.com/download"),
        ("/installation-guide", "https://bj-jewellers-gold-rate.onrender.com/installation-guide"),
        ("/about", "https://bj-jewellers-gold-rate.onrender.com/about"),
        ("/contact", "https://bj-jewellers-gold-rate.onrender.com/contact"),
        ("/faq", "https://bj-jewellers-gold-rate.onrender.com/faq"),
        ("/privacy-policy", "https://bj-jewellers-gold-rate.onrender.com/privacy-policy"),
        ("/terms", "https://bj-jewellers-gold-rate.onrender.com/terms"),
    ]
    for path, canonical in subpages:
        resp = client.get(path)
        check(f"{path} HTTP 200", resp.status_code == 200)
        check(f"{path} canonical tag correct", f'<link rel="canonical" href="{canonical}">' in resp.text)

    # 5. 301 Redirects for Legacy URLs
    print("\n--- 5. Testing 301 Permanent Redirects ---")
    redirects = [
        ("/guide", "/installation-guide"),
        ("/privacy", "/privacy-policy"),
        ("/terms-and-conditions", "/terms"),
        ("/screenshots", "/"),
    ]
    for path, target in redirects:
        resp = client.get(path, follow_redirects=False)
        check(f"{path} 301 redirects to {target}", resp.status_code == 301 and resp.headers.get("location") == target)

    # 6. Google Search Console File Verification
    print("\n--- 6. Testing Google Search Console Verification Endpoint ---")
    exact_token = "fdb4ceb2c6637fa1"
    r_gsc_exact = client.get(f"/google{exact_token}.html")
    check(f"GSC verification file (/google{exact_token}.html) HTTP 200", r_gsc_exact.status_code == 200)
    check("GSC verification file content correct", r_gsc_exact.text.strip() == f"google-site-verification: google{exact_token}.html")
    check("GSC verification file Content-Type contains text/html", "text/html" in r_gsc_exact.headers.get("content-type", ""))

    # Anti-cloaking / anti-hacked-site test: Non-existent verification tokens MUST return 404
    bogus_token = "randomBogusToken987654321"
    r_gsc_bogus = client.get(f"/google{bogus_token}.html")
    check("Non-existent verification file returns HTTP 404 (prevents 'hacked site' flag)", r_gsc_bogus.status_code == 404)

    # HTML Meta Tag verification check on homepage
    check("Homepage contains google-site-verification meta tag", f'<meta name="google-site-verification" content="{exact_token}">' in r_home.text)

    # 7. Privacy & Security: Noindex on Private / Owner / Admin routes
    print("\n--- 7. Testing Anti-Indexing on Private Routes ---")
    r_owner = client.get("/owner/login")
    check("Owner login returns X-Robots-Tag noindex", "noindex" in r_owner.headers.get("x-robots-tag", "").lower())
    check("Owner login HTML contains noindex meta", '<meta name="robots" content="noindex' in r_owner.text)

    r_api = client.get("/api/v1/health")
    check("API endpoints return X-Robots-Tag noindex", "noindex" in r_api.headers.get("x-robots-tag", "").lower())

    print("\n=======================================================")
    print(f"  SEO AUDIT SUMMARY: {passed}/{total} CHECKS PASSED ({(passed/total)*100:.1f}%)")
    print("=======================================================")
    return passed == total

if __name__ == "__main__":
    success = run_seo_tests()
    sys.exit(0 if success else 1)
