import os
import hmac
import hashlib
from datetime import datetime, timezone, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request, Form, Query, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.config import settings
from app.db.session import get_db
from app.db.models import (
    AuthorizedDevice, ActivationCode, DownloadInvitation,
    AppRelease, SecurityAuditLog, MarketPrice
)
from app.services.device_auth_service import DeviceAuthService
from app.services.distribution_service import DistributionService
from app.services.app_update_service import AppUpdateService

router = APIRouter(tags=["Owner Management Portal"])

COOKIE_NAME = "bj_owner_session"

def _generate_session_token(username: str = "owner") -> str:
    timestamp = str(int(datetime.now(timezone.utc).timestamp()))
    payload = f"{username}:{timestamp}"
    sig = hmac.new(settings.JWT_SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return f"{payload}:{sig}"

def _is_owner_authenticated(request: Request) -> bool:
    # 1. Header or query secret
    secret = request.headers.get("X-Admin-Secret") or request.query_params.get("secret")
    if secret == settings.API_KEY_WRITE_SECRET:
        return True

    # 2. Signed session cookie
    token = request.cookies.get(COOKIE_NAME)
    if not token or ":" not in token:
        return False

    parts = token.split(":")
    if len(parts) != 3:
        return False

    user, ts_str, sig = parts
    payload = f"{user}:{ts_str}"
    expected_sig = hmac.new(settings.JWT_SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected_sig):
        return False

    try:
        ts = int(ts_str)
        # 12-hour session
        if datetime.now(timezone.utc).timestamp() - ts > 43200:
            return False
    except ValueError:
        return False

    return True

def _owner_layout(title: str, active_tab: str, content: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} | BJ JEWELLERS</title>
  <meta name="robots" content="noindex, nofollow">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">

  <!-- Favicons -->
  <link rel="icon" type="image/x-icon" href="/static/favicon.ico">
  <link rel="icon" type="image/svg+xml" href="/static/favicon.svg">
  <link rel="icon" type="image/png" sizes="16x16" href="/static/favicons/favicon-16x16.png">
  <link rel="icon" type="image/png" sizes="32x32" href="/static/favicons/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/static/favicons/favicon-48x48.png">
  <link rel="apple-touch-icon" sizes="180x180" href="/static/favicons/apple-touch-icon.png">
  <style>
    :root {{
      --bg-body: #070D19;
      --bg-sidebar: #0B1728;
      --bg-card: #101E30;
      --border-card: #1C2E46;
      --gold-primary: #FFD078;
      --gold-secondary: #C9A45C;
      --text-main: #F8FAFC;
      --text-muted: #94A3B8;
      --green: #22C55E;
      --red: #EF4444;
      --font-serif: 'Cinzel', serif;
      --font-sans: 'Inter', sans-serif;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: var(--bg-body);
      color: var(--text-main);
      font-family: var(--font-sans);
      display: flex;
      min-height: 100vh;
    }}

    /* Sidebar */
    aside {{
      width: 260px;
      background: var(--bg-sidebar);
      border-right: 1px solid var(--border-card);
      display: flex;
      flex-direction: column;
      flex-shrink: 0;
    }}
    .sidebar-brand {{
      padding: 24px 20px;
      border-bottom: 1px solid var(--border-card);
      display: flex;
      align-items: center;
      gap: 12px;
    }}
    .brand-icon {{
      width: 38px;
      height: 38px;
      background: linear-gradient(135deg, var(--gold-primary), var(--gold-secondary));
      clip-path: polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%);
      display: flex;
      align-items: center;
      justify-content: center;
      color: #070D19;
      font-family: var(--font-serif);
      font-weight: 800;
      font-size: 16px;
    }}
    .brand-text h2 {{
      font-family: var(--font-serif);
      font-size: 16px;
      color: var(--gold-primary);
      letter-spacing: 1px;
    }}
    .brand-text span {{
      font-size: 10px;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }}

    .sidebar-menu {{
      padding: 20px 12px;
      list-style: none;
      flex-grow: 1;
    }}
    .sidebar-menu li {{
      margin-bottom: 6px;
    }}
    .sidebar-menu a {{
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 10px 14px;
      border-radius: 8px;
      color: var(--text-muted);
      text-decoration: none;
      font-size: 13.5px;
      font-weight: 500;
      transition: all 0.2s;
    }}
    .sidebar-menu a:hover {{
      background: rgba(255, 208, 120, 0.08);
      color: var(--gold-primary);
    }}
    .sidebar-menu a.active {{
      background: rgba(255, 208, 120, 0.12);
      color: var(--gold-primary);
      font-weight: 700;
      border-left: 3px solid var(--gold-primary);
    }}

    .sidebar-footer {{
      padding: 16px 20px;
      border-top: 1px solid var(--border-card);
      font-size: 12px;
      color: var(--text-muted);
    }}
    .sidebar-footer a {{
      color: var(--red);
      text-decoration: none;
      font-weight: 600;
      display: inline-block;
      margin-top: 6px;
    }}

    /* Main Area */
    main {{
      flex-grow: 1;
      display: flex;
      flex-direction: column;
      overflow-y: auto;
    }}
    header {{
      height: 70px;
      border-bottom: 1px solid var(--border-card);
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 32px;
      background: #091322;
    }}
    .header-title {{
      font-size: 18px;
      font-weight: 700;
      color: var(--text-main);
    }}
    .header-badge {{
      display: flex;
      align-items: center;
      gap: 10px;
      background: rgba(34, 197, 94, 0.1);
      border: 1px solid rgba(34, 197, 94, 0.3);
      padding: 6px 14px;
      border-radius: 20px;
      font-size: 12px;
      color: var(--green);
      font-weight: 600;
    }}

    .content-body {{
      padding: 32px;
      max-width: 1200px;
    }}

    /* Dashboard UI Elements */
    .stats-row {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 18px;
      margin-bottom: 28px;
    }}
    .stat-card {{
      background: var(--bg-card);
      border: 1px solid var(--border-card);
      border-radius: 12px;
      padding: 20px;
    }}
    .stat-card .label {{
      font-size: 11.5px;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 0.5px;
      margin-bottom: 6px;
    }}
    .stat-card .value {{
      font-size: 28px;
      font-weight: 800;
      color: var(--gold-primary);
    }}

    .card {{
      background: var(--bg-card);
      border: 1px solid var(--border-card);
      border-radius: 12px;
      padding: 24px;
      margin-bottom: 24px;
    }}
    .card-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid var(--border-card);
      padding-bottom: 14px;
      margin-bottom: 18px;
    }}
    .card-title {{
      font-size: 16px;
      font-weight: 700;
      color: var(--gold-primary);
    }}

    /* Forms */
    .form-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
      margin-bottom: 24px;
    }}
    .form-group {{
      margin-bottom: 16px;
    }}
    label {{
      display: block;
      font-size: 12.5px;
      color: var(--text-muted);
      margin-bottom: 6px;
      font-weight: 500;
    }}
    input, select, textarea {{
      width: 100%;
      padding: 10px 14px;
      background: #070D19;
      border: 1px solid var(--border-card);
      border-radius: 8px;
      color: #FFF;
      font-size: 13.5px;
    }}
    input:focus, select:focus {{
      border-color: var(--gold-primary);
      outline: none;
    }}
    .btn-gold {{
      background: linear-gradient(135deg, var(--gold-primary), var(--gold-secondary));
      color: #070D19;
      font-weight: 700;
      font-size: 13px;
      padding: 10px 18px;
      border-radius: 6px;
      border: none;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 8px;
    }}
    .btn-gold:hover {{ opacity: 0.95; }}
    .btn-danger {{
      background: var(--red);
      color: white;
      border: none;
      padding: 6px 12px;
      font-size: 11.5px;
      border-radius: 4px;
      cursor: pointer;
      font-weight: 600;
    }}
    .btn-sm {{
      background: #1E2E48;
      color: var(--gold-primary);
      border: 1px solid var(--border-card);
      padding: 5px 12px;
      font-size: 12px;
      border-radius: 4px;
      cursor: pointer;
    }}

    /* Table */
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }}
    th {{
      background: #091322;
      color: var(--gold-primary);
      text-align: left;
      padding: 12px 14px;
      font-weight: 600;
      border-bottom: 2px solid var(--border-card);
    }}
    td {{
      padding: 12px 14px;
      border-bottom: 1px solid var(--border-card);
      vertical-align: middle;
    }}
    tr:hover {{ background: rgba(255, 255, 255, 0.02); }}
    .status-badge {{
      display: inline-block;
      padding: 3px 8px;
      border-radius: 12px;
      font-size: 11px;
      font-weight: 700;
    }}
  </style>
</head>
<body>

  <aside>
    <div class="sidebar-brand">
      <div class="brand-icon">BJ</div>
      <div class="brand-text">
        <h2>BJ JEWELLERS</h2>
        <span>Owner Portal</span>
      </div>
    </div>

    <ul class="sidebar-menu">
      <li><a href="/owner/dashboard" class="{'active' if active_tab == 'dashboard' else ''}">📊 Dashboard</a></li>
      <li><a href="/owner/devices" class="{'active' if active_tab == 'devices' else ''}">📱 Device Management</a></li>
      <li><a href="/owner/activation-codes" class="{'active' if active_tab == 'codes' else ''}">🔑 Activation Codes</a></li>
      <li><a href="/owner/releases" class="{'active' if active_tab == 'releases' else ''}">📦 Release Management</a></li>
      <li><a href="/owner/download-history" class="{'active' if active_tab == 'downloads' else ''}">📥 Download History</a></li>
      <li><a href="/owner/security-logs" class="{'active' if active_tab == 'logs' else ''}">🛡️ Security Audit Logs</a></li>
      <li><a href="/owner/settings" class="{'active' if active_tab == 'settings' else ''}">⚙️ Account Settings</a></li>
    </ul>

    <div class="sidebar-footer">
      <div>Enterprise: <strong>BALAMURUGAN JEWEL</strong></div>
      <a href="/owner/logout">Sign Out ➔</a>
    </div>
  </aside>

  <main>
    <header>
      <div class="header-title">{title}</div>
      <div class="header-badge">
        <span>● Protected Owner Session</span>
      </div>
    </header>

    <div class="content-body">
      {content}
    </div>
  </main>

</body>
</html>
"""

# Authentication Routes
@router.get("/owner/login", response_class=HTMLResponse)
@router.get("/admin/login", response_class=HTMLResponse)
async def owner_login_page(request: Request, error: str = Query("")):
    error_banner = f"""<div style="background:rgba(239,68,68,0.15); border:1px solid #EF4444; color:#EF4444; padding:10px 14px; border-radius:6px; font-size:13px; margin-bottom:16px;">
        {error}
    </div>""" if error else ""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Owner Login | BJ JEWELLERS</title>
  <meta name="robots" content="noindex, nofollow">
  <link rel="icon" type="image/x-icon" href="/static/favicon.ico">
  <link rel="icon" type="image/svg+xml" href="/static/favicon.svg">
  <link rel="icon" type="image/png" sizes="16x16" href="/static/favicons/favicon-16x16.png">
  <link rel="icon" type="image/png" sizes="32x32" href="/static/favicons/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/static/favicons/favicon-48x48.png">
  <link rel="apple-touch-icon" sizes="180x180" href="/static/favicons/apple-touch-icon.png">
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ background: #070D19; color: #F8FAFC; font-family: 'Inter', sans-serif; display: flex; align-items: center; justify-content: center; min-height: 100vh; padding: 20px; }}
    .login-card {{ background: #101E30; border: 1.5px solid #D4AF37; border-radius: 16px; padding: 40px; max-width: 420px; width: 100%; box-shadow: 0 20px 60px rgba(0,0,0,0.8); }}
    .brand-logo {{ text-align: center; margin-bottom: 24px; }}
    .diamond-badge {{ width: 52px; height: 52px; background: linear-gradient(135deg, #FFD078, #C9A45C); clip-path: polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%); display: flex; align-items: center; justify-content: center; margin: 0 auto 12px; }}
    .diamond-inner {{ width: 46px; height: 46px; background: #070D19; clip-path: polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%); display: flex; align-items: center; justify-content: center; font-family: 'Cinzel', serif; font-weight: 800; font-size: 20px; color: #FFD078; }}
    h1 {{ font-family: 'Cinzel', serif; font-size: 20px; color: #FFD078; letter-spacing: 1px; }}
    p.sub {{ font-size: 11.5px; color: #94A3B8; margin-top: 4px; }}
    input {{ width: 100%; padding: 12px 14px; background: #070D19; border: 1px solid #1C2E46; border-radius: 8px; color: #FFF; font-size: 14px; margin-bottom: 16px; }}
    input:focus {{ border-color: #FFD078; outline: none; }}
    button {{ width: 100%; padding: 12px; background: linear-gradient(135deg, #FFD078, #C9A45C); color: #070D19; font-weight: 700; border: none; border-radius: 8px; font-size: 14px; cursor: pointer; }}
  </style>
</head>
<body>
  <div class="login-card">
    <div class="brand-logo">
      <div class="diamond-badge"><div class="diamond-inner">BJ</div></div>
      <h1>BJ JEWELLERS</h1>
      <p class="sub">BALAMURUGAN JEWEL MANUFACTURERS • Owner Portal</p>
    </div>
    {error_banner}
    <form method="POST" action="/owner/login">
      <label style="font-size:12px; color:#94A3B8; margin-bottom:6px; display:block;">Owner Secret Key or Password</label>
      <input type="password" name="secret_key" placeholder="Enter owner administrative secret..." required autofocus>
      <button type="submit">Authenticate & Enter Portal</button>
    </form>
  </div>
</body>
</html>"""
    return HTMLResponse(content=html)

@router.post("/owner/login")
@router.post("/admin/login")
async def owner_login_action(response: Response, secret_key: str = Form(...), db: Session = Depends(get_db)):
    if secret_key.strip() == settings.API_KEY_WRITE_SECRET:
        token = _generate_session_token("owner")
        resp = RedirectResponse(url="/owner/dashboard", status_code=303)
        resp.set_cookie(
            key=COOKIE_NAME,
            value=token,
            max_age=43200,
            httponly=True,
            samesite="lax",
            secure=getattr(settings, "APP_ENV", "development") == "production",
        )
        return resp

    return RedirectResponse(url="/owner/login?error=Invalid+credentials.+Access+denied.", status_code=303)

@router.get("/owner/logout")
@router.get("/admin/logout")
async def owner_logout():
    resp = RedirectResponse(url="/owner/login", status_code=303)
    resp.delete_cookie(COOKIE_NAME)
    return resp

# Dashboard Route
@router.get("/owner/dashboard", response_class=HTMLResponse)
@router.get("/owner", response_class=HTMLResponse)
@router.get("/admin/portal", response_class=HTMLResponse)
async def owner_dashboard(request: Request, db: Session = Depends(get_db)):
    if not _is_owner_authenticated(request):
        return RedirectResponse(url="/owner/login", status_code=303)

    total_devices = db.query(AuthorizedDevice).count()
    active_devices = db.query(AuthorizedDevice).filter(AuthorizedDevice.status == "ACTIVE").count()
    revoked_devices = db.query(AuthorizedDevice).filter(AuthorizedDevice.status == "REVOKED").count()
    total_downloads = db.query(SecurityAuditLog).filter(SecurityAuditLog.event_type == "PUBLIC_APK_DOWNLOAD").count()
    quotes_count = db.query(MarketPrice).count()
    latest_release = db.query(AppRelease).order_by(desc(AppRelease.version_code)).first()
    rel_ver = f"{latest_release.version_name} (Build {latest_release.version_code})" if latest_release else "1.0.1 (Build 2)"

    recent_devices = db.query(AuthorizedDevice).order_by(desc(AuthorizedDevice.last_seen_at)).limit(5).all()
    device_rows = ""
    for d in recent_devices:
        color = "#22C55E" if d.status == "ACTIVE" else "#EF4444"
        device_rows += f"""<tr>
            <td><code>{d.device_id[:16]}...</code></td>
            <td><strong>{d.device_label or 'Unnamed Device'}</strong></td>
            <td><span class="status-badge" style="background:{color}22; color:{color};">{d.status}</span></td>
            <td>{d.last_seen_at.strftime('%Y-%m-%d %H:%M') if d.last_seen_at else '-'}</td>
        </tr>"""

    direct_apk_url = f"{request.base_url}download/apk"
    whatsapp_share_url = f"https://wa.me/?text=Download%20official%20BJ%20JEWELLERS%20Android%20Application%3A%20{direct_apk_url}"

    content = f"""
    <div class="stats-row">
      <div class="stat-card">
        <div class="label">Active Devices</div>
        <div class="value">{active_devices}</div>
      </div>
      <div class="stat-card">
        <div class="label">Total Registered</div>
        <div class="value">{total_devices}</div>
      </div>
      <div class="stat-card">
        <div class="label">Total APK Downloads</div>
        <div class="value">{total_downloads}</div>
      </div>
      <div class="stat-card">
        <div class="label">Published Release</div>
        <div class="value" style="font-size:20px; line-height:34px;">{rel_ver}</div>
      </div>
      <div class="stat-card">
        <div class="label">Market Quotes Synced</div>
        <div class="value">{quotes_count}</div>
      </div>
    </div>

    <div class="form-grid">
      <!-- Quick Code Generation -->
      <div class="card">
        <div class="card-title">🔑 Quick Issue Activation Code</div>
        <p style="font-size:13px; color:#94A3B8; margin:8px 0 16px;">Generate a single-use random activation code for an artisan or store tablet.</p>
        <form method="POST" action="/owner/codes/generate">
          <div class="form-group">
            <label>Device / Client Label</label>
            <input type="text" name="label" placeholder="e.g. Sales Desk Coimbatore" required>
          </div>
          <button type="submit" class="btn-gold" style="width:100%; justify-content:center;">Issue Single-Use Code</button>
        </form>
      </div>

      <!-- Direct Public APK Link Share -->
      <div class="card">
        <div class="card-title">📦 Direct Public APK Download Link</div>
        <p style="font-size:13px; color:#94A3B8; margin:8px 0 16px;">Direct public download URL for the latest production release ({rel_ver}).</p>
        <div style="background:#070D19; border:1px solid #1C2E46; padding:12px; border-radius:8px; font-family:monospace; font-size:13px; color:#FFD078; word-break:break-all; margin-bottom:14px;">
          {direct_apk_url}
        </div>
        <div style="display:flex; gap:10px;">
          <button class="btn-sm" style="flex:1; padding:10px;" onclick="navigator.clipboard.writeText('{direct_apk_url}'); alert('Copied APK download link!');">Copy APK Link</button>
          <a href="{whatsapp_share_url}" target="_blank" class="btn-sm" style="flex:1; padding:10px; color:#22C55E; text-align:center; text-decoration:none; display:inline-block;">Share WhatsApp</a>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <div class="card-title">📱 Recent Device Activity</div>
        <a href="/owner/devices" class="btn-sm">View All Devices →</a>
      </div>
      <table>
        <thead>
          <tr>
            <th>Installation ID</th>
            <th>Label</th>
            <th>Status</th>
            <th>Last Active</th>
          </tr>
        </thead>
        <tbody>
          {device_rows if device_rows else '<tr><td colspan="4" style="text-align:center; color:#94A3B8; padding:20px;">No registered devices recorded yet.</td></tr>'}
        </tbody>
      </table>
    </div>
    """
    return HTMLResponse(content=_owner_layout("Dashboard", "dashboard", content))

# Devices Page
@router.get("/owner/devices", response_class=HTMLResponse)
async def owner_devices_page(request: Request, db: Session = Depends(get_db)):
    if not _is_owner_authenticated(request):
        return RedirectResponse(url="/owner/login", status_code=303)

    devices = db.query(AuthorizedDevice).order_by(desc(AuthorizedDevice.last_seen_at)).all()
    rows = ""
    for d in devices:
        color = "#22C55E" if d.status == "ACTIVE" else "#EF4444"
        action_btn = f"""<form method="POST" action="/owner/devices/revoke" style="display:inline;">
            <input type="hidden" name="device_id" value="{d.device_id}">
            <button type="submit" class="btn-danger" onclick="return confirm('Revoke device {d.device_id}? It will be barred from live rates.');">Revoke</button>
        </form>""" if d.status == "ACTIVE" else f"""<form method="POST" action="/owner/devices/reactivate" style="display:inline;">
            <input type="hidden" name="device_id" value="{d.device_id}">
            <button type="submit" class="btn-sm" style="color:#22C55E; border-color:#22C55E;" onclick="return confirm('Reactivate device?');">Reactivate</button>
        </form>"""

        rows += f"""<tr>
            <td><code>{d.device_id}</code></td>
            <td><strong>{d.device_label or 'Unnamed'}</strong></td>
            <td><span class="status-badge" style="background:{color}22; color:{color};">{d.status}</span></td>
            <td>{d.app_version or '1.0.1'}</td>
            <td>{d.activated_at.strftime('%Y-%m-%d %H:%M') if d.activated_at else '-'}</td>
            <td>{d.last_seen_at.strftime('%Y-%m-%d %H:%M') if d.last_seen_at else '-'}</td>
            <td>{action_btn}</td>
        </tr>"""

    content = f"""
    <div class="card">
      <div class="card-header">
        <div class="card-title">Registered & Authorized Devices ({len(devices)})</div>
      </div>
      <table>
        <thead>
          <tr>
            <th>Hardware Installation ID</th>
            <th>Label</th>
            <th>Status</th>
            <th>Version</th>
            <th>Activated</th>
            <th>Last Seen</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          {rows if rows else '<tr><td colspan="7" style="text-align:center; color:#94A3B8; padding:24px;">No devices registered yet.</td></tr>'}
        </tbody>
      </table>
    </div>
    """
    return HTMLResponse(content=_owner_layout("Devices", "devices", content))

# Activation Codes Page
@router.get("/owner/activation-codes", response_class=HTMLResponse)
async def owner_codes_page(request: Request, db: Session = Depends(get_db)):
    if not _is_owner_authenticated(request):
        return RedirectResponse(url="/owner/login", status_code=303)

    codes = db.query(ActivationCode).order_by(desc(ActivationCode.created_at)).all()
    rows = ""
    for c in codes:
        status = "Used" if c.is_used else ("Expired" if c.expires_at and c.expires_at < datetime.now(timezone.utc) else "Valid")
        color = "#EF4444" if c.is_used else ("#F59E0B" if status == "Expired" else "#22C55E")
        rows += f"""<tr>
            <td><strong style="font-family:monospace; font-size:15px; color:#FFD078;">{c.code}</strong></td>
            <td>{c.device_label or '-'}</td>
            <td><span class="status-badge" style="background:{color}22; color:{color};">{status}</span></td>
            <td>{c.expires_at.strftime('%Y-%m-%d %H:%M') if c.expires_at else 'Never'}</td>
            <td><code>{c.used_by_device_id or '-'}</code></td>
            <td><button class="btn-sm" onclick="navigator.clipboard.writeText('{c.code}'); alert('Copied code {c.code}!');">Copy</button></td>
        </tr>"""

    content = f"""
    <div class="card" style="max-width:600px; margin-bottom:28px;">
      <div class="card-title">🔑 Generate New Activation Code</div>
      <form method="POST" action="/owner/codes/generate" style="margin-top:14px;">
        <div class="form-group">
          <label>Device Label</label>
          <input type="text" name="label" placeholder="e.g. Sukrawarpettai Manufacturing Unit 2" required>
        </div>
        <div class="form-group">
          <label>Validity (Hours)</label>
          <input type="number" name="hours" value="72" min="1" max="720">
        </div>
        <button type="submit" class="btn-gold">Create Single-Use Activation Code</button>
      </form>
    </div>

    <div class="card">
      <div class="card-header">
        <div class="card-title">Activation Code Records ({len(codes)})</div>
      </div>
      <table>
        <thead>
          <tr>
            <th>Activation Code</th>
            <th>Label</th>
            <th>Status</th>
            <th>Expires At</th>
            <th>Redeemed By Device</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          {rows if rows else '<tr><td colspan="6" style="text-align:center; color:#94A3B8; padding:24px;">No activation codes generated yet.</td></tr>'}
        </tbody>
      </table>
    </div>
    """
    return HTMLResponse(content=_owner_layout("Activation Codes", "codes", content))

# Download History Page
@router.get("/owner/download-history", response_class=HTMLResponse)
@router.get("/owner/downloads", response_class=HTMLResponse)
async def owner_download_history_page(request: Request, db: Session = Depends(get_db)):
    if not _is_owner_authenticated(request):
        return RedirectResponse(url="/owner/login", status_code=303)

    downloads = (
        db.query(SecurityAuditLog)
        .filter(SecurityAuditLog.event_type == "PUBLIC_APK_DOWNLOAD")
        .order_by(desc(SecurityAuditLog.created_at))
        .limit(100)
        .all()
    )
    total_dl = db.query(SecurityAuditLog).filter(SecurityAuditLog.event_type == "PUBLIC_APK_DOWNLOAD").count()

    rows = ""
    for dl in downloads:
        dt_str = dl.created_at.strftime("%Y-%m-%d %H:%M:%S") if dl.created_at else "-"
        ua = (dl.user_agent or "Unknown")[:60]
        rows += f"""<tr>
            <td>{dt_str}</td>
            <td><code>{dl.ip_address or 'Unknown'}</code></td>
            <td style="font-size:12px; color:#AAB5C4;">{ua}</td>
            <td><span class="status-badge" style="background:#22C55E22; color:#22C55E;">PUBLIC DOWNLOAD</span></td>
            <td style="font-size:12px; color:#AAB5C4;">{dl.details or 'Latest Release APK'}</td>
        </tr>"""

    content = f"""
    <div class="stats-row">
      <div class="stat-card">
        <div class="label">Total Public APK Downloads</div>
        <div class="value">{total_dl}</div>
      </div>
      <div class="stat-card">
        <div class="label">Public Download Endpoint</div>
        <div class="value" style="font-size:16px; color:#FFD078; font-family:monospace; margin-top:8px;">/download/apk</div>
      </div>
      <div class="stat-card">
        <div class="label">Distribution Model</div>
        <div class="value" style="font-size:14px; color:#22C55E; margin-top:8px;">Open Public Download</div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <div class="card-title">Recent Public APK Download Logs (Last 100)</div>
      </div>
      <table>
        <thead>
          <tr>
            <th>Timestamp</th>
            <th>Client IP</th>
            <th>Client User-Agent</th>
            <th>Type</th>
            <th>Release Details</th>
          </tr>
        </thead>
        <tbody>
          {rows if rows else '<tr><td colspan="5" style="text-align:center; color:#94A3B8; padding:24px;">No download records logged yet.</td></tr>'}
        </tbody>
      </table>
    </div>
    """
    return HTMLResponse(content=_owner_layout("Download History", "downloads", content))

@router.get("/owner/invitations")
async def owner_invitations_redirect():
    return RedirectResponse(url="/owner/download-history", status_code=301)

# APK Releases Page
@router.get("/owner/releases", response_class=HTMLResponse)
async def owner_releases_page(request: Request, db: Session = Depends(get_db)):
    if not _is_owner_authenticated(request):
        return RedirectResponse(url="/owner/login", status_code=303)

    releases = db.query(AppRelease).order_by(desc(AppRelease.version_code)).all()
    rows = ""
    for r in releases:
        size_mb = f"{r.apk_size_bytes / (1024*1024):.2f} MB"
        rows += f"""<tr>
            <td><strong>v{r.version_name}</strong> (Build {r.version_code})</td>
            <td>{size_mb}</td>
            <td><code style="font-size:11px;">{r.apk_sha256[:20]}...</code></td>
            <td>{'<span class="status-badge" style="background:#22C55E22; color:#22C55E;">ACTIVE</span>' if r.is_active else 'INACTIVE'}</td>
            <td>{r.release_date.strftime('%Y-%m-%d %H:%M') if r.release_date else '-'}</td>
            <td><a href="/download/apk" target="_blank" class="btn-sm" style="text-decoration:none;">Download</a></td>
        </tr>"""

    content = f"""
    <div class="card">
      <div class="card-header">
        <div class="card-title">Production APK Releases ({len(releases)})</div>
      </div>
      <table>
        <thead>
          <tr>
            <th>Version</th>
            <th>Size</th>
            <th>SHA-256 Checksum</th>
            <th>Status</th>
            <th>Released</th>
            <th>Artifact</th>
          </tr>
        </thead>
        <tbody>
          {rows if rows else '<tr><td colspan="6" style="text-align:center; color:#94A3B8; padding:24px;">No releases uploaded yet.</td></tr>'}
        </tbody>
      </table>
    </div>
    """
    return HTMLResponse(content=_owner_layout("Release Management", "releases", content))

# Security Logs Page
@router.get("/owner/security-logs", response_class=HTMLResponse)
async def owner_logs_page(request: Request, db: Session = Depends(get_db)):
    if not _is_owner_authenticated(request):
        return RedirectResponse(url="/owner/login", status_code=303)

    logs = db.query(SecurityAuditLog).order_by(desc(SecurityAuditLog.created_at)).limit(100).all()
    rows = ""
    for l in logs:
        rows += f"""<tr>
            <td>{l.created_at.strftime('%Y-%m-%d %H:%M:%S')}</td>
            <td><code>{l.event_type}</code></td>
            <td><code>{l.device_id or '-'}</code></td>
            <td>{l.ip_address or '-'}</td>
            <td style="font-size:12px; color:#94A3B8;">{l.details or '-'}</td>
        </tr>"""

    content = f"""
    <div class="card">
      <div class="card-header">
        <div class="card-title">Audit Log Entries ({len(logs)})</div>
      </div>
      <table>
        <thead>
          <tr>
            <th>Timestamp</th>
            <th>Event Type</th>
            <th>Device ID</th>
            <th>Client IP</th>
            <th>Details</th>
          </tr>
        </thead>
        <tbody>
          {rows if rows else '<tr><td colspan="5" style="text-align:center; color:#94A3B8; padding:24px;">No security logs recorded yet.</td></tr>'}
        </tbody>
      </table>
    </div>
    """
    return HTMLResponse(content=_owner_layout("Security Audit Logs", "logs", content))

# Owner Account Settings Page
@router.get("/owner/settings", response_class=HTMLResponse)
@router.get("/owner/account", response_class=HTMLResponse)
async def owner_account_settings_page(request: Request, db: Session = Depends(get_db)):
    if not _is_owner_authenticated(request):
        return RedirectResponse(url="/owner/login", status_code=303)

    content = f"""
    <div class="card" style="max-width:700px;">
      <div class="card-header">
        <div class="card-title">🏢 Enterprise Identity & Registration</div>
      </div>
      <table style="margin-top:12px;">
        <tr><td style="width:220px; color:#94A3B8;">Brand Name</td><td><strong style="color:#FFD078;">BJ JEWELLERS</strong></td></tr>
        <tr><td style="color:#94A3B8;">Registered Enterprise</td><td><strong>BALAMURUGAN JEWEL MANUFACTURERS</strong></td></tr>
        <tr><td style="color:#94A3B8;">Business Category</td><td>Gold Ornaments Manufacturers (Est. 2010)</td></tr>
        <tr><td style="color:#94A3B8;">MSME Udyam Registration</td><td><code>UDYAM-TN-03-0020333</code> (NIC 32111)</td></tr>
        <tr><td style="color:#94A3B8;">Registered Works Address</td><td>No. 519, Near Murugan Temple, Sukrawarpettai, Gandhi Park, Coimbatore, TN 641001</td></tr>
        <tr><td style="color:#94A3B8;">Direct Contacts</td><td>+91 9994911233 / +91 8825425541</td></tr>
        <tr><td style="color:#94A3B8;">Official Support WhatsApp</td><td>+91 8825425541</td></tr>
      </table>
    </div>

    <div class="card" style="max-width:700px;">
      <div class="card-header">
        <div class="card-title">🛡️ Security & Distribution Architecture</div>
      </div>
      <table style="margin-top:12px;">
        <tr><td style="width:220px; color:#94A3B8;">Distribution Model</td><td><span class="status-badge" style="background:#22C55E22; color:#22C55E;">PUBLIC APK + DEVICE-BOUND AUTHORIZATION</span></td></tr>
        <tr><td style="color:#94A3B8;">Device Authorization</td><td>Expiring, single-use, cryptographically random activation codes</td></tr>
        <tr><td style="color:#94A3B8;">App Update Security</td><td>RSA-2048 PKCS#1 v1.5 with SHA-256 digital signature manifest verification</td></tr>
        <tr><td style="color:#94A3B8;">Session Protocol</td><td>Signed HMAC-SHA256 HttpOnly cookie with 12-hour expiration</td></tr>
        <tr><td style="color:#94A3B8;">Security Headers</td><td>HSTS, nosniff, DENY frame options, strict referrer policy</td></tr>
      </table>
      <div style="margin-top:20px;">
        <a href="/owner/logout" class="btn-danger" style="text-decoration:none; padding:8px 16px; display:inline-block;">Terminate Active Session (Sign Out)</a>
      </div>
    </div>
    """
    return HTMLResponse(content=_owner_layout("Account Settings", "settings", content))

# Actions
@router.post("/owner/codes/generate")
@router.post("/admin/codes/generate")
async def generate_code_action(request: Request, label: str = Form(...), hours: int = Form(72), db: Session = Depends(get_db)):
    if not _is_owner_authenticated(request):
        raise HTTPException(status_code=403, detail="Unauthorized")
    DeviceAuthService.create_activation_code(db, label=label.strip(), hours_valid=hours)
    referer = request.headers.get("referer", "/owner/activation-codes")
    return RedirectResponse(url=referer, status_code=303)

@router.post("/owner/invitations/generate")
@router.post("/admin/invitations/generate")
async def generate_invitation_action(request: Request, recipient: str = Form(...), max_downloads: int = Form(5), db: Session = Depends(get_db)):
    if not _is_owner_authenticated(request):
        raise HTTPException(status_code=403, detail="Unauthorized")
    DistributionService.create_invitation(db, recipient_name=recipient.strip(), max_downloads=max_downloads, hours_valid=72)
    referer = request.headers.get("referer", "/owner/invitations")
    return RedirectResponse(url=referer, status_code=303)

@router.post("/owner/devices/revoke")
@router.post("/admin/devices/revoke")
async def revoke_device_action(request: Request, device_id: str = Form(...), db: Session = Depends(get_db)):
    if not _is_owner_authenticated(request):
        raise HTTPException(status_code=403, detail="Unauthorized")
    DeviceAuthService.revoke_device(db, device_id=device_id.strip(), reason="Revoked via Owner Portal")
    referer = request.headers.get("referer", "/owner/devices")
    return RedirectResponse(url=referer, status_code=303)

@router.post("/owner/devices/reactivate")
@router.post("/admin/devices/reactivate")
async def reactivate_device_action(request: Request, device_id: str = Form(...), db: Session = Depends(get_db)):
    if not _is_owner_authenticated(request):
        raise HTTPException(status_code=403, detail="Unauthorized")
    dev = db.query(AuthorizedDevice).filter(AuthorizedDevice.device_id == device_id.strip()).first()
    if dev:
        dev.status = "ACTIVE"
        db.commit()
    referer = request.headers.get("referer", "/owner/devices")
    return RedirectResponse(url=referer, status_code=303)
