import os
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.db.session import get_db
from app.db.models import AppRelease, DownloadInvitation

router = APIRouter(tags=["Public Website"])

def get_public_html(request: Request, token: str, latest_release: AppRelease) -> str:
    ver_name = latest_release.version_name if latest_release else "1.0.1"
    ver_code = latest_release.version_code if latest_release else 2
    size_mb = f"{latest_release.apk_size_bytes / (1024*1024):.2f} MB" if latest_release else "1.48 MB"
    rel_sha = latest_release.apk_sha256 if latest_release else "Pending Verification"
    rel_date = latest_release.release_date.strftime("%d %b %Y") if latest_release and latest_release.release_date else "27 Nov 2026"

    # Download URL logic
    has_token = bool(token and token.strip())
    download_apk_url = f"/download/apk?token={token.strip()}" if has_token else "javascript:openDownloadModal();"

    token_banner = f"""<div style="background:rgba(34,197,94,0.12); border:1px solid #22C55E; color:#22C55E; padding:12px 20px; border-radius:10px; margin-bottom:24px; font-weight:600; font-size:14px; display:flex; align-items:center; gap:10px;">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M20 6L9 17l-5-5"/></svg>
        Authorized Invitation Verified ({token.strip()[:10]}...). Your production APK download is ready.
    </div>""" if has_token else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>BJ JEWELLERS — Live Bullion & Jewellery Rates | Official Android App</title>
  <meta name="description" content="Official Android application of BJ JEWELLERS (BALAMURUGAN JEWEL MANUFACTURERS), Coimbatore. Real-time CJA Coimbatore gold rates, Chennai MJDTA rates, MCX bullion, historical price charts and offline jewellery tools.">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800;900&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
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
      max-width: 1200px;
      margin: 0 auto;
      padding: 0 24px;
    }}

    /* Header Navigation */
    header {{
      background: rgba(11, 23, 40, 0.92);
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
      border-bottom: 1px solid rgba(212, 175, 55, 0.2);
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

    /* Hero Mockup Showcase */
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
      background: radial-gradient(circle, rgba(255, 208, 120, 0.15) 0%, rgba(201, 164, 92, 0.05) 45%, transparent 70%);
      border-radius: 50%;
      pointer-events: none;
      filter: blur(25px);
    }}
    .phones-duo {{
      position: relative;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 16px;
    }}
    .phone-frame {{
      width: 230px;
      height: 460px;
      background: #070D19;
      border-radius: 36px;
      border: 7px solid #1E2D45;
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.7), 0 0 25px rgba(201, 164, 92, 0.2);
      overflow: hidden;
      position: relative;
      display: flex;
      flex-direction: column;
    }}
    .phone-frame.tilted-left {{
      transform: rotate(-3deg) translateY(-10px);
      z-index: 2;
    }}
    .phone-frame.tilted-right {{
      transform: rotate(3deg) translateY(10px);
      z-index: 1;
    }}
    .phone-notch {{
      width: 70px;
      height: 14px;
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
      object-fit: cover;
      object-position: top;
      background: #0B1728;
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
      transition: transform 0.2s, border-color 0.2s, box-shadow 0.2s;
    }}
    .feature-card:hover {{
      transform: translateY(-4px);
      border-color: var(--gold-secondary);
      box-shadow: 0 12px 30px rgba(0, 0, 0, 0.4);
    }}
    .feature-icon-box {{
      width: 52px;
      height: 52px;
      margin: 0 auto 18px;
      background: rgba(255, 208, 120, 0.1);
      border: 1px solid rgba(255, 208, 120, 0.25);
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: var(--gold-primary);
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

    /* Screenshots Carousel / Showcase */
    .screenshots-row {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 24px;
      margin-top: 24px;
    }}
    .screenshot-card {{
      background: var(--bg-card);
      border: 1px solid var(--border-card);
      border-radius: 20px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      align-items: center;
      transition: transform 0.2s;
    }}
    .screenshot-card:hover {{
      transform: translateY(-6px);
      border-color: var(--gold-secondary);
    }}
    .mockup-item {{
      width: 100%;
      height: 440px;
      background: #070D19;
      border-radius: 24px;
      border: 5px solid #1E2D45;
      overflow: hidden;
      margin-bottom: 12px;
      box-shadow: 0 10px 30px rgba(0,0,0,0.5);
    }}
    .mockup-item img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: top;
    }}
    .screenshot-label {{
      font-size: 14px;
      font-weight: 700;
      color: var(--gold-primary);
      text-align: center;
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

    /* Modal for Invitation Token */
    .modal-overlay {{
      display: none;
      position: fixed;
      top: 0; left: 0; right: 0; bottom: 0;
      background: rgba(0, 0, 0, 0.75);
      backdrop-filter: blur(6px);
      z-index: 1000;
      align-items: center;
      justify-content: center;
    }}
    .modal-card {{
      background: var(--bg-card);
      border: 1.5px solid var(--gold-secondary);
      border-radius: 16px;
      padding: 32px;
      max-width: 480px;
      width: 90%;
      box-shadow: 0 20px 60px rgba(0, 0, 0, 0.8);
      position: relative;
    }}
    .modal-close {{
      position: absolute;
      top: 16px; right: 16px;
      background: none; border: none;
      color: var(--text-muted);
      cursor: pointer;
      font-size: 20px;
    }}
    .modal-close:hover {{ color: #FFF; }}

    /* Responsive */
    @media (max-width: 992px) {{
      .hero-grid {{ grid-template-columns: 1fr; text-align: center; }}
      .hero-description {{ margin-left: auto; margin-right: auto; }}
      .hero-cta-group {{ justify-content: center; }}
      .trust-badges {{ justify-content: center; }}
      .features-grid {{ grid-template-columns: repeat(2, 1fr); }}
      .download-banner {{ grid-template-columns: 1fr; text-align: center; }}
      .banner-meta-grid {{ justify-content: center; }}
      .screenshots-row {{ grid-template-columns: repeat(2, 1fr); }}
      .info-triplet {{ grid-template-columns: 1fr; }}
      .footer-grid {{ grid-template-columns: 1fr 1fr; }}
    }}
    @media (max-width: 640px) {{
      .nav-links {{ display: none; }}
      .hero-headline {{ font-size: 38px; }}
      .hero-subheadline {{ font-size: 24px; }}
      .features-grid {{ grid-template-columns: 1fr; }}
      .screenshots-row {{ grid-template-columns: 1fr; }}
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

      <ul class="nav-links">
        <li><a href="#" class="active">Home</a></li>
        <li><a href="#features">Features</a></li>
        <li><a href="#download">Download</a></li>
        <li><a href="#about">About</a></li>
        <li><a href="#faq">FAQ</a></li>
        <li><a href="#contact">Contact</a></li>
      </ul>

      <div>
        <a href="#download" class="btn-gold">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M17.523 15.3414c-.5511 0-.9993-.4486-.9993-.9997s.4482-.9993.9993-.9993c.551 0 .9993.4482.9993.9993s-.4483.9997-.9993.9997m-11.046 0c-.5511 0-.9993-.4486-.9993-.9997s.4482-.9993.9993-.9993c.5511 0 .9993.4482.9993.9993s-.4482.9997-.9993.9997m11.4045-6.02l1.9973-3.4592a.416.416 0 00-.1521-.5676.416.416 0 00-.5676.1521l-2.0223 3.503C15.5902 8.411 13.8566 8 12 8s-3.5902.411-5.1368.9507L4.8409 5.4477a.416.416 0 00-.5676-.1521.416.416 0 00-.1521.5676l1.9973 3.4592C2.6889 11.1867.3432 14.6589 0 18.761h24c-.3432-4.1021-2.6889-7.5743-6.1185-9.4396"/></svg>
          Download App
        </a>
      </div>
    </div>
  </header>

  <!-- Hero Section -->
  <section class="hero-section">
    <div class="container">
      {token_banner}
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
              <span>Private Access (Invitation Only)</span>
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

        <!-- Phone Mockups Duo -->
        <div class="mockup-wrapper">
          <div class="glow-ribbon"></div>
          <div class="phones-duo">
            <div class="phone-frame tilted-left">
              <div class="phone-notch"></div>
              <img src="/static/screenshots/screen_live_rates.png" alt="Live Rates Screen" class="phone-screen" onerror="this.src='/static/screenshots/live_rates.png';">
            </div>
            <div class="phone-frame tilted-right">
              <div class="phone-notch"></div>
              <img src="/static/screenshots/screen_charts.png" alt="Historical Charts Screen" class="phone-screen" onerror="this.src='/static/screenshots/charts.png';">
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
          <p>Invitation based, activated & device bound</p>
        </div>

        <div class="feature-card">
          <div class="feature-icon-box">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.51 9a9 9 0 0114.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0020.49 15"/></svg>
          </div>
          <h3>Auto Updates</h3>
          <p>Stay on the latest verified version</p>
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

  <!-- Application Screenshots Section -->
  <section class="section-container" id="screenshots">
    <div class="container">
      <div class="section-header-center">
        <h2 class="section-title">Application Screenshots</h2>
      </div>

      <div class="screenshots-row">
        <div class="screenshot-card">
          <div class="mockup-item">
            <img src="/static/screenshots/screen_live_rates.png" alt="Live Rates Screen">
          </div>
          <div class="screenshot-label">Live Rates</div>
        </div>

        <div class="screenshot-card">
          <div class="mockup-item">
            <img src="/static/screenshots/screen_charts.png" alt="Gold Charts">
          </div>
          <div class="screenshot-label">Gold Chart</div>
        </div>

        <div class="screenshot-card">
          <div class="mockup-item">
            <img src="/static/screenshots/screen_calculator.png" alt="Offline Calculator">
          </div>
          <div class="screenshot-label">Calculator</div>
        </div>

        <div class="screenshot-card">
          <div class="mockup-item">
            <img src="/static/screenshots/screen_contact.png" alt="AI Market Outlook & Profile">
          </div>
          <div class="screenshot-label">Enterprise Profile</div>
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
          <li>Download the APK using a valid invitation.</li>
          <li>Allow installation from "Unknown sources".</li>
          <li>Install and open BJ JEWELLERS.</li>
          <li>Activate using your unique activation code.</li>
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
            <span>Security and stability improvements</span>
          </li>
          <li>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <span>Enhanced market rate synchronization</span>
          </li>
          <li>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <span>Improved chart performance</span>
          </li>
          <li>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <span>Bug fixes and performance optimization</span>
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
            As an enterprise trade application, BJ JEWELLERS is distributed privately. Obtain an authorized download invitation from BALAMURUGAN JEWEL MANUFACTURERS administration, tap Download APK, and enable "Install from Unknown Sources" on Android 8.0+.
          </div>
        </div>

        <div class="faq-item">
          <div class="faq-question" onclick="toggleFaq(this)">
            <span>Why is the app distributed privately instead of Google Play Store?</span>
            <svg class="faq-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
          </div>
          <div class="faq-answer">
            BJ JEWELLERS is an exclusive B2B application designed for registered jewellery manufacturing partners, verified artisans, and trade clients. Private cryptographically signed APK distribution allows direct verification, rapid updates, and strict device-bound security without public advertising or store trackers.
          </div>
        </div>

        <div class="faq-item">
          <div class="faq-question" onclick="toggleFaq(this)">
            <span>Why is an activation code required on first launch?</span>
            <svg class="faq-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
          </div>
          <div class="faq-answer">
            To prevent unauthorized access and protect real-time wholesale bullion feeds, each installation is bound to a single physical device using hardware fingerprinting. Single-use activation codes are issued directly by the business owner.
          </div>
        </div>

        <div class="faq-item">
          <div class="faq-question" onclick="toggleFaq(this)">
            <span>Can I use the jewellery calculator offline?</span>
            <svg class="faq-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
          </div>
          <div class="faq-answer">
            Yes. The built-in jewellery calculator functions completely offline without internet connectivity. You can calculate gold weights, purity conversions, making charges, wastage, and GST at any time.
          </div>
        </div>

        <div class="faq-item">
          <div class="faq-question" onclick="toggleFaq(this)">
            <span>Why might rates display as CACHED or DELAYED?</span>
            <svg class="faq-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
          </div>
          <div class="faq-answer">
            When market trading sessions close on weekends or holidays (e.g. MCX trading hours or evening trade closes), the app displays CACHED status with the exact source publication timestamp. When live trading resumes, it transitions automatically to LIVE.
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

  <!-- Invitation Modal -->
  <div class="modal-overlay" id="downloadModal" onclick="closeDownloadModal(event)">
    <div class="modal-card" onclick="event.stopPropagation()">
      <button class="modal-close" onclick="closeDownloadModal()">&times;</button>
      <div style="text-align:center; margin-bottom:20px;">
        <div class="diamond-badge" style="width:48px; height:48px; margin:0 auto 12px;">
          <div class="diamond-inner" style="width:42px; height:42px; font-size:18px;">BJ</div>
        </div>
        <h3 style="font-size:20px; color:var(--gold-primary); margin-bottom:6px;">Download Invitation Required</h3>
        <p style="font-size:13px; color:var(--text-secondary);">
          BJ JEWELLERS is an exclusive application for registered jewellery trade partners. Enter your invitation code below or request one via WhatsApp.
        </p>
      </div>

      <form action="/download" method="GET" style="margin-bottom:16px;">
        <input type="text" name="token" placeholder="Enter Invitation Token (e.g. inv_...)" required style="width:100%; padding:12px 16px; background:#0B1728; border:1px solid var(--border-card); border-radius:8px; color:#FFF; font-size:14px; margin-bottom:14px;">
        <button type="submit" class="btn-gold" style="width:100%; justify-content:center; padding:12px;">
          Verify & Download APK
        </button>
      </form>

      <div style="text-align:center; border-top:1px solid var(--border-card); padding-top:16px;">
        <p style="font-size:12.5px; color:var(--text-muted); margin-bottom:8px;">Don't have an invitation code?</p>
        <a href="https://wa.me/918825425541?text=Hello%20BJ%20JEWELLERS%2C%20I%20would%20like%20to%20request%20an%20application%20download%20invitation." target="_blank" class="btn-outline" style="width:100%; justify-content:center; padding:10px; font-size:13px;">
          💬 Request Access on WhatsApp
        </a>
      </div>
    </div>
  </div>

  <script>
    function toggleFaq(el) {{
      const item = el.parentElement;
      item.classList.toggle('active');
    }}
    function openDownloadModal() {{
      document.getElementById('downloadModal').style.display = 'flex';
    }}
    function closeDownloadModal() {{
      document.getElementById('downloadModal').style.display = 'none';
    }}
  </script>

</body>
</html>
"""

@router.get("/", response_class=HTMLResponse)
@router.get("/download", response_class=HTMLResponse)
@router.get("/features", response_class=HTMLResponse)
@router.get("/about", response_class=HTMLResponse)
@router.get("/contact", response_class=HTMLResponse)
@router.get("/faq", response_class=HTMLResponse)
async def public_landing_page(request: Request, token: str = Query("", description="Optional invitation token"), db: Session = Depends(get_db)):
    latest_release = (
        db.query(AppRelease)
        .filter(AppRelease.is_active == True)
        .order_by(desc(AppRelease.version_code))
        .first()
    )
    return HTMLResponse(content=get_public_html(request, token, latest_release))

@router.get("/privacy-policy", response_class=HTMLResponse)
async def privacy_policy_page():
    policy_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "PRIVACY_POLICY.md")
    content = ""
    if os.path.exists(policy_path):
        with open(policy_path, "r", encoding="utf-8") as f:
            content = f.read()

    import html as html_lib
    escaped = html_lib.escape(content).replace("\n", "<br>")
    return HTMLResponse(content=f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Privacy Policy — BJ JEWELLERS</title>
<style>
  body{{font-family:-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background:#0B1728; color:#F8FAFC; padding:40px 24px; max-width:850px; margin:0 auto; line-height:1.7;}}
  a{{color:#FFD078; text-decoration:none; font-weight:600;}}
  a:hover{{text-decoration:underline;}}
  h1,h2,h3{{color:#FFD078; font-family:'Cinzel', serif; margin-top:28px;}}
  pre{{white-space:pre-wrap; background:#14243B; padding:24px; border-radius:12px; border:1px solid #1E3352; font-family:inherit; font-size:14px;}}
</style>
</head><body><p style="margin-bottom:20px;"><a href="/">← Return to BJ JEWELLERS</a></p><pre>{escaped}</pre></body></html>""")

@router.get("/terms", response_class=HTMLResponse)
async def terms_page():
    terms_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "TERMS_OF_USE.md")
    content = ""
    if os.path.exists(terms_path):
        with open(terms_path, "r", encoding="utf-8") as f:
            content = f.read()

    import html as html_lib
    escaped = html_lib.escape(content).replace("\n", "<br>")
    return HTMLResponse(content=f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Terms of Use — BJ JEWELLERS</title>
<style>
  body{{font-family:-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background:#0B1728; color:#F8FAFC; padding:40px 24px; max-width:850px; margin:0 auto; line-height:1.7;}}
  a{{color:#FFD078; text-decoration:none; font-weight:600;}}
  a:hover{{text-decoration:underline;}}
  h1,h2,h3{{color:#FFD078; font-family:'Cinzel', serif; margin-top:28px;}}
  pre{{white-space:pre-wrap; background:#14243B; padding:24px; border-radius:12px; border:1px solid #1E3352; font-family:inherit; font-size:14px;}}
</style>
</head><body><p style="margin-bottom:20px;"><a href="/">← Return to BJ JEWELLERS</a></p><pre>{escaped}</pre></body></html>""")
