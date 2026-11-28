import os
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.db.session import get_db
from app.db.models import AppRelease

router = APIRouter(tags=["Public Website"])

PAGE_METADATA = {
    "/": {
        "title": "BJ Jewellers Coimbatore | Live Gold & Silver Market Rates | Balamurugan Jewel Manufacturers",
        "description": "Official portal of BJ Jewellers (Balamurugan Jewel Manufacturers), Coimbatore. Live CJA gold rates, Chennai MJDTA rates, MCX bullion, 22K/24K daily market benchmarks, and official Android application.",
        "canonical": "https://bj-jewellers-gold-rate.onrender.com/",
        "keywords": "BJ Jewellers, BJ Jewellers Coimbatore, Balamurugan Jewel Manufacturers, BJ Gold Rate, Coimbatore Gold Rate, CJA Gold Rate, Coimbatore Jewellery, Gold Ornaments Manufacturers",
    },
    "/features": {
        "title": "Application Features | BJ Jewellers Coimbatore — Live Gold Rates & Tools",
        "description": "Explore features of the official BJ JEWELLERS Android app: real-time CJA Coimbatore & Chennai MJDTA gold rates, live MCX candlestick charts, offline gold purity calculator, and AI market outlook.",
        "canonical": "https://bj-jewellers-gold-rate.onrender.com/features",
        "keywords": "BJ Jewellers features, Coimbatore gold rate app, gold calculator, MCX gold chart, bullion market outlook",
    },
    "/download": {
        "title": "Download BJ Jewellers Android App APK (v1.0.4) | Official Release",
        "description": "Download the official BJ Jewellers Android APK (v1.0.4) by Balamurugan Jewel Manufacturers, Coimbatore. Secure, ad-free live gold and silver market rates on your mobile phone.",
        "canonical": "https://bj-jewellers-gold-rate.onrender.com/download",
        "keywords": "BJ Jewellers APK, download BJ Jewellers app, Coimbatore gold rate APK, Balamurugan Jewel Manufacturers app",
    },
    "/installation-guide": {
        "title": "Android APK Installation Guide | BJ Jewellers Coimbatore",
        "description": "Step-by-step installation instructions for the BJ Jewellers Android APK on your mobile phone. Simple guide to allow unknown sources and complete private device activation.",
        "canonical": "https://bj-jewellers-gold-rate.onrender.com/installation-guide",
        "keywords": "BJ Jewellers APK install, Android unknown sources install, install gold rate app",
    },
    "/about": {
        "title": "About Balamurugan Jewel Manufacturers | BJ Jewellers Coimbatore",
        "description": "Learn about Balamurugan Jewel Manufacturers (operating as BJ Jewellers), established wholesale gold ornaments manufacturers located in Sukrawarpettai, Coimbatore (MSME UDYAM-TN-03-0020333).",
        "canonical": "https://bj-jewellers-gold-rate.onrender.com/about",
        "keywords": "About BJ Jewellers, Balamurugan Jewel Manufacturers Coimbatore, gold manufacturers Sukrawarpettai, MSME jewellers Coimbatore",
    },
    "/contact": {
        "title": "Contact & Support | BJ Jewellers Coimbatore — Balamurugan Jewel Manufacturers",
        "description": "Contact BJ Jewellers (Balamurugan Jewel Manufacturers) in Sukrawarpettai, Coimbatore. Call +91 8825425541 or visit our manufacturing hub near Murugan Temple, Gandhi Park.",
        "canonical": "https://bj-jewellers-gold-rate.onrender.com/contact",
        "keywords": "Contact BJ Jewellers, BJ Jewellers phone number, Balamurugan Jewel Manufacturers address, Sukrawarpettai jewellery contact",
    },
    "/faq": {
        "title": "Frequently Asked Questions | BJ Jewellers Coimbatore",
        "description": "Frequently asked questions regarding BJ Jewellers live gold rates, CJA Coimbatore benchmark, offline jewellery calculation, and Android APK installation.",
        "canonical": "https://bj-jewellers-gold-rate.onrender.com/faq",
        "keywords": "BJ Jewellers FAQ, Coimbatore gold rate FAQ, CJA gold rate inquiry",
    },
}

def get_public_html(request: Request, latest_release: AppRelease, page_path: str = "/", page_title: str | None = None) -> str:
    ver_name = latest_release.version_name if latest_release else "1.0.4"
    ver_code = latest_release.version_code if latest_release else 5
    size_mb = f"{latest_release.apk_size_bytes / (1024*1024):.2f} MB" if latest_release else "1.49 MB"
    rel_date = latest_release.release_date.strftime("%d %b %Y") if latest_release and latest_release.release_date else "28 Nov 2026"
    download_apk_url = "/download/apk"

    meta = PAGE_METADATA.get(page_path, PAGE_METADATA["/"])
    title = page_title or meta["title"]
    description = meta["description"]
    canonical_url = meta["canonical"]
    keywords = meta["keywords"]

    gsc_token = os.environ.get("GOOGLE_SITE_VERIFICATION", "")
    gsc_meta = f'<meta name="google-site-verification" content="{gsc_token}">' if gsc_token else '<!-- Google Search Console verification meta tag: Set GOOGLE_SITE_VERIFICATION env var or use HTML file verification -->'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta name="keywords" content="{keywords}">
  <meta name="author" content="BALAMURUGAN JEWEL MANUFACTURERS">
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">
  <meta name="googlebot" content="index, follow">
  <link rel="canonical" href="{canonical_url}">
  {gsc_meta}

  <!-- Preconnect & DNS-Prefetch for Speed -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="dns-prefetch" href="https://fonts.googleapis.com">
  <link rel="dns-prefetch" href="https://fonts.gstatic.com">
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800;900&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">

  <!-- Favicons and App Icons -->
  <link rel="icon" type="image/x-icon" href="/favicon.ico">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="icon" type="image/png" sizes="16x16" href="/static/favicons/favicon-16x16.png">
  <link rel="icon" type="image/png" sizes="32x32" href="/static/favicons/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/static/favicons/favicon-48x48.png">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
  <link rel="manifest" href="/static/site.webmanifest">
  <meta name="theme-color" content="#0B1728">

  <!-- Open Graph / Social Sharing (Absolute URLs for Search & Social Crawlers) -->
  <meta property="og:locale" content="en_IN">
  <meta property="og:site_name" content="BJ JEWELLERS">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="{canonical_url}">
  <meta property="og:image" content="https://bj-jewellers-gold-rate.onrender.com/static/og-preview.png">
  <meta property="og:image:secure_url" content="https://bj-jewellers-gold-rate.onrender.com/static/og-preview.png">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="BJ JEWELLERS — Live Gold & Silver Market Rates, Coimbatore">

  <!-- Twitter Card -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{description}">
  <meta name="twitter:image" content="https://bj-jewellers-gold-rate.onrender.com/static/og-preview.png">
  <meta name="twitter:image:alt" content="BJ JEWELLERS Coimbatore">

  <!-- JSON-LD Structured Data: LocalBusiness, Organization, WebSite & SoftwareApplication -->
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@graph": [
      {{
        "@type": ["JewelryStore", "LocalBusiness"],
        "@id": "https://bj-jewellers-gold-rate.onrender.com/#localbusiness",
        "name": "BJ JEWELLERS",
        "legalName": "BALAMURUGAN JEWEL MANUFACTURERS",
        "alternateName": [
          "BJ Jewellers Coimbatore",
          "Balamurugan Jewel Manufacturers",
          "BJ Gold Rate",
          "Balamurugan Jewellers"
        ],
        "description": "Premier gold ornaments manufacturer and wholesale bullion benchmark provider in Sukrawarpettai, Coimbatore. Official publisher of daily Coimbatore Jewellers Association (CJA) benchmark rates.",
        "url": "https://bj-jewellers-gold-rate.onrender.com/",
        "logo": "https://bj-jewellers-gold-rate.onrender.com/static/favicons/android-chrome-512x512.png",
        "image": "https://bj-jewellers-gold-rate.onrender.com/static/og-preview.png",
        "telephone": "+91 8825425541",
        "email": "balamuruganjewelcoimbatore@gmail.com",
        "priceRange": "₹₹₹",
        "currenciesAccepted": "INR",
        "paymentAccepted": "Cash, Bank Transfer, UPI",
        "address": {{
          "@type": "PostalAddress",
          "streetAddress": "No. 519, Near Murugan Temple, Sukrawarpettai, Gandhi Park",
          "addressLocality": "Coimbatore",
          "addressRegion": "Tamil Nadu",
          "postalCode": "641001",
          "addressCountry": "IN"
        }},
        "geo": {{
          "@type": "GeoCoordinates",
          "latitude": 11.0028,
          "longitude": 76.9535
        }},
        "openingHoursSpecification": [
          {{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
            "opens": "09:30",
            "closes": "20:30"
          }}
        ],
        "founder": {{
          "@type": "Person",
          "name": "Balamurugan"
        }},
        "identifier": "UDYAM-TN-03-0020333",
        "sameAs": [
          "https://github.com/CHANDRUB2023/bj-jewellers-releases"
        ]
      }},
      {{
        "@type": "Organization",
        "@id": "https://bj-jewellers-gold-rate.onrender.com/#organization",
        "name": "BALAMURUGAN JEWEL MANUFACTURERS",
        "alternateName": "BJ JEWELLERS",
        "url": "https://bj-jewellers-gold-rate.onrender.com/",
        "logo": "https://bj-jewellers-gold-rate.onrender.com/static/favicons/android-chrome-512x512.png",
        "contactPoint": {{
          "@type": "ContactPoint",
          "telephone": "+91 8825425541",
          "contactType": "Customer Service & Wholesale Inquiries",
          "areaServed": "IN",
          "availableLanguage": ["en", "ta"]
        }},
        "taxID": "UDYAM-TN-03-0020333"
      }},
      {{
        "@type": "WebSite",
        "@id": "https://bj-jewellers-gold-rate.onrender.com/#website",
        "url": "https://bj-jewellers-gold-rate.onrender.com/",
        "name": "BJ JEWELLERS",
        "alternateName": "BJ Jewellers Coimbatore",
        "description": "Official website for BJ Jewellers live gold rates and Android app.",
        "publisher": {{
          "@id": "https://bj-jewellers-gold-rate.onrender.com/#organization"
        }},
        "inLanguage": "en-IN"
      }},
      {{
        "@type": "SoftwareApplication",
        "@id": "https://bj-jewellers-gold-rate.onrender.com/#app",
        "name": "BJ JEWELLERS Gold Rate App",
        "operatingSystem": "Android 8.0+",
        "applicationCategory": "FinanceApplication",
        "softwareVersion": "{ver_name}",
        "fileSize": "{size_mb}",
        "downloadUrl": "https://bj-jewellers-gold-rate.onrender.com/download/apk",
        "offers": {{
          "@type": "Offer",
          "price": "0",
          "priceCurrency": "INR"
        }},
        "author": {{
          "@id": "https://bj-jewellers-gold-rate.onrender.com/#organization"
        }}
      }}
    ]
  }}
  </script>
  <style>
    :root {{
      --bg-primary: #0B1728;
      --bg-secondary: #101E30;
      --bg-card: #14243B;
      --bg-card-hover: #1A2F4C;
      --border-card: #1E3352;
      --gold-primary: #FFD078;
      --gold-secondary: #C9A45C;
      --gold-dark: #9E7D3B;
      --text-primary: #F8FAFC;
      --text-secondary: #AAB5C4;
      --text-muted: #64748B;
      --accent-green: #22C55E;
      --font-serif: 'Cinzel', Georgia, serif;
      --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }}

    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      background-color: var(--bg-primary);
      color: var(--text-primary);
      font-family: var(--font-sans);
      line-height: 1.6;
      overflow-x: hidden;
    }}

    /* Global Utilities */
    .container {{
      max-width: 1240px;
      margin: 0 auto;
      padding: 0 24px;
    }}

    /* Header Navigation */
    header {{
      background: rgba(11, 23, 40, 0.94);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border-bottom: 1px solid rgba(212, 175, 55, 0.22);
      position: sticky;
      top: 0;
      z-index: 100;
    }}
    .nav-container {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      height: 84px;
    }}
    .brand-logo {{
      display: flex;
      align-items: center;
      gap: 14px;
      text-decoration: none;
    }}
    .diamond-badge {{
      width: 48px;
      height: 48px;
      background: linear-gradient(135deg, #FFD078 0%, #C9A45C 50%, #9E7D3B 100%);
      clip-path: polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%);
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 0 15px rgba(255, 208, 120, 0.35);
      flex-shrink: 0;
    }}
    .diamond-inner {{
      width: 42px;
      height: 42px;
      background: #0B1728;
      clip-path: polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%);
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: var(--font-serif);
      font-weight: 800;
      font-size: 19px;
      color: var(--gold-primary);
      letter-spacing: -0.5px;
    }}
    .brand-names {{
      display: flex;
      flex-direction: column;
    }}
    .brand-title {{
      font-family: var(--font-serif);
      font-weight: 800;
      font-size: 21px;
      color: var(--gold-primary);
      letter-spacing: 1.5px;
      line-height: 1.1;
    }}
    .brand-subtitle {{
      font-size: 10.5px;
      color: var(--text-secondary);
      font-weight: 600;
      letter-spacing: 1.2px;
      text-transform: uppercase;
      margin-top: 3px;
    }}

    .nav-links {{
      display: flex;
      align-items: center;
      gap: 32px;
      list-style: none;
    }}
    .nav-links a {{
      color: var(--text-secondary);
      text-decoration: none;
      font-size: 14.5px;
      font-weight: 500;
      transition: color 0.2s;
      position: relative;
      padding: 6px 0;
    }}
    .nav-links a:hover,
    .nav-links a.active {{
      color: var(--gold-primary);
    }}
    .nav-links a.active::after {{
      content: '';
      position: absolute;
      bottom: -2px;
      left: 0;
      right: 0;
      height: 2px;
      background: var(--gold-primary);
      border-radius: 2px;
    }}

    .btn-gold {{
      background: linear-gradient(135deg, #FFD078 0%, #D4AF37 100%);
      color: #0B1728;
      font-weight: 700;
      font-size: 14.5px;
      padding: 12px 24px;
      border-radius: 8px;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      border: none;
      cursor: pointer;
      box-shadow: 0 4px 18px rgba(212, 175, 55, 0.28);
      transition: transform 0.2s, box-shadow 0.2s;
    }}
    .btn-gold:hover {{
      transform: translateY(-2px);
      box-shadow: 0 6px 24px rgba(255, 208, 120, 0.45);
    }}
    .btn-outline {{
      background: transparent;
      border: 1.5px solid rgba(255, 208, 120, 0.4);
      color: var(--text-primary);
      font-weight: 600;
      font-size: 14.5px;
      padding: 12px 24px;
      border-radius: 8px;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      cursor: pointer;
      transition: background 0.2s, border-color 0.2s;
    }}
    .btn-outline:hover {{
      background: rgba(255, 208, 120, 0.08);
      border-color: var(--gold-primary);
      color: var(--gold-primary);
    }}

    /* Hero Section */
    .hero-section {{
      padding: 64px 0 80px;
      position: relative;
      background: radial-gradient(circle at 75% 30%, rgba(201, 164, 92, 0.12) 0%, transparent 60%);
    }}
    .hero-grid {{
      display: grid;
      grid-template-columns: 1.15fr 0.85fr;
      align-items: center;
      gap: 48px;
    }}
    .app-badge-pill {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: rgba(255, 208, 120, 0.08);
      border: 1px solid rgba(255, 208, 120, 0.3);
      padding: 6px 14px;
      border-radius: 20px;
      font-size: 13px;
      font-weight: 600;
      color: var(--gold-primary);
      margin-bottom: 24px;
    }}
    .hero-headline {{
      font-family: var(--font-serif);
      font-size: 52px;
      font-weight: 900;
      color: var(--gold-primary);
      letter-spacing: 2px;
      line-height: 1.1;
      margin-bottom: 8px;
      text-shadow: 0 0 30px rgba(255, 208, 120, 0.2);
    }}
    .hero-subheadline {{
      font-size: 32px;
      font-weight: 700;
      color: #FFFFFF;
      margin-bottom: 20px;
      line-height: 1.25;
    }}
    .hero-description {{
      font-size: 16.5px;
      color: var(--text-secondary);
      max-width: 580px;
      margin-bottom: 36px;
      line-height: 1.65;
    }}
    .hero-cta-group {{
      display: flex;
      align-items: center;
      gap: 16px;
      margin-bottom: 40px;
      flex-wrap: wrap;
    }}
    .trust-badges {{
      display: flex;
      align-items: center;
      gap: 24px;
      padding-top: 16px;
      border-top: 1px solid var(--border-card);
      flex-wrap: wrap;
    }}
    .trust-item {{
      display: flex;
      align-items: center;
      gap: 9px;
      font-size: 13px;
      color: var(--text-secondary);
      font-weight: 500;
    }}
    .trust-item svg {{
      color: var(--gold-primary);
      flex-shrink: 0;
    }}

    /* Hero Mockup Showcase (Single Clean Smartphone) */
    .mockup-wrapper {{
      position: relative;
      display: flex;
      justify-content: center;
      align-items: center;
    }}
    .glow-ribbon {{
      position: absolute;
      width: 480px;
      height: 480px;
      background: radial-gradient(circle, rgba(255, 208, 120, 0.16) 0%, rgba(201, 164, 92, 0.05) 50%, transparent 70%);
      border-radius: 50%;
      pointer-events: none;
      filter: blur(30px);
    }}
    .hero-phone-single {{
      position: relative;
      display: flex;
      align-items: center;
      justify-content: center;
      z-index: 2;
    }}
    .phone-frame {{
      width: 290px;
      max-width: 85vw;
      aspect-ratio: 719 / 1600;
      background: #070D19;
      border-radius: 40px;
      border: 8px solid #1E2D45;
      box-shadow: 0 25px 60px rgba(0, 0, 0, 0.8), 0 0 35px rgba(255, 208, 120, 0.22);
      overflow: hidden;
      position: relative;
      display: flex;
      flex-direction: column;
      transition: transform 0.3s ease;
    }}
    .phone-frame:hover {{
      transform: translateY(-4px);
    }}
    .phone-notch {{
      width: 72px;
      height: 12px;
      background: #1E2D45;
      border-radius: 0 0 10px 10px;
      position: absolute;
      top: 0;
      left: 50%;
      transform: translateX(-50%);
      z-index: 10;
    }}
    .phone-screen {{
      width: 100%;
      height: 100%;
      object-fit: contain;
      object-position: top center;
      background: #0B1728;
      display: block;
    }}

    /* Section Styling */
    .section-container {{
      padding: 72px 0;
    }}
    .section-header-center {{
      text-align: center;
      margin-bottom: 48px;
    }}
    .section-title {{
      font-family: var(--font-serif);
      font-size: 32px;
      font-weight: 800;
      color: var(--text-primary);
      letter-spacing: 1px;
      position: relative;
      display: inline-block;
      padding-bottom: 14px;
    }}
    .section-title::after {{
      content: '';
      position: absolute;
      bottom: 0;
      left: 50%;
      transform: translateX(-50%);
      width: 80px;
      height: 3px;
      background: linear-gradient(90deg, transparent, var(--gold-primary), transparent);
    }}

    /* Features Grid */
    .features-grid {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 24px;
    }}
    .feature-card {{
      background: var(--bg-card);
      border: 1px solid var(--border-card);
      border-radius: 14px;
      padding: 28px 24px;
      text-align: center;
      display: flex;
      flex-direction: column;
      justify-content: flex-start;
      align-items: center;
      transition: transform 0.2s, border-color 0.2s, box-shadow 0.2s;
      min-height: 200px;
    }}
    .feature-card:hover {{
      transform: translateY(-4px);
      border-color: var(--gold-secondary);
      box-shadow: 0 12px 30px rgba(0, 0, 0, 0.4);
    }}
    .feature-icon-box {{
      width: 52px;
      height: 52px;
      margin-bottom: 16px;
      background: rgba(255, 208, 120, 0.1);
      border: 1px solid rgba(255, 208, 120, 0.25);
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: var(--gold-primary);
      flex-shrink: 0;
    }}
    .feature-card h3 {{
      font-size: 18px;
      font-weight: 700;
      color: var(--text-primary);
      margin-bottom: 8px;
    }}
    .feature-card p {{
      font-size: 13.5px;
      color: var(--text-secondary);
      line-height: 1.5;
    }}

    /* Download Banner Card */
    .download-banner {{
      background: linear-gradient(135deg, #101E30 0%, #162840 100%);
      border: 1.5px solid var(--gold-secondary);
      border-radius: 18px;
      padding: 36px 40px;
      margin: 56px 0;
      box-shadow: 0 15px 40px rgba(0, 0, 0, 0.5), 0 0 30px rgba(201, 164, 92, 0.15);
      display: grid;
      grid-template-columns: auto 1fr auto;
      align-items: center;
      gap: 36px;
    }}
    .banner-left-logo {{
      display: flex;
      align-items: center;
      justify-content: center;
    }}
    .banner-left-logo .diamond-badge {{
      width: 64px;
      height: 64px;
    }}
    .banner-left-logo .diamond-inner {{
      width: 56px;
      height: 56px;
      font-size: 24px;
    }}
    .banner-info h2 {{
      font-size: 22px;
      font-weight: 800;
      color: var(--text-primary);
      margin-bottom: 6px;
    }}
    .banner-info p {{
      font-size: 13.5px;
      color: var(--text-secondary);
      margin-bottom: 18px;
    }}
    .banner-meta-grid {{
      display: flex;
      gap: 36px;
      border-top: 1px solid rgba(255, 255, 255, 0.08);
      padding-top: 14px;
    }}
    .meta-stat {{
      display: flex;
      flex-direction: column;
    }}
    .meta-label {{
      font-size: 11px;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 0.5px;
      margin-bottom: 3px;
    }}
    .meta-val {{
      font-size: 14px;
      font-weight: 700;
      color: var(--gold-primary);
    }}
    .banner-action {{
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 10px;
    }}
    .verified-badge {{
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 11.5px;
      color: var(--accent-green);
      font-weight: 600;
    }}

    /* 3-Column Info Cards */
    .info-triplet {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 24px;
      margin: 48px 0;
    }}
    .info-card {{
      background: var(--bg-card);
      border: 1px solid var(--border-card);
      border-radius: 14px;
      padding: 28px;
    }}
    .info-card-header {{
      display: flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 20px;
      color: var(--gold-primary);
    }}
    .info-card-header h3 {{
      font-size: 17px;
      font-weight: 700;
      color: var(--text-primary);
    }}
    .guide-steps {{
      list-style: none;
      counter-reset: step-counter;
    }}
    .guide-steps li {{
      position: relative;
      padding-left: 36px;
      margin-bottom: 14px;
      font-size: 13.5px;
      color: var(--text-secondary);
    }}
    .guide-steps li::before {{
      content: counter(step-counter);
      counter-increment: step-counter;
      position: absolute;
      left: 0;
      top: -2px;
      width: 22px;
      height: 22px;
      background: rgba(255, 208, 120, 0.15);
      color: var(--gold-primary);
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 12px;
      font-weight: 800;
    }}
    .checklist {{
      list-style: none;
    }}
    .checklist li {{
      display: flex;
      align-items: flex-start;
      gap: 10px;
      margin-bottom: 12px;
      font-size: 13.5px;
      color: var(--text-secondary);
    }}
    .checklist li svg {{
      color: var(--accent-green);
      flex-shrink: 0;
      margin-top: 3px;
    }}

    /* FAQ Section */
    .faq-wrapper {{
      max-width: 900px;
      margin: 0 auto;
    }}
    .faq-item {{
      background: var(--bg-card);
      border: 1px solid var(--border-card);
      border-radius: 12px;
      margin-bottom: 14px;
      overflow: hidden;
      transition: border-color 0.2s;
    }}
    .faq-item:hover {{
      border-color: rgba(255, 208, 120, 0.4);
    }}
    .faq-question {{
      padding: 18px 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      cursor: pointer;
      font-weight: 600;
      font-size: 15px;
      color: var(--text-primary);
      user-select: none;
    }}
    .faq-icon {{
      transition: transform 0.2s;
      color: var(--gold-primary);
    }}
    .faq-answer {{
      max-height: 0;
      overflow: hidden;
      transition: max-height 0.3s ease-out, padding 0.3s ease;
      padding: 0 24px;
      font-size: 14px;
      color: var(--text-secondary);
      line-height: 1.6;
    }}
    .faq-item.active .faq-answer {{
      max-height: 300px;
      padding: 0 24px 20px;
    }}
    .faq-item.active .faq-icon {{
      transform: rotate(180deg);
    }}

    /* Footer */
    footer {{
      background: #08101C;
      border-top: 1px solid var(--border-card);
      padding: 64px 0 32px;
      margin-top: 80px;
    }}
    .footer-grid {{
      display: grid;
      grid-template-columns: 1.2fr 1.2fr 1.2fr 1fr;
      gap: 36px;
      margin-bottom: 48px;
    }}
    .footer-col-title {{
      font-size: 14px;
      font-weight: 700;
      color: var(--gold-primary);
      text-transform: uppercase;
      letter-spacing: 0.8px;
      margin-bottom: 16px;
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .footer-text {{
      font-size: 13.5px;
      color: var(--text-secondary);
      line-height: 1.6;
    }}
    .footer-bottom {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-top: 1px solid rgba(255, 255, 255, 0.08);
      padding-top: 24px;
      font-size: 12.5px;
      color: var(--text-muted);
    }}
    .footer-links {{
      display: flex;
      gap: 20px;
    }}
    .footer-links a {{
      color: var(--text-secondary);
      text-decoration: none;
      transition: color 0.2s;
    }}
    .footer-links a:hover {{
      color: var(--gold-primary);
    }}

    /* Header Actions & Mobile Navigation */
    .nav-actions {{
      display: flex;
      align-items: center;
      gap: 16px;
    }}
    .hamburger-btn {{
      display: none;
      background: rgba(255, 208, 120, 0.08);
      border: 1.5px solid rgba(255, 208, 120, 0.35);
      border-radius: 8px;
      padding: 9px 12px;
      cursor: pointer;
      flex-direction: column;
      gap: 5px;
      align-items: center;
      justify-content: center;
      transition: background 0.2s, border-color 0.2s;
    }}
    .hamburger-btn:hover {{
      background: rgba(255, 208, 120, 0.16);
      border-color: var(--gold-primary);
    }}
    .hamburger-bar {{
      display: block;
      width: 22px;
      height: 2px;
      background: var(--gold-primary);
      border-radius: 2px;
    }}
    .mobile-nav-drawer {{
      display: none;
      background: rgba(11, 23, 40, 0.98);
      border-bottom: 1.5px solid rgba(212, 175, 55, 0.3);
      box-shadow: 0 16px 36px rgba(0, 0, 0, 0.7);
      padding: 20px 24px 28px;
    }}
    .mobile-nav-drawer.open {{
      display: block;
    }}
    .mobile-nav-links {{
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 10px;
      margin-bottom: 18px;
    }}
    .mobile-nav-links a {{
      color: var(--text-primary);
      text-decoration: none;
      font-size: 16px;
      font-weight: 600;
      display: block;
      padding: 8px 0;
      border-bottom: 1px solid rgba(255, 255, 255, 0.06);
      transition: color 0.2s;
    }}
    .mobile-nav-links a:hover {{
      color: var(--gold-primary);
    }}

    /* Responsive */
    @media (max-width: 1024px) {{
      .hero-grid {{ grid-template-columns: 1fr; text-align: center; }}
      .hero-description {{ margin-left: auto; margin-right: auto; }}
      .hero-cta-group {{ justify-content: center; }}
      .trust-badges {{ justify-content: center; }}
      .features-grid {{ grid-template-columns: repeat(2, 1fr); }}
      .download-banner {{ grid-template-columns: 1fr; text-align: center; }}
      .banner-meta-grid {{ justify-content: center; }}
      .info-triplet {{ grid-template-columns: 1fr; }}
      .footer-grid {{ grid-template-columns: 1fr 1fr; }}
    }}
    @media (max-width: 900px) {{
      .nav-links {{ display: none; }}
      .hamburger-btn {{ display: flex; }}
      .nav-actions .btn-gold {{ display: none; }}
    }}
    @media (max-width: 640px) {{
      .hero-headline {{ font-size: 36px; }}
      .hero-subheadline {{ font-size: 22px; }}
      .features-grid {{ grid-template-columns: 1fr; }}
      .phone-frame {{ width: 260px; }}
      .footer-grid {{ grid-template-columns: 1fr; }}
      .footer-bottom {{ flex-direction: column; gap: 12px; text-align: center; }}
    }}
  </style>
</head>
<body>

  <!-- Header Navigation -->
  <header>
    <div class="container nav-container">
      <a href="/" class="brand-logo">
        <div class="diamond-badge">
          <div class="diamond-inner">BJ</div>
        </div>
        <div class="brand-names">
          <span class="brand-title">BJ JEWELLERS</span>
          <span class="brand-subtitle">BALAMURUGAN JEWEL MANUFACTURERS</span>
        </div>
      </a>

      <!-- Desktop Navigation Links -->
      <ul class="nav-links">
        <li><a href="/" class="active">Home</a></li>
        <li><a href="#features">Features</a></li>
        <li><a href="#download">Download</a></li>
        <li><a href="#about">About</a></li>
        <li><a href="#faq">FAQ</a></li>
        <li><a href="#contact">Contact</a></li>
      </ul>

      <div class="nav-actions">
        <a href="{download_apk_url}" class="btn-gold">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M17.523 15.3414c-.5511 0-.9993-.4486-.9993-.9997s.4482-.9993.9993-.9993c.551 0 .9993.4482.9993.9993s-.4483.9997-.9993.9997m-11.046 0c-.5511 0-.9993-.4486-.9993-.9997s.4482-.9993.9993-.9993c.5511 0 .9993.4482.9993.9993s-.4482.9997-.9993.9997m11.4045-6.02l1.9973-3.4592a.416.416 0 00-.1521-.5676.416.416 0 00-.5676.1521l-2.0223 3.503C15.5902 8.411 13.8566 8 12 8s-3.5902.411-5.1368.9507L4.8409 5.4477a.416.416 0 00-.5676-.1521.416.416 0 00-.1521.5676l1.9973 3.4592C2.6889 11.1867.3432 14.6589 0 18.761h24c-.3432-4.1021-2.6889-7.5743-6.1185-9.4396"/></svg>
          Download App
        </a>

        <!-- Hamburger button for mobile/tablet -->
        <button class="hamburger-btn" id="mobileMenuBtn" aria-label="Toggle Navigation Menu" onclick="toggleMobileNav()">
          <span class="hamburger-bar"></span>
          <span class="hamburger-bar"></span>
          <span class="hamburger-bar"></span>
        </button>
      </div>
    </div>

    <!-- Mobile Slide-Down Drawer -->
    <div class="mobile-nav-drawer" id="mobileNavDrawer">
      <ul class="mobile-nav-links">
        <li><a href="/" onclick="toggleMobileNav()">Home</a></li>
        <li><a href="#features" onclick="toggleMobileNav()">Features</a></li>
        <li><a href="#download" onclick="toggleMobileNav()">Download APK</a></li>
        <li><a href="#about" onclick="toggleMobileNav()">About Enterprise</a></li>
        <li><a href="#faq" onclick="toggleMobileNav()">FAQ</a></li>
        <li><a href="#contact" onclick="toggleMobileNav()">Contact Support</a></li>
      </ul>
      <div style="margin-top:12px;">
        <a href="{download_apk_url}" class="btn-gold" style="width:100%; justify-content:center;" onclick="toggleMobileNav()">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M17.523 15.3414c-.5511 0-.9993-.4486-.9993-.9997s.4482-.9993.9993-.9993c.551 0 .9993.4482.9993.9993s-.4483.9997-.9993.9997m-11.046 0c-.5511 0-.9993-.4486-.9993-.9997s.4482-.9993.9993-.9993c.5511 0 .9993.4482.9993.9993s-.4482.9997-.9993.9997m11.4045-6.02l1.9973-3.4592a.416.416 0 00-.1521-.5676.416.416 0 00-.5676.1521l-2.0223 3.503C15.5902 8.411 13.8566 8 12 8s-3.5902.411-5.1368.9507L4.8409 5.4477a.416.416 0 00-.5676-.1521.416.416 0 00-.1521.5676l1.9973 3.4592C2.6889 11.1867.3432 14.6589 0 18.761h24c-.3432-4.1021-2.6889-7.5743-6.1185-9.4396"/></svg>
          Download Android App
        </a>
      </div>
    </div>
  </header>

  <!-- Hero Section -->
  <section class="hero-section">
    <div class="container">
      <div class="hero-grid">
        <div class="hero-content">
          <div class="app-badge-pill">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M17.523 15.3414c-.5511 0-.9993-.4486-.9993-.9997s.4482-.9993.9993-.9993c.551 0 .9993.4482.9993.9993s-.4483.9997-.9993.9997m-11.046 0c-.5511 0-.9993-.4486-.9993-.9997s.4482-.9993.9993-.9993c.5511 0 .9993.4482.9993.9993s-.4482.9997-.9993.9997m11.4045-6.02l1.9973-3.4592a.416.416 0 00-.1521-.5676.416.416 0 00-.5676.1521l-2.0223 3.503C15.5902 8.411 13.8566 8 12 8s-3.5902.411-5.1368.9507L4.8409 5.4477a.416.416 0 00-.5676-.1521.416.416 0 00-.1521.5676l1.9973 3.4592C2.6889 11.1867.3432 14.6589 0 18.761h24c-.3432-4.1021-2.6889-7.5743-6.1185-9.4396"/></svg>
            Android Application
          </div>
          <h1 class="hero-headline">BJ JEWELLERS</h1>
          <h2 class="hero-subheadline">Live Bullion & Jewellery Rates</h2>
          <p class="hero-description">
            A secure, private and professional Android application for real-time gold & silver rates, market outlook, historical charts and jewellery business utilities.
          </p>

          <div class="hero-cta-group">
            <a href="{download_apk_url}" class="btn-gold">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
              Download Android App
            </a>
            <a href="#features" class="btn-outline">
              View Features →
            </a>
          </div>

          <div class="trust-badges">
            <div class="trust-item">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
              <span>Direct APK Download (Official Build)</span>
            </div>
            <div class="trust-item">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>
              <span>Live Market Rates (IBJA • CJA • Local)</span>
            </div>
            <div class="trust-item">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0110 0v4"/></svg>
              <span>Secure & Verified Production Build</span>
            </div>
          </div>
        </div>

        <!-- Hero Phone Mockup (Single Clean Smartphone) -->
        <div class="mockup-wrapper">
          <div class="glow-ribbon"></div>
          <div class="hero-phone-single">
            <div class="phone-frame">
              <div class="phone-notch"></div>
              <img src="/static/screenshots/hero_live_rates.png" alt="BJ JEWELLERS Live Rates" class="phone-screen">
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- Application Features Section -->
  <section class="section-container" id="features">
    <div class="container">
      <div class="section-header-center">
        <h2 class="section-title">Application Features</h2>
      </div>

      <div class="features-grid">
        <div class="feature-card">
          <div class="feature-icon-box">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>
          </div>
          <h3>Live Rates</h3>
          <p>Real-time Gold & Silver rates (IBJA, CJA, Local)</p>
        </div>

        <div class="feature-card">
          <div class="feature-icon-box">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>
          </div>
          <h3>Historical Charts</h3>
          <p>Interactive price charts with multiple timeframes</p>
        </div>

        <div class="feature-card">
          <div class="feature-icon-box">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="4" width="16" height="16" rx="2" ry="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/></svg>
          </div>
          <h3>AI Market Outlook</h3>
          <p>Smart market trend analysis and outlook</p>
        </div>

        <div class="feature-card">
          <div class="feature-icon-box">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="2" width="16" height="20" rx="2"/><line x1="8" y1="6" x2="16" y2="6"/><line x1="16" y1="14" x2="16" y2="18"/><path d="M8 10h.01M12 10h.01M16 10h.01M8 14h.01M12 14h.01M8 18h.01M12 18h.01"/></svg>
          </div>
          <h3>Offline Calculator</h3>
          <p>Standard calculator works without internet</p>
        </div>

        <div class="feature-card">
          <div class="feature-icon-box">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0110 0v4"/></svg>
          </div>
          <h3>Secure Access</h3>
          <p>Hardware bound, activated & single-device tied</p>
        </div>

        <div class="feature-card">
          <div class="feature-icon-box">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.51 9a9 9 0 0114.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0020.49 15"/></svg>
          </div>
          <h3>Auto Updates</h3>
          <p>Stay on the latest verified release automatically</p>
        </div>
      </div>
    </div>
  </section>

  <!-- Download APK Banner Card -->
  <section class="container" id="download">
    <div class="download-banner">
      <div class="banner-left-logo">
        <div class="diamond-badge">
          <div class="diamond-inner">BJ</div>
        </div>
      </div>

      <div class="banner-info">
        <h2>Download BJ JEWELLERS Android Application</h2>
        <p>Latest production build with enhanced security, stability and market data accuracy.</p>

        <div class="banner-meta-grid">
          <div class="meta-stat">
            <span class="meta-label">Version</span>
            <span class="meta-val">{ver_name} (Build {ver_code})</span>
          </div>
          <div class="meta-stat">
            <span class="meta-label">APK Size</span>
            <span class="meta-val">{size_mb}</span>
          </div>
          <div class="meta-stat">
            <span class="meta-label">Android</span>
            <span class="meta-val">8.0 and above</span>
          </div>
          <div class="meta-stat">
            <span class="meta-label">Release Date</span>
            <span class="meta-val">{rel_date}</span>
          </div>
        </div>
      </div>

      <div class="banner-action">
        <a href="{download_apk_url}" class="btn-gold" style="font-size:16px; padding:16px 32px;">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
          Download APK
        </a>
        <div class="verified-badge">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 11 12 14 22 4"/></svg>
          Verified & Production Signed
        </div>
      </div>
    </div>
  </section>

  <!-- 3-Column Info Cards -->
  <section class="container" id="about">
    <div class="info-triplet">
      <!-- Installation Guide -->
      <div class="info-card">
        <div class="info-card-header">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
          <h3>Installation Guide</h3>
        </div>
        <ol class="guide-steps">
          <li>Click Download APK to save the official package.</li>
          <li>Allow installation from "Unknown sources" on Android.</li>
          <li>Install and launch BJ JEWELLERS.</li>
          <li>Enter your single-use activation code from the owner.</li>
        </ol>
      </div>

      <!-- Requirements -->
      <div class="info-card">
        <div class="info-card-header">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="5" y="2" width="14" height="20" rx="2" ry="2"/><line x1="12" y1="18" x2="12.01" y2="18"/></svg>
          <h3>Requirements</h3>
        </div>
        <ul class="checklist">
          <li>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <span>Android 8.0 (Oreo) or above</span>
          </li>
          <li>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <span>Minimum 100 MB free storage</span>
          </li>
          <li>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <span>Internet connection (for live rates & updates)</span>
          </li>
          <li>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <span>Single registered device per activation</span>
          </li>
        </ul>
      </div>

      <!-- Release Notes -->
      <div class="info-card">
        <div class="info-card-header">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></svg>
          <h3>Release Notes (v{ver_name})</h3>
        </div>
        <ul class="checklist">
          <li>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <span>Direct public APK download enabled</span>
          </li>
          <li>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <span>Live Coimbatore CJA & Chennai MJDTA rates</span>
          </li>
          <li>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <span>Enhanced chart and AI market outlook performance</span>
          </li>
          <li>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <span>Clean, minimal settings with zero technical parameters</span>
          </li>
        </ul>
      </div>
    </div>
  </section>

  <!-- FAQ Section -->
  <section class="section-container" id="faq">
    <div class="container">
      <div class="section-header-center">
        <h2 class="section-title">Frequently Asked Questions (FAQ)</h2>
      </div>

      <div class="faq-wrapper">
        <div class="faq-item">
          <div class="faq-question" onclick="toggleFaq(this)">
            <span>What is the BJ JEWELLERS application?</span>
            <svg class="faq-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
          </div>
          <div class="faq-answer">
            BJ JEWELLERS is a specialized bullion and jewellery market monitoring application engineered for Coimbatore jewellery manufacturers, goldsmiths, retail partners, and trade clients. It provides official Coimbatore Jewellers Association (CJA) benchmark rates, Chennai MJDTA rates, national IBJA spot prices, interactive historical price charts, an offline trade calculator, and an AI-driven market outlook.
          </div>
        </div>

        <div class="faq-item">
          <div class="faq-question" onclick="toggleFaq(this)">
            <span>How do I download and install the application?</span>
            <svg class="faq-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
          </div>
          <div class="faq-answer">
            Simply click Download APK from this website to download the official release. When opening the downloaded file on Android 8.0+, enable "Install from Unknown Sources" when prompted by your browser.
          </div>
        </div>

        <div class="faq-item">
          <div class="faq-question" onclick="toggleFaq(this)">
            <span>Why is the app distributed directly as an APK instead of Google Play Store?</span>
            <svg class="faq-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
          </div>
          <div class="faq-answer">
            BJ JEWELLERS is a specialized B2B enterprise application for jewellery trade partners and verified artisans. Direct distribution allows direct delivery of verified, signed releases, instantaneous market rate updates, and strict hardware-bound security without third-party store tracking.
          </div>
        </div>

        <div class="faq-item">
          <div class="faq-question" onclick="toggleFaq(this)">
            <span>Why is an activation code required on first launch?</span>
            <svg class="faq-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
          </div>
          <div class="faq-answer">
            While anyone can freely download the APK, real-time wholesale bullion streaming requires verified business access. Single-use activation codes bind each authorized installation to a single device using cryptographic hardware authentication.
          </div>
        </div>

        <div class="faq-item">
          <div class="faq-question" onclick="toggleFaq(this)">
            <span>Can I use the jewellery calculator offline?</span>
            <svg class="faq-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
          </div>
          <div class="faq-answer">
            Yes. The built-in jewellery calculator functions completely offline without internet connectivity. You can calculate gold weights, touch conversions, making charges, wastage, and GST at any time.
          </div>
        </div>

        <div class="faq-item">
          <div class="faq-question" onclick="toggleFaq(this)">
            <span>Why might rates display as CACHED or DELAYED?</span>
            <svg class="faq-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
          </div>
          <div class="faq-answer">
            When market trading sessions close on weekends or holidays, the app accurately displays CACHED status with the exact source publication timestamp. When live trading resumes, it transitions automatically to LIVE.
          </div>
        </div>

        <div class="faq-item">
          <div class="faq-question" onclick="toggleFaq(this)">
            <span>How do application updates work?</span>
            <svg class="faq-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
          </div>
          <div class="faq-answer">
            The app automatically checks for official updates on launch and in the Settings menu. Update manifests are signed with asymmetric cryptography, ensuring you always receive genuine, unmodified releases directly from BALAMURUGAN JEWEL MANUFACTURERS.
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- Footer -->
  <footer id="contact">
    <div class="container">
      <div class="footer-grid">
        <!-- Col 1: Brand -->
        <div>
          <div class="brand-logo" style="margin-bottom:14px;">
            <div class="diamond-badge" style="width:38px; height:38px;">
              <div class="diamond-inner" style="width:32px; height:32px; font-size:15px;">BJ</div>
            </div>
            <div class="brand-names">
              <span class="brand-title" style="font-size:18px;">BJ JEWELLERS</span>
              <span class="brand-subtitle" style="font-size:9.5px;">BALAMURUGAN JEWEL MANUFACTURERS</span>
            </div>
          </div>
          <p class="footer-text">
            Specialized gold ornaments manufacturing enterprise founded in 2010. Serving Coimbatore artisans, retailers and bullion dealers.
          </p>
        </div>

        <!-- Col 2: Address -->
        <div>
          <div class="footer-col-title">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/><circle cx="12" cy="10" r="3"/></svg>
            Workshop Address
          </div>
          <p class="footer-text">
            No. 519, Near Murugan Temple,<br>
            Sukrawarpettai, Gandhi Park,<br>
            Coimbatore, Tamil Nadu – 641001, India.
          </p>
        </div>

        <!-- Col 3: MSME -->
        <div>
          <div class="footer-col-title">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-2 2 2 2 0 01-2-2v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83 0 2 2 0 010-2.83l.06-.06a1.65 1.65 0 00.33-1.82 1.65 1.65 0 00-1.51-1H3a2 2 0 01-2-2 2 2 0 012-2h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 010-2.83 2 2 0 012.83 0l.06.06a1.65 1.65 0 001.82.33H9a1.65 1.65 0 001-1.51V3a2 2 0 012-2 2 2 0 012 2v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 0 2 2 0 010 2.83l-.06.06a1.65 1.65 0 00-.33 1.82V9a1.65 1.65 0 001.51 1H21a2 2 0 012 2 2 2 0 01-2 2h-.09a1.65 1.65 0 00-1.51 1z"/></svg>
            MSME Registration
          </div>
          <p class="footer-text">
            <strong>UDYAM-TN-03-0020333</strong><br>
            NIC Code: 32111<br>
            (Manufacture of Jewellery)
          </p>
        </div>

        <!-- Col 4: WhatsApp -->
        <div>
          <div class="footer-col-title">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07 19.5 19.5 0 01-6-6 19.79 19.79 0 01-3.07-8.67A2 2 0 014.11 2h3a2 2 0 012 1.72 12.84 12.84 0 00.7 2.81 2 2 0 01-.45 2.11L8.09 9.91a16 16 0 006 6l1.27-1.27a2 2 0 012.11-.45 12.84 12.84 0 002.81.7A2 2 0 0122 16.92z"/></svg>
            Direct Support
          </div>
          <p class="footer-text">
            <strong>WhatsApp:</strong> <a href="https://wa.me/918825425541" target="_blank" style="color:var(--accent-green); text-decoration:none; font-weight:700;">+91 88254 25541</a><br>
            <strong>Phone:</strong> +91 99949 11233<br>
            <strong>Hours:</strong> Mon - Sat: 9 AM - 8 PM
          </p>
        </div>
      </div>

      <div class="footer-bottom">
        <div>
          © 2010 – 2026 BALAMURUGAN JEWEL MANUFACTURERS. All rights reserved.
        </div>
        <div class="footer-links">
          <a href="/privacy-policy">Privacy Policy</a>
          <a href="/terms">Terms & Conditions</a>
          <a href="#contact">Contact Us</a>
        </div>
      </div>
    </div>
  </footer>

  <script>
    function toggleFaq(el) {{
      const item = el.parentElement;
      item.classList.toggle('active');
    }}
    function toggleMobileNav() {{
      const drawer = document.getElementById('mobileNavDrawer');
      if (drawer) {{
        drawer.classList.toggle('open');
      }}
    }}
  </script>

</body>
</html>
"""

@router.get("/", response_class=HTMLResponse)
@router.get("/download", response_class=HTMLResponse)
@router.get("/features", response_class=HTMLResponse)
@router.get("/installation-guide", response_class=HTMLResponse)
@router.get("/about", response_class=HTMLResponse)
@router.get("/contact", response_class=HTMLResponse)
@router.get("/faq", response_class=HTMLResponse)
async def public_landing_page(request: Request, db: Session = Depends(get_db)):
    path = request.url.path
    latest_release = (
        db.query(AppRelease)
        .filter(AppRelease.is_active == True)
        .order_by(desc(AppRelease.version_code))
        .first()
    )
    return HTMLResponse(content=get_public_html(request, latest_release, page_path=path))

@router.get("/guide")
async def guide_legacy_redirect():
    return RedirectResponse(url="/installation-guide", status_code=301)

@router.get("/screenshots")
async def screenshots_legacy_redirect():
    return RedirectResponse(url="/", status_code=301)

PRIVACY_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0">
  <title>Privacy Policy | BJ Jewellers Coimbatore — Balamurugan Jewel Manufacturers</title>
  <meta name="description" content="Privacy Policy for BJ JEWELLERS Android app and website (BALAMURUGAN JEWEL MANUFACTURERS), Coimbatore. Information protection, device activation, and data safety.">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="https://bj-jewellers-gold-rate.onrender.com/privacy-policy">
  <meta property="og:locale" content="en_IN">
  <meta property="og:site_name" content="BJ JEWELLERS">
  <meta property="og:type" content="website">
  <meta property="og:title" content="Privacy Policy | BJ Jewellers Coimbatore">
  <meta property="og:description" content="Privacy Policy for BJ JEWELLERS Android application and website by Balamurugan Jewel Manufacturers, Coimbatore.">
  <meta property="og:url" content="https://bj-jewellers-gold-rate.onrender.com/privacy-policy">
  <meta property="og:image" content="https://bj-jewellers-gold-rate.onrender.com/static/og-preview.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Privacy Policy | BJ Jewellers Coimbatore">
  <meta name="twitter:image" content="https://bj-jewellers-gold-rate.onrender.com/static/og-preview.png">
  <link rel="icon" type="image/x-icon" href="/favicon.ico">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="icon" type="image/png" sizes="16x16" href="/static/favicons/favicon-16x16.png">
  <link rel="icon" type="image/png" sizes="32x32" href="/static/favicons/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/static/favicons/favicon-48x48.png">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
  <link rel="manifest" href="/static/site.webmanifest">
  <meta name="theme-color" content="#0B1728">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="dns-prefetch" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      background: #0B1728;
      color: #E2E8F0;
      line-height: 1.7;
      padding: 0 16px 60px;
    }
    header {
      max-width: 900px;
      margin: 0 auto;
      padding: 24px 0 20px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid #1E3352;
    }
    .brand-link {
      display: flex;
      align-items: center;
      gap: 12px;
      text-decoration: none;
      color: #FFD078;
      font-family: 'Cinzel', serif;
      font-weight: 700;
      font-size: 1.15rem;
      letter-spacing: 0.05em;
    }
    .back-btn {
      color: #FFD078;
      text-decoration: none;
      font-size: 0.9rem;
      font-weight: 600;
      padding: 8px 16px;
      border: 1px solid #334E68;
      border-radius: 8px;
      transition: all 0.2s ease;
    }
    .back-btn:hover {
      background: #1E3352;
      border-color: #FFD078;
    }
    main {
      max-width: 900px;
      margin: 40px auto 0;
      background: #14243B;
      border: 1px solid #1E3352;
      border-radius: 16px;
      padding: 40px 32px;
      box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    }
    h1 {
      font-family: 'Cinzel', serif;
      color: #FFD078;
      font-size: 2rem;
      margin-bottom: 8px;
      letter-spacing: 0.03em;
    }
    .meta-bar {
      font-size: 0.85rem;
      color: #94A3B8;
      margin-bottom: 32px;
      padding-bottom: 16px;
      border-bottom: 1px solid #1E3352;
    }
    h2 {
      font-family: 'Cinzel', serif;
      color: #F8FAFC;
      font-size: 1.25rem;
      margin-top: 32px;
      margin-bottom: 12px;
      display: flex;
      align-items: center;
      gap: 8px;
    }
    h2::before {
      content: '';
      display: inline-block;
      width: 4px;
      height: 18px;
      background: #FFD078;
      border-radius: 2px;
    }
    p { margin-bottom: 16px; color: #CBD5E1; font-size: 0.95rem; }
    ul { margin: 0 0 20px 20px; color: #CBD5E1; font-size: 0.95rem; }
    li { margin-bottom: 8px; }
    strong { color: #F8FAFC; }
    .badge {
      display: inline-block;
      padding: 3px 8px;
      background: rgba(255, 208, 120, 0.12);
      color: #FFD078;
      border: 1px solid rgba(255, 208, 120, 0.3);
      border-radius: 4px;
      font-size: 0.8rem;
      font-weight: 600;
    }
    .info-card {
      background: #0B1728;
      border: 1px solid #1E3352;
      border-radius: 12px;
      padding: 20px;
      margin: 20px 0;
    }
    .info-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
      gap: 16px;
      margin-top: 12px;
    }
    .info-item {
      font-size: 0.9rem;
    }
    .info-label {
      color: #94A3B8;
      font-size: 0.8rem;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }
    .info-val {
      color: #F8FAFC;
      font-weight: 600;
      margin-top: 2px;
    }
    footer {
      max-width: 900px;
      margin: 40px auto 0;
      text-align: center;
      font-size: 0.85rem;
      color: #64748B;
      border-top: 1px solid #1E3352;
      padding-top: 24px;
    }
    footer a { color: #FFD078; text-decoration: none; margin: 0 8px; }
    footer a:hover { text-decoration: underline; }
  </style>
</head>
<body>
  <header>
    <a href="/" class="brand-link">
      <svg width="28" height="28" viewBox="0 0 40 40" fill="none"><path d="M20 2L37 12V28L20 38L3 28V12L20 2Z" stroke="#FFD078" stroke-width="2" fill="rgba(255,208,120,0.1)"/><text x="20" y="26" text-anchor="middle" font-family="'Cinzel', serif" font-weight="800" font-size="14" fill="#FFD078">BJ</text></svg>
      <span>BJ JEWELLERS</span>
    </a>
    <a href="/" class="back-btn">← Back to Home</a>
  </header>

  <main>
    <h1>Privacy Policy</h1>
    <div class="meta-bar">
      <span>Official Privacy Statement</span> • <span>Last Updated: November 28, 2026</span> • <span>Effective Date: November 28, 2026</span>
    </div>

    <p>This Privacy Policy describes how <strong>BALAMURUGAN JEWEL MANUFACTURERS</strong> (operating under the trade name <strong>BJ JEWELLERS</strong>) handles information collected through our Android mobile application ("BJ JEWELLERS", "App") and official web services.</p>

    <div class="info-card">
      <div class="info-label">Registered Enterprise Information</div>
      <div class="info-grid">
        <div class="info-item"><div class="info-label">Enterprise Name</div><div class="info-val">BALAMURUGAN JEWEL MANUFACTURERS</div></div>
        <div class="info-item"><div class="info-label">Trade Brand</div><div class="info-val">BJ JEWELLERS</div></div>
        <div class="info-item"><div class="info-label">MSME Udyam Reg.</div><div class="info-val">UDYAM-TN-03-0020333</div></div>
        <div class="info-item"><div class="info-label">NIC Code</div><div class="info-val">32111 (Jewellery Manufacture)</div></div>
        <div class="info-item"><div class="info-label">Established</div><div class="info-val">2010 (16 Years of Excellence)</div></div>
        <div class="info-item"><div class="info-label">Registered City</div><div class="info-val">Coimbatore, Tamil Nadu, India</div></div>
      </div>
    </div>

    <h2>1. Information We Do NOT Collect</h2>
    <p>BJ JEWELLERS is designed strictly as a high-utility commercial market monitoring tool for wholesale jewellery manufacturers, goldsmiths, and jewellery retail partners. We strictly respect user privacy:</p>
    <ul>
      <li><strong>No Personal Identity Information:</strong> We do not ask for or collect names, personal email addresses, phone contacts, or government IDs during public usage.</li>
      <li><strong>No Location Tracking:</strong> We do not access or request GPS, fine location, or coarse location permissions.</li>
      <li><strong>No Device Storage or Media Access:</strong> The app does not access photos, media, files, storage, contacts, or microphones.</li>
      <li><strong>No Financial or Payment Data:</strong> No payment processing, banking credentials, or credit/debit card numbers are ever processed or requested.</li>
      <li><strong>Zero Advertising Trackers:</strong> We do not display third-party advertisements or embed analytics SDKs (e.g., Google AdMob, Facebook Pixel, Unity Ads).</li>
    </ul>

    <h2>2. Device Activation & Cryptographic Security</h2>
    <p>BJ JEWELLERS utilizes a private wholesale device activation model:</p>
    <ul>
      <li><strong>Cryptographic Device Identifier:</strong> During device activation, an anonymous hardware-derived public key identifier (<span class="badge">device_id</span>) is transmitted to verify that the device holds an authorized invitation. This identifier is cryptographically hashed and contains no personal identity.</li>
      <li><strong>Revocation & Deactivation:</strong> If a registered device is retired, the owner can revoke its access from the secure owner portal. No residual personal data is retained.</li>
    </ul>

    <h2>3. Automated Server Security & Operational Logs</h2>
    <p>To deliver real-time Coimbatore Jewellers Association (CJA), Chennai (MJDTA), and national bullion benchmark rates, the application communicates securely with our production backend:</p>
    <ul>
      <li><strong>Transport Security:</strong> All communications use encrypted TLS 1.3 / HTTPS connections with cleartext HTTP disabled.</li>
      <li><strong>Security Audit Logging:</strong> Standard technical request metadata (such as masked client IP address, request timestamp, and API endpoint accessed) is recorded in server access logs strictly for rate limiting, anti-DDoS protection, and firewall security.</li>
      <li><strong>Log Retention Policy:</strong> Operational security logs are automatically purged on a rolling <strong>30-day rotation schedule</strong>.</li>
      <li><strong>Client-Side Local Storage:</strong> User preferences (such as selected calculation units and theme modes) are stored strictly locally on the device using Android SharedPreferences and are never transmitted to external servers.</li>
    </ul>

    <h2>4. Market Data & AI Market Outlook Disclaimer</h2>
    <p>Live spot prices, historical trend charts, and the 24-Hour / 7-Day Market Outlook provided in this application are strictly for manufacturing, trade, and informational reference:</p>
    <ul>
      <li><strong>Algorithmic Forecasts:</strong> The AI Market Outlook utilizes algorithmic time-series analysis (RandomForest and walk-forward validation). It provides technical projections, <strong>not guaranteed financial forecasts or investment advice</strong>.</li>
      <li><strong>Independent Verification:</strong> Users are advised to independently verify spot prices with official association benchmark sources before committing to high-value wholesale transactions.</li>
    </ul>

    <h2>5. Children's Privacy</h2>
    <p>Our application is intended exclusively for commercial jewellery business operations and does not address or serve individuals under the age of 18.</p>

    <h2>6. Contact & Enterprise Address</h2>
    <p>For any privacy inquiries, clarifications, or enterprise verification, please contact us directly:</p>
    <div class="info-card">
      <p style="margin-bottom:8px;"><strong>BALAMURUGAN JEWEL MANUFACTURERS (BJ JEWELLERS)</strong></p>
      <p style="margin-bottom:6px;">No. 519, Near Murugan Temple, Sukrawarpettai, Gandhi Park,<br>Coimbatore, Tamil Nadu, 641001, India</p>
      <p style="margin-bottom:6px;"><strong>Phone Lines:</strong> <a href="tel:+919994911233" style="color:#FFD078;">+91 9994911233</a> / <a href="tel:+918825425541" style="color:#FFD078;">+91 8825425541</a></p>
      <p style="margin-bottom:0;"><strong>Official WhatsApp:</strong> <a href="https://wa.me/918825425541" target="_blank" style="color:#FFD078;">+91 8825425541</a></p>
    </div>
  </main>

  <footer>
    <p>&copy; 2026 BALAMURUGAN JEWEL MANUFACTURERS. All rights reserved.</p>
    <p style="margin-top:8px;">
      <a href="/">Home</a> •
      <a href="/privacy-policy">Privacy Policy</a> •
      <a href="/terms">Terms & Conditions</a> •
      <a href="/download">Download APK</a>
    </p>
  </footer>
</body>
</html>
"""

TERMS_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0">
  <title>Terms & Conditions | BJ Jewellers Coimbatore — Balamurugan Jewel Manufacturers</title>
  <meta name="description" content="Terms & Conditions of service for BJ JEWELLERS Android application and website by BALAMURUGAN JEWEL MANUFACTURERS, Coimbatore.">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="https://bj-jewellers-gold-rate.onrender.com/terms">
  <meta property="og:locale" content="en_IN">
  <meta property="og:site_name" content="BJ JEWELLERS">
  <meta property="og:type" content="website">
  <meta property="og:title" content="Terms & Conditions | BJ Jewellers Coimbatore">
  <meta property="og:description" content="Terms and Conditions of service for BJ JEWELLERS application and website, Coimbatore.">
  <meta property="og:url" content="https://bj-jewellers-gold-rate.onrender.com/terms">
  <meta property="og:image" content="https://bj-jewellers-gold-rate.onrender.com/static/og-preview.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Terms & Conditions | BJ Jewellers Coimbatore">
  <meta name="twitter:image" content="https://bj-jewellers-gold-rate.onrender.com/static/og-preview.png">
  <link rel="icon" type="image/x-icon" href="/favicon.ico">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="icon" type="image/png" sizes="16x16" href="/static/favicons/favicon-16x16.png">
  <link rel="icon" type="image/png" sizes="32x32" href="/static/favicons/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/static/favicons/favicon-48x48.png">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
  <link rel="manifest" href="/static/site.webmanifest">
  <meta name="theme-color" content="#0B1728">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="dns-prefetch" href="https://fonts.gstatic.com">
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      background: #0B1728;
      color: #E2E8F0;
      line-height: 1.7;
      padding: 0 16px 60px;
    }
    header {
      max-width: 900px;
      margin: 0 auto;
      padding: 24px 0 20px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid #1E3352;
    }
    .brand-link {
      display: flex;
      align-items: center;
      gap: 12px;
      text-decoration: none;
      color: #FFD078;
      font-family: 'Cinzel', serif;
      font-weight: 700;
      font-size: 1.15rem;
      letter-spacing: 0.05em;
    }
    .back-btn {
      color: #FFD078;
      text-decoration: none;
      font-size: 0.9rem;
      font-weight: 600;
      padding: 8px 16px;
      border: 1px solid #334E68;
      border-radius: 8px;
      transition: all 0.2s ease;
    }
    .back-btn:hover {
      background: #1E3352;
      border-color: #FFD078;
    }
    main {
      max-width: 900px;
      margin: 40px auto 0;
      background: #14243B;
      border: 1px solid #1E3352;
      border-radius: 16px;
      padding: 40px 32px;
      box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    }
    h1 {
      font-family: 'Cinzel', serif;
      color: #FFD078;
      font-size: 2rem;
      margin-bottom: 8px;
      letter-spacing: 0.03em;
    }
    .meta-bar {
      font-size: 0.85rem;
      color: #94A3B8;
      margin-bottom: 32px;
      padding-bottom: 16px;
      border-bottom: 1px solid #1E3352;
    }
    h2 {
      font-family: 'Cinzel', serif;
      color: #F8FAFC;
      font-size: 1.25rem;
      margin-top: 32px;
      margin-bottom: 12px;
      display: flex;
      align-items: center;
      gap: 8px;
    }
    h2::before {
      content: '';
      display: inline-block;
      width: 4px;
      height: 18px;
      background: #FFD078;
      border-radius: 2px;
    }
    p { margin-bottom: 16px; color: #CBD5E1; font-size: 0.95rem; }
    ul { margin: 0 0 20px 20px; color: #CBD5E1; font-size: 0.95rem; }
    li { margin-bottom: 8px; }
    strong { color: #F8FAFC; }
    .callout {
      background: rgba(255, 208, 120, 0.08);
      border-left: 4px solid #FFD078;
      border-radius: 0 8px 8px 0;
      padding: 16px;
      margin: 20px 0;
      font-size: 0.92rem;
      color: #F8FAFC;
    }
    .info-card {
      background: #0B1728;
      border: 1px solid #1E3352;
      border-radius: 12px;
      padding: 20px;
      margin: 20px 0;
    }
    footer {
      max-width: 900px;
      margin: 40px auto 0;
      text-align: center;
      font-size: 0.85rem;
      color: #64748B;
      border-top: 1px solid #1E3352;
      padding-top: 24px;
    }
    footer a { color: #FFD078; text-decoration: none; margin: 0 8px; }
    footer a:hover { text-decoration: underline; }
  </style>
</head>
<body>
  <header>
    <a href="/" class="brand-link">
      <svg width="28" height="28" viewBox="0 0 40 40" fill="none"><path d="M20 2L37 12V28L20 38L3 28V12L20 2Z" stroke="#FFD078" stroke-width="2" fill="rgba(255,208,120,0.1)"/><text x="20" y="26" text-anchor="middle" font-family="'Cinzel', serif" font-weight="800" font-size="14" fill="#FFD078">BJ</text></svg>
      <span>BJ JEWELLERS</span>
    </a>
    <a href="/" class="back-btn">← Back to Home</a>
  </header>

  <main>
    <h1>Terms & Conditions</h1>
    <div class="meta-bar">
      <span>Terms of Service & Usage Agreement</span> • <span>Last Updated: November 28, 2026</span> • <span>Effective Date: November 28, 2026</span>
    </div>

    <p>Welcome to <strong>BJ JEWELLERS</strong>, provided and operated by <strong>BALAMURUGAN JEWEL MANUFACTURERS</strong> ("we", "us", "our"), a registered Micro Enterprise established in 2010 in Coimbatore, Tamil Nadu, India (MSME Registration: <strong>UDYAM-TN-03-0020333</strong>, NIC Code: <strong>32111</strong>).</p>

    <div class="callout">
      By downloading, installing, accessing, or activating the BJ JEWELLERS Android application or using this website, you agree to be bound by these Terms and Conditions. If you do not agree with these terms, please refrain from using the software.
    </div>

    <h2>1. Scope of the Application</h2>
    <p>The BJ JEWELLERS mobile application is specialized commercial utility software engineered for gold ornaments manufacturers, goldsmiths, bullion dealers, jewellery retailers, and wholesale clients. The application provides:</p>
    <ul>
      <li>Live spot bullion quotes for Coimbatore Jewellers Association (CJA) and Chennai (MJDTA) benchmark rates.</li>
      <li>National reference benchmark monitoring (IBJA, MCX Spot, Metals.dev).</li>
      <li>Manufacturing utility calculators (gold purity conversion, wastage calculation, touch purity, making charges, and GST).</li>
      <li>Historical market trend charts and technical market momentum indicators.</li>
      <li>Offline calculation capability with automated data caching.</li>
    </ul>

    <h2>2. Absolute Market Risk & No Financial Advice Disclaimer</h2>
    <p>Precious metal spot rates fluctuate in real-time due to international currency exchanges, central bank monetary policy, import duties, and global bullion market volatility.</p>
    <ul>
      <li><strong>Informational Use Only:</strong> All market rates, historical candlestick charts, and pricing data displayed are for trade reference and manufacturing estimation only.</li>
      <li><strong>AI Market Outlook Disclaimer:</strong> The AI Market Outlook feature provides technical momentum indicators derived algorithmically from historical time-series data. <strong>It does NOT constitute investment, financial, tax, or legal advice.</strong> Neither BJ JEWELLERS nor BALAMURUGAN JEWEL MANUFACTURERS guarantees any future market movement or price direction.</li>
      <li><strong>Independent Verification:</strong> Users are solely responsible for independently confirming market prices with official association boards before executing physical bullion transactions or legal binding contracts.</li>
      <li><strong>Limitation of Liability:</strong> BALAMURUGAN JEWEL MANUFACTURERS disclaims any liability for financial losses, lost profits, or business damages resulting from reliance on rate quotes or technical calculations.</li>
    </ul>

    <h2>3. Authorized Device Activation & Private Distribution</h2>
    <p>The application is distributed as a signed APK for private enterprise access:</p>
    <ul>
      <li>Access to live rates and server synchronization requires activation with an authorized business activation key.</li>
      <li>Activation binds cryptographically to an authorized device. Users must not attempt to duplicate, bypass, or crack the device authentication protocol.</li>
      <li>We reserve the right to revoke or suspend device activations found to be in violation of security policies or unauthorized distribution.</li>
    </ul>

    <h2>4. Intellectual Property & Prohibited Use</h2>
    <ul>
      <li>All trademarks, logos, brand names, visual interfaces, UI styling, and software algorithms are the proprietary property of BALAMURUGAN JEWEL MANUFACTURERS.</li>
      <li>Association names (CJA, MJDTA, IBJA, MCX) belong to their respective statutory and trade organizations and are referenced strictly for comparative trade attribution.</li>
      <li>You agree not to reverse-engineer, decompile, crawl, or scrape backend APIs or disrupt service infrastructure.</li>
    </ul>

    <h2>5. Governing Law & Jurisdiction</h2>
    <p>These Terms and Conditions shall be governed by and construed in accordance with the laws of the <strong>Republic of India</strong>. Any dispute or claim arising out of or in connection with the application, backend services, or these terms shall be subject to the exclusive jurisdiction of the competent courts in <strong>Coimbatore, Tamil Nadu, India</strong>.</p>

    <h2>6. Contact Details</h2>
    <div class="info-card">
      <p style="margin-bottom:8px;"><strong>BALAMURUGAN JEWEL MANUFACTURERS (BJ JEWELLERS)</strong></p>
      <p style="margin-bottom:6px;">No. 519, Near Murugan Temple, Sukrawarpettai, Gandhi Park,<br>Coimbatore, Tamil Nadu, 641001, India</p>
      <p style="margin-bottom:6px;"><strong>Phone Lines:</strong> <a href="tel:+919994911233" style="color:#FFD078;">+91 9994911233</a> / <a href="tel:+918825425541" style="color:#FFD078;">+91 8825425541</a></p>
      <p style="margin-bottom:0;"><strong>WhatsApp Support:</strong> <a href="https://wa.me/918825425541" target="_blank" style="color:#FFD078;">+91 8825425541</a></p>
    </div>
  </main>

  <footer>
    <p>&copy; 2026 BALAMURUGAN JEWEL MANUFACTURERS. All rights reserved.</p>
    <p style="margin-top:8px;">
      <a href="/">Home</a> •
      <a href="/privacy-policy">Privacy Policy</a> •
      <a href="/terms">Terms & Conditions</a> •
      <a href="/download">Download APK</a>
    </p>
  </footer>
</body>
</html>
"""

@router.get("/privacy-policy", response_class=HTMLResponse)
async def privacy_policy_page():
    return HTMLResponse(content=PRIVACY_HTML)

@router.get("/privacy")
async def privacy_legacy_redirect():
    return RedirectResponse(url="/privacy-policy", status_code=301)

@router.get("/terms", response_class=HTMLResponse)
async def terms_page():
    return HTMLResponse(content=TERMS_HTML)

@router.get("/terms-and-conditions")
async def terms_legacy_redirect():
    return RedirectResponse(url="/terms", status_code=301)

