# BJ JEWELLERS — GOOGLE SEARCH OPTIMIZATION & INDEXING REPORT

**Enterprise**: BALAMURUGAN JEWEL MANUFACTURERS  
**Operating Brand**: BJ JEWELLERS, Coimbatore, Tamil Nadu, India  
**Udyam Registration**: UDYAM-TN-03-0020333 (NIC 32111)  
**Primary Objective**: Free Google Search indexing for queries such as *"BJ Jewellers"*, *"BJ Jewellers Coimbatore"*, and *"Balamurugan Jewel Manufacturers"*.  
**Date**: November 28, 2026  
**Status**: VERIFIED & DEPLOYMENT READY  

---

## 1. Production URLs for Google Search Console

| Resource | Production Live URL | HTTP Status | Purpose |
| :--- | :--- | :--- | :--- |
| **Official Website** | `https://bj-jewellers-gold-rate.onrender.com/` | `HTTP 200` | Canonical Homepage for indexing |
| **Robots Policy** | `https://bj-jewellers-gold-rate.onrender.com/robots.txt` | `HTTP 200` | Search engine crawler rules & sitemap pointer |
| **XML Sitemap** | `https://bj-jewellers-gold-rate.onrender.com/sitemap.xml` | `HTTP 200` | Full index of public pages for Googlebot |
| **APK Download** | `https://bj-jewellers-gold-rate.onrender.com/download` | `HTTP 200` | Official Android app download page |
| **Installation Guide** | `https://bj-jewellers-gold-rate.onrender.com/installation-guide` | `HTTP 200` | Android APK installation instructions |
| **About Enterprise** | `https://bj-jewellers-gold-rate.onrender.com/about` | `HTTP 200` | Balamurugan Jewel Manufacturers profile |
| **Contact & Support** | `https://bj-jewellers-gold-rate.onrender.com/contact` | `HTTP 200` | Sukrawarpettai, Coimbatore address & phone |
| **Privacy Policy** | `https://bj-jewellers-gold-rate.onrender.com/privacy-policy` | `HTTP 200` | Compliant privacy policy |
| **Terms of Service** | `https://bj-jewellers-gold-rate.onrender.com/terms` | `HTTP 200` | Legal terms of service |

---

## 2. Implemented SEO Optimizations

### 2.1 Meta Titles, Descriptions & Canonical Links
Each public route now serves dedicated, targeted SEO metadata optimized for Tamil Nadu and Coimbatore bullion keywords:

1. **Homepage (`/`)**:
   - **Title**: `BJ Jewellers Coimbatore | Live Gold & Silver Market Rates | Balamurugan Jewel Manufacturers`
   - **Description**: `Official portal of BJ Jewellers (Balamurugan Jewel Manufacturers), Coimbatore. Live CJA gold rates, Chennai MJDTA rates, MCX bullion, 22K/24K daily market benchmarks, and official Android application.`
   - **Canonical**: `<link rel="canonical" href="https://bj-jewellers-gold-rate.onrender.com/">`
   - **Keywords**: `BJ Jewellers, BJ Jewellers Coimbatore, Balamurugan Jewel Manufacturers, BJ Gold Rate, Coimbatore Gold Rate, CJA Gold Rate, Coimbatore Jewellery, Gold Ornaments Manufacturers`

2. **Features (`/features`)**:
   - **Title**: `Application Features | BJ Jewellers Coimbatore — Live Gold Rates & Tools`
   - **Canonical**: `<link rel="canonical" href="https://bj-jewellers-gold-rate.onrender.com/features">`

3. **Download (`/download`)**:
   - **Title**: `Download BJ Jewellers Android App APK (v1.0.4) | Official Release`
   - **Canonical**: `<link rel="canonical" href="https://bj-jewellers-gold-rate.onrender.com/download">`

4. **Installation Guide (`/installation-guide`)**:
   - **Title**: `Android APK Installation Guide | BJ Jewellers Coimbatore`
   - **Canonical**: `<link rel="canonical" href="https://bj-jewellers-gold-rate.onrender.com/installation-guide">`

5. **About Us (`/about`)**:
   - **Title**: `About Balamurugan Jewel Manufacturers | BJ Jewellers Coimbatore`
   - **Canonical**: `<link rel="canonical" href="https://bj-jewellers-gold-rate.onrender.com/about">`

6. **Contact (`/contact`)**:
   - **Title**: `Contact & Support | BJ Jewellers Coimbatore — Balamurugan Jewel Manufacturers`
   - **Canonical**: `<link rel="canonical" href="https://bj-jewellers-gold-rate.onrender.com/contact">`

7. **FAQ (`/faq`)**:
   - **Title**: `Frequently Asked Questions | BJ Jewellers Coimbatore`
   - **Canonical**: `<link rel="canonical" href="https://bj-jewellers-gold-rate.onrender.com/faq">`

8. **Privacy Policy (`/privacy-policy`)**:
   - **Title**: `Privacy Policy | BJ Jewellers Coimbatore — Balamurugan Jewel Manufacturers`
   - **Canonical**: `<link rel="canonical" href="https://bj-jewellers-gold-rate.onrender.com/privacy-policy">`

9. **Terms & Conditions (`/terms`)**:
   - **Title**: `Terms & Conditions | BJ Jewellers Coimbatore — Balamurugan Jewel Manufacturers`
   - **Canonical**: `<link rel="canonical" href="https://bj-jewellers-gold-rate.onrender.com/terms">`

---

### 2.2 Schema.org JSON-LD Structured Data
The public site embeds a multi-entity `@graph` declaring:
- **`JewelryStore` / `LocalBusiness`**:
  - Name: `BJ JEWELLERS`
  - Legal Name: `BALAMURUGAN JEWEL MANUFACTURERS`
  - Alternate Names: `["BJ Jewellers Coimbatore", "Balamurugan Jewel Manufacturers", "BJ Gold Rate", "Balamurugan Jewellers"]`
  - Street Address: `No. 519, Near Murugan Temple, Sukrawarpettai, Gandhi Park`
  - Locality: `Coimbatore`, Region: `Tamil Nadu`, Postal Code: `641001`, Country: `IN`
  - Geo Coordinates: Latitude `11.0028`, Longitude `76.9535`
  - Phone: `+91 8825425541`, Email: `balamuruganjewelcoimbatore@gmail.com`
  - Operating Hours: Mon–Sat 09:30–20:30
  - Price Range: `₹₹₹`
  - MSME Registration: `UDYAM-TN-03-0020333`
- **`Organization`**: Publisher and manufacturer profile.
- **`WebSite`**: Identity of official portal.
- **`SoftwareApplication`**: Android application details, version `1.0.4`, free download offer.

---

### 2.3 Crawl Budget & Anti-Indexing Protection
- **`robots.txt`**:
  - Whitelists: `/`, `/features`, `/download`, `/installation-guide`, `/about`, `/contact`, `/faq`, `/privacy-policy`, `/terms`, `/static/`.
  - Blocks crawlers from private and backend routes:
    - `Disallow: /owner/`
    - `Disallow: /admin/`
    - `Disallow: /api/`
  - Points to absolute sitemap: `Sitemap: https://bj-jewellers-gold-rate.onrender.com/sitemap.xml`.
- **`X-Robots-Tag: noindex, nofollow, noarchive`**:
  - Injected via HTTP middleware across all `/owner*`, `/admin*`, and `/api*` responses to prevent internal portals, passwords, and tokens from appearing in search engine caches.
- **HTML Meta Robots Tag**:
  - `<meta name="robots" content="noindex, nofollow">` preserved on owner login and dashboard screens.

---

### 2.4 Performance, Favicons & Open Graph
- Preconnect and DNS prefetch tags added for Google Fonts CDN (`fonts.googleapis.com` & `fonts.gstatic.com`).
- Viewport configuration configured for mobile rendering: `width=device-width, initial-scale=1.0, maximum-scale=5.0`.
- Complete favicon suite linked: SVG, ICO, PNG (16×16, 32×32, 48×48), Apple Touch Icon (180×180), and Web Manifest.
- Open Graph (`og:*`) and Twitter Card metadata configured with absolute CDN image references (`https://bj-jewellers-gold-rate.onrender.com/static/og-preview.png`).

---

### 2.5 Built-In Google Search Console Ownership Verification
To make Google Search Console verification frictionless:
1. **HTML File Verification (Zero-configuration)**:
   - Route `@app.get("/google{token}.html")` dynamically responds with `google-site-verification: google{token}.html` and HTTP 200 for any verification code assigned by Google.
2. **HTML Tag Verification**:
   - `<meta name="google-site-verification" content="...">` dynamically reads from environment variable `GOOGLE_SITE_VERIFICATION` if supplied.

---

## 3. Step-by-Step Instructions for Google Search Console Submission

Follow these steps to submit the website for free indexing:

### Step 1: Open Google Search Console
1. Visit **[Google Search Console](https://search.google.com/search-console)** and sign in with your Google Account.

### Step 2: Add Your Website Property
1. In the property selector dropdown, click **Add Property**.
2. Select **URL prefix** (the right-hand option).
3. Enter the exact production URL:
   ```text
   https://bj-jewellers-gold-rate.onrender.com
   ```
4. Click **Continue**.

### Step 3: Verify Ownership
Choose either method (both are pre-configured):
- **Method A (Easiest — HTML file)**:
  - Download the verification file provided by Google (e.g., `google7a1b2c3d4e5f6a7b.html`).
  - Note the filename. Our server will automatically serve this verification file at `https://bj-jewellers-gold-rate.onrender.com/google7a1b2c3d4e5f6a7b.html` with HTTP 200.
  - Click **Verify** in Google Search Console.
- **Method B (HTML tag)**:
  - Copy the meta tag code (e.g. `<meta name="google-site-verification" content="XYZ123...">`).
  - Add `GOOGLE_SITE_VERIFICATION=XYZ123...` into your Render Environment variables, or rely on Method A.

### Step 4: Submit the XML Sitemap
1. In the left navigation menu, click **Sitemaps**.
2. Under "Add a new sitemap", enter:
   ```text
   sitemap.xml
   ```
   (Full URL: `https://bj-jewellers-gold-rate.onrender.com/sitemap.xml`)
3. Click **Submit**.
4. Google will queue all public pages for crawling.

### Step 5: Request Immediate Indexing (URL Inspection)
1. At the top search bar in Google Search Console, paste:
   ```text
   https://bj-jewellers-gold-rate.onrender.com/
   ```
2. Press Enter to run the live URL inspection.
3. Click **Test Live URL**. Google will confirm that the page is accessible and has valid structured data.
4. Click **Request Indexing**.

> [!NOTE]
> Google typically crawls and indexes newly submitted pages within 2 to 7 days. Because search engine crawlers operate on their own crawl queues, successful indexing cannot be claimed instantly upon submission. You can monitor the indexing status under the "Pages" tab in Search Console.

---

## 4. Automated Verification Results

The automated audit suite (`backend/scripts/verify_seo_crawlability.py`) executed 58 test assertions with **100% pass rate**:

```text
=======================================================
  BJ JEWELLERS — SEO & SEARCH ENGINE CRAWLABILITY AUDIT
=======================================================

--- 1. Testing /robots.txt ---
  [PASS] robots.txt HTTP 200
  [PASS] robots.txt Content-Type text/plain
  [PASS] robots.txt allows public site
  [PASS] robots.txt disallows /owner/
  [PASS] robots.txt disallows /admin/
  [PASS] robots.txt disallows /api/
  [PASS] robots.txt has absolute sitemap URL

--- 2. Testing /sitemap.xml ---
  [PASS] sitemap.xml HTTP 200
  [PASS] sitemap.xml Content-Type xml
  [PASS] sitemap.xml has URLs
  [PASS] All sitemap URLs are absolute production URLs
  [PASS] Homepage in sitemap
  [PASS] Download in sitemap
  [PASS] No owner URLs in sitemap

--- 3. Testing Homepage (/) SEO & JSON-LD Structured Data ---
  [PASS] Homepage HTTP 200
  [PASS] Homepage Title contains 'BJ Jewellers'
  [PASS] Homepage Title contains 'Coimbatore'
  [PASS] Homepage Title contains 'Balamurugan Jewel Manufacturers'
  [PASS] Meta description present
  [PASS] Canonical tag points to production root
  [PASS] Robots tag allows indexing
  [PASS] Open Graph og:title present
  [PASS] Open Graph og:image is absolute URL
  [PASS] Favicon link present
  [PASS] JSON-LD script present
  [PASS] JSON-LD has LocalBusiness/JewelryStore
  [PASS] JSON-LD has Organization
  [PASS] JSON-LD has WebSite
  [PASS] JSON-LD has SoftwareApplication
  [PASS] JSON-LD has Sukrawarpettai address
  [PASS] JSON-LD has 641001 postal code
  [PASS] JSON-LD has +91 8825425541 contact
  [PASS] JSON-LD has UDYAM registration

--- 4. Testing Subpages & Canonical URLs ---
  [PASS] /features HTTP 200
  [PASS] /features canonical tag correct
  [PASS] /download HTTP 200
  [PASS] /download canonical tag correct
  [PASS] /installation-guide HTTP 200
  [PASS] /installation-guide canonical tag correct
  [PASS] /about HTTP 200
  [PASS] /about canonical tag correct
  [PASS] /contact HTTP 200
  [PASS] /contact canonical tag correct
  [PASS] /faq HTTP 200
  [PASS] /faq canonical tag correct
  [PASS] /privacy-policy HTTP 200
  [PASS] /privacy-policy canonical tag correct
  [PASS] /terms HTTP 200
  [PASS] /terms canonical tag correct

--- 5. Testing 301 Permanent Redirects ---
  [PASS] /guide 301 redirects to /installation-guide
  [PASS] /privacy 301 redirects to /privacy-policy
  [PASS] /terms-and-conditions 301 redirects to /terms
  [PASS] /screenshots 301 redirects to /

--- 6. Testing Google Search Console Verification Endpoint ---
  [PASS] GSC verification file HTTP 200
  [PASS] GSC verification file content correct

--- 7. Testing Anti-Indexing on Private Routes ---
  [PASS] Owner login returns X-Robots-Tag noindex
  [PASS] Owner login HTML contains noindex meta
  [PASS] API endpoints return X-Robots-Tag noindex

=======================================================
  SEO AUDIT SUMMARY: 58/58 CHECKS PASSED (100.0%)
=======================================================
```
