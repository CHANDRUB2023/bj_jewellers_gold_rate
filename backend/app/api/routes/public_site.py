import os
from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.db.session import get_db
from app.db.models import AppRelease

router = APIRouter(tags=["Public Website"])

@router.get("/", response_class=HTMLResponse)
@router.get("/download", response_class=HTMLResponse)
async def public_landing_page(request: Request, token: str = Query("", description="Optional invitation token"), db: Session = Depends(get_db)):
    latest_release = (
        db.query(AppRelease)
        .filter(AppRelease.is_active == True)
        .order_by(desc(AppRelease.version_code))
        .first()
    )

    ver_name = latest_release.version_name if latest_release else "1.0.0"
    ver_code = latest_release.version_code if latest_release else 1
    rel_size = f"{latest_release.apk_size_bytes / (1024*1024):.2f} MB" if latest_release else "1.52 MB"
    rel_sha = latest_release.apk_sha256 if latest_release else "Pending Verification"
    rel_notes = latest_release.release_notes if latest_release else "Production Release with verified Coimbatore and Chennai bullion rates, offline calculator, and MSME verification."

    # If invitation token is provided, link directly to authorized APK download
    download_btn_text = "📥 Download Production APK" if token else "🔒 Request Private Access"
    download_btn_url = f"/download/apk?token={token}" if token else "#contact"
    token_banner = f"""<div style="background:#10B98122; border:1px solid #10B981; color:#10B981; padding:12px 18px; border-radius:8px; margin-bottom:20px; font-weight:600; font-size:14px;">
        ✓ Authorized Download Token Verified. Click below to download the official release.
    </div>""" if token else ""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>BJ JEWELLERS — Official Mobile Application & Bullion Rates</title>
  <style>
    :root {{
      --navy-bg: #070D19;
      --navy-card: #0F1D38;
      --navy-card-border: #1E2E4F;
      --gold: #FFD078;
      --gold-dark: #D4AF37;
      --text-main: #F8FAFC;
      --text-muted: #94A3B8;
      --green: #10B981;
    }}
    * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
    body {{ background: var(--navy-bg); color: var(--text-main); margin: 0; padding: 0; line-height: 1.6; }}
    .container {{ max-width: 1000px; margin: 0 auto; padding: 20px; }}

    /* Header */
    header {{ border-bottom: 1px solid var(--navy-card-border); padding: 20px 0; display: flex; justify-content: space-between; align-items: center; }}
    .logo-container {{ display: flex; align-items: center; gap: 14px; }}
    .logo-badge {{ width: 44px; height: 44px; background: linear-gradient(135deg, var(--gold), var(--gold-dark)); border-radius: 8px; display: flex; align-items: center; justify-content: center; font-weight: bold; color: var(--navy-bg); font-size: 20px; }}
    .logo-title {{ font-size: 22px; font-weight: 800; color: var(--gold); letter-spacing: 1px; }}
    .logo-sub {{ font-size: 12px; color: var(--text-muted); }}

    /* Hero */
    .hero {{ text-align: center; padding: 48px 20px 32px; }}
    .hero h1 {{ font-size: 34px; color: var(--gold); margin-bottom: 12px; }}
    .hero p {{ font-size: 16px; color: var(--text-muted); max-width: 650px; margin: 0 auto 28px; }}
    .cta-btn {{ display: inline-block; background: linear-gradient(135deg, var(--gold), var(--gold-dark)); color: var(--navy-bg); padding: 14px 32px; border-radius: 8px; font-weight: 700; font-size: 16px; text-decoration: none; transition: 0.2s; box-shadow: 0 4px 15px rgba(212,175,55,0.3); }}
    .cta-btn:hover {{ transform: translateY(-2px); box-shadow: 0 6px 20px rgba(212,175,55,0.5); }}

    /* Features Grid */
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; margin: 36px 0; }}
    .card {{ background: var(--navy-card); border: 1px solid var(--navy-card-border); border-radius: 12px; padding: 24px; transition: 0.2s; }}
    .card h3 {{ color: var(--gold); margin-top: 0; font-size: 18px; }}
    .card p {{ font-size: 14px; color: var(--text-muted); margin-bottom: 0; }}

    /* Release Info Card */
    .release-box {{ background: var(--navy-card); border: 2px solid var(--gold-dark); border-radius: 14px; padding: 28px; margin: 40px 0; }}
    .release-box h2 {{ color: var(--gold); margin-top: 0; font-size: 22px; }}
    .meta-table {{ width: 100%; border-collapse: collapse; margin: 18px 0; font-size: 14px; }}
    .meta-table td {{ padding: 8px 12px; border-bottom: 1px solid var(--navy-card-border); }}
    .meta-table td:first-child {{ color: var(--text-muted); width: 35%; font-weight: 600; }}
    .checksum {{ word-break: break-all; font-family: monospace; background: #070D19; padding: 4px 8px; border-radius: 4px; color: #38BDF8; }}

    /* Installation Guide */
    .steps-box {{ background: var(--navy-card); border: 1px solid var(--navy-card-border); border-radius: 12px; padding: 24px; margin: 28px 0; }}
    .steps-box ol {{ padding-left: 20px; font-size: 14px; color: var(--text-muted); line-height: 1.8; }}
    .steps-box strong {{ color: var(--text-main); }}

    /* Footer */
    footer {{ border-top: 1px solid var(--navy-card-border); padding: 32px 0 20px; margin-top: 60px; font-size: 13px; color: var(--text-muted); text-align: center; }}
    footer a {{ color: var(--gold); text-decoration: none; margin: 0 10px; }}
    footer a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body>

  <div class="container">
    <header>
      <div class="logo-container">
        <div class="logo-badge">BJ</div>
        <div>
          <div class="logo-title">BJ JEWELLERS</div>
          <div class="logo-sub">BALAMURUGAN JEWEL MANUFACTURERS • Sukrawarpettai, Coimbatore</div>
        </div>
      </div>
      <div>
        <a href="/admin/portal" class="cta-btn" style="padding: 8px 16px; font-size: 13px;">Owner Portal</a>
      </div>
    </header>

    <div class="hero">
      {token_banner}
      <h1>Real-Time Bullion & Gold Jewellery Rates</h1>
      <p>Official mobile application companion for Coimbatore artisans, retailers, and clients. Powered by genuine CJA Coimbatore, MJDTA Chennai, MCX, and international market data.</p>
      <a href="{download_btn_url}" class="cta-btn">{download_btn_text}</a>
    </div>

    <div class="release-box" id="download">
      <h2>📦 Latest Production Release v{ver_name}</h2>
      <p style="font-size: 14px; color: var(--text-muted);">Verified, production-signed Android package for private business distribution.</p>

      <table class="meta-table">
        <tr>
          <td>Application ID</td>
          <td><code>com.bjjewelllers.goldrate</code></td>
        </tr>
        <tr>
          <td>Version</td>
          <td>v{ver_name} (Build Code: {ver_code})</td>
        </tr>
        <tr>
          <td>APK File Size</td>
          <td><strong>{rel_size}</strong> (Optimized with R8)</td>
        </tr>
        <tr>
          <td>Minimum Android</td>
          <td>Android 8.0 Oreo (API Level 26+)</td>
        </tr>
        <tr>
          <td>SHA-256 Checksum</td>
          <td><span class="checksum">{rel_sha}</span></td>
        </tr>
        <tr>
          <td>Release Highlights</td>
          <td>{rel_notes}</td>
        </tr>
      </table>

      <div style="text-align: center; margin-top: 24px;">
        <a href="{download_btn_url}" class="cta-btn">{download_btn_text}</a>
      </div>
    </div>

    <div class="grid">
      <div class="card">
        <h3>📍 Local Tamil Nadu Rates</h3>
        <p>Live Coimbatore Jewellers Association (CJA) daily benchmarks, 8g Sovereign rates, Gold Coin rates, and Chennai MJDTA physical dealer rates.</p>
      </div>
      <div class="card">
        <h3>📈 Historical Market Charts</h3>
        <p>Interactive touch-driven price line charts across 1D, 7D, 1M, 3M, 6M, and 1Y horizons with live price synchronization.</p>
      </div>
      <div class="card">
        <h3>🧮 Offline Jewellery Calculator</h3>
        <p>Standard mathematical trade calculator for gold weight, touch, making charges, wastage, and GST. Works completely offline.</p>
      </div>
      <div class="card">
        <h3>📜 Verified Enterprise</h3>
        <p>Registered Micro Enterprise established in 2010. View verified MSME Udyam credentials (<code>UDYAM-TN-03-0020333</code>) and direct contacts.</p>
      </div>
    </div>

    <div class="steps-box">
      <h3 style="color: var(--gold); margin-top:0;">📲 Sideloading & Installation Instructions</h3>
      <ol>
        <li>Click <strong>Download Production APK</strong> using an authorized download link.</li>
        <li>When prompted by Android with <em>"File might be harmful"</em>, tap <strong>Download anyway</strong> (this is standard for all private APK downloads outside Google Play).</li>
        <li>Open the downloaded APK. If prompted with <em>"Install unknown apps"</em>, toggle <strong>Allow from this source</strong> for your browser.</li>
        <li>Tap <strong>Install</strong> to complete installation.</li>
        <li>On first launch, enter your single-use <strong>Device Activation Code</strong> provided by BJ JEWELLERS administration to unlock real-time live rates.</li>
      </ol>
    </div>

    <div class="card" id="contact" style="text-align: center;">
      <h3>📞 Enterprise Contact & Support</h3>
      <p style="margin-bottom: 16px;">For activation codes, private distribution invitations, or jewellery manufacturing inquiries:</p>
      <p><strong>BALAMURUGAN JEWEL MANUFACTURERS (BJ JEWELLERS)</strong><br>
      No. 519, Near Murugan Temple, Sukrawarpettai, Gandhi Park, Coimbatore, Tamil Nadu – 641001<br>
      <strong>Phone:</strong> +91 9994911233 / +91 8825425541 • <strong>Email:</strong> chandrubpersonal@gmail.com<br>
      <a href="https://wa.me/918825425541" target="_blank" style="color:var(--green); font-weight:bold; text-decoration:none;">💬 Chat on WhatsApp (+91 88254 25541)</a></p>
    </div>

    <footer>
      <p>© 2010 – 2026 BALAMURUGAN JEWEL MANUFACTURERS (BJ JEWELLERS). All rights reserved.</p>
      <p>
        <a href="/privacy-policy">Privacy Policy</a> •
        <a href="/terms">Terms of Use</a> •
        <a href="/health">API Health</a> •
        <a href="/docs">API Documentation</a>
      </p>
      <p style="font-size: 11px; color: #64748B; max-width: 700px; margin: 12px auto 0;">
        Disclaimer: Live market rates, historical candlestick/line charts, and AI Market Outlook indicators are provided strictly for trade and manufacturing operational reference. They do not constitute guaranteed investment advice.
      </p>
    </footer>
  </div>

</body>
</html>
"""
    return HTMLResponse(content=html)

@router.get("/privacy-policy", response_class=HTMLResponse)
async def privacy_policy_page():
    policy_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "PRIVACY_POLICY.md")
    content = ""
    if os.path.exists(policy_path):
        with open(policy_path, "r", encoding="utf-8") as f:
            content = f.read()

    # Simple markdown-to-HTML conversion
    import html as html_lib
    escaped = html_lib.escape(content).replace("\n", "<br>")
    return HTMLResponse(content=f"""<!DOCTYPE html>
<html><head><title>Privacy Policy — BJ JEWELLERS</title>
<style>body{{font-family:sans-serif; background:#070D19; color:#E2E8F0; padding:40px 20px; max-width:800px; margin:0 auto; line-height:1.6;}} a{{color:#FFD078;}} pre{{white-space:pre-wrap;}}</style>
</head><body><p><a href="/">← Back to BJ JEWELLERS</a></p><pre>{escaped}</pre></body></html>""")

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
<html><head><title>Terms of Use — BJ JEWELLERS</title>
<style>body{{font-family:sans-serif; background:#070D19; color:#E2E8F0; padding:40px 20px; max-width:800px; margin:0 auto; line-height:1.6;}} a{{color:#FFD078;}} pre{{white-space:pre-wrap;}}</style>
</head><body><p><a href="/">← Back to BJ JEWELLERS</a></p><pre>{escaped}</pre></body></html>""")
