# BJ JEWELLERS — BRANDING, FAVICON & METADATA VERIFICATION REPORT

**Enterprise:** BALAMURUGAN JEWEL MANUFACTURERS  
**Brand Identity:** BJ JEWELLERS  
**Category:** Gold Ornaments Manufacturers (Established 2010)  
**Location:** Coimbatore, Tamil Nadu, India  
**Date of Verification:** 28 November 2026  
**Status:** **VERIFIED & COMPLIANT**

---

## 1. Brand Identity & Design System

The visual identity of BJ JEWELLERS adheres strictly to the approved luxury navy and gold design specifications:

| Token | Hex / Spec | Usage |
| :--- | :--- | :--- |
| **Primary Navy** | `#0B1728` | Main page background, Android app scaffold, launcher background |
| **Secondary Navy** | `#101E30` | Top app bars, sticky website header, dialog surfaces |
| **Card Surface** | `#14243B` | Feature cards, rate cards, input containers, modal boxes |
| **Border Card** | `#1E3352` | Subtle hairline dividers, container outlines |
| **Primary Gold** | `#FFD078` | Primary luxury typography, active icons, CTA buttons |
| **Metallic Gold** | `#C9A45C` | Secondary gold accents, border highlights, monogram J |
| **Primary Text** | `#F8FAFC` | Main headings, rate values, high contrast copy |
| **Secondary Text**| `#AAB5C4` | Subtitles, labels, unit descriptions, timestamps |
| **Brand Serif** | `Cinzel` | Display headings, luxury emblem letters (B, J) |
| **Brand Sans** | `Inter` | Numerical rates, navigation labels, button text |

---

## 2. Favicon & Web Application Manifest Assets

All required favicon variants have been generated from the official BJ JEWELLERS vector emblem and stored in `backend/static/favicons/` and mounted directly at root routes:

| Asset Name | Resolution / Format | Destination & URL | Verified Status |
| :--- | :--- | :--- | :---: |
| `favicon.ico` | Multi-resolution (16, 32, 48px) | `/favicon.ico` & `/static/favicon.ico` | **200 OK** |
| `favicon.svg` | Scalable Vector Graphic | `/favicon.svg` & `/static/favicon.svg` | **200 OK** |
| `favicon-16x16.png` | 16 × 16 px PNG | `/static/favicons/favicon-16x16.png` | **200 OK** |
| `favicon-32x32.png` | 32 × 32 px PNG | `/static/favicons/favicon-32x32.png` | **200 OK** |
| `favicon-48x48.png` | 48 × 48 px PNG | `/static/favicons/favicon-48x48.png` | **200 OK** |
| `apple-touch-icon.png` | 180 × 180 px PNG | `/apple-touch-icon.png` | **200 OK** |
| `android-chrome-192x192.png` | 192 × 192 px PNG | `/static/favicons/android-chrome-192x192.png` | **200 OK** |
| `android-chrome-512x512.png` | 512 × 512 px PNG | `/static/favicons/android-chrome-512x512.png` | **200 OK** |
| `site.webmanifest` | PWA Web App Manifest | `/static/site.webmanifest` | **200 OK** |

### Verified HTML Declarations
Included across every public page, legal document, and private owner portal template:
```html
<link rel="icon" type="image/x-icon" href="/static/favicon.ico">
<link rel="icon" type="image/svg+xml" href="/static/favicon.svg">
<link rel="icon" type="image/png" sizes="16x16" href="/static/favicons/favicon-16x16.png">
<link rel="icon" type="image/png" sizes="32x32" href="/static/favicons/favicon-32x32.png">
<link rel="icon" type="image/png" sizes="48x48" href="/static/favicons/favicon-48x48.png">
<link rel="apple-touch-icon" sizes="180x180" href="/static/favicons/apple-touch-icon.png">
<link rel="manifest" href="/static/site.webmanifest">
<meta name="theme-color" content="#0B1728">
```

---

## 3. Browser Tab Titles & Route Mapping

Generic titles (such as "FastAPI", "Document", "Admin Panel") have been completely replaced with branded, descriptive titles:

### Public Pages
- **Homepage (`/`)**: `BJ JEWELLERS | Gold & Silver Market Rates`
- **Features (`/features`)**: `Application Features | BJ JEWELLERS`
- **Download (`/download`)**: `Download Android App | BJ JEWELLERS`
- **Installation Guide (`/installation-guide`)**: `Installation Guide | BJ JEWELLERS`
- **About Us (`/about`)**: `About Us | BJ JEWELLERS`
- **Contact & Support (`/contact`)**: `Contact & Support | BJ JEWELLERS`
- **FAQ (`/faq`)**: `Frequently Asked Questions | BJ JEWELLERS`
- **Privacy Policy (`/privacy-policy`)**: `Privacy Policy | BJ JEWELLERS`
- **Terms & Conditions (`/terms`)**: `Terms & Conditions | BJ JEWELLERS`

### Private Owner Portal
- **Owner Login (`/owner/login`)**: `Owner Login | BJ JEWELLERS`
- **Owner Dashboard (`/owner/dashboard`)**: `Owner Dashboard | BJ JEWELLERS`
- **Device Management (`/owner/devices`)**: `Device Management | BJ JEWELLERS`
- **Activation Codes (`/owner/activation-codes`)**: `Activation Codes | BJ JEWELLERS`
- **Release Management (`/owner/releases`)**: `Release Management | BJ JEWELLERS`
- **Download History (`/owner/download-history`)**: `Download History | BJ JEWELLERS`
- **Security Audit Logs (`/owner/security-logs`)**: `Security Audit Logs | BJ JEWELLERS`
- **Account Settings (`/owner/settings`)**: `Account Settings | BJ JEWELLERS`

---

## 4. Social Sharing & SEO Metadata

- **Open Graph Image:** `og-preview.png` (`1200 × 630` px, 24-bit PNG), containing the BJ diamond logo, verified enterprise title, live rate badges, and physical Nothing Phone 2a screenshot.
- **Search Engine Directives:**
  - Public routes: Indexed with daily/weekly change frequency in `sitemap.xml`.
  - Owner routes (`/owner/*`, `/admin/*`, `/api/v1/owner/*`): Explicitly disallowed in `robots.txt` and guarded with `<meta name="robots" content="noindex, nofollow">` in addition to strict server-side cookie authentication.
