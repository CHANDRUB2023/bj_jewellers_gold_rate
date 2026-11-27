import os
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Form, Query
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.config import settings
from app.db.session import get_db
from app.db.models import AuthorizedDevice, ActivationCode, DownloadInvitation, AppRelease, SecurityAuditLog, MarketPrice
from app.services.device_auth_service import DeviceAuthService
from app.services.distribution_service import DistributionService
from app.services.app_update_service import AppUpdateService

router = APIRouter(prefix="/admin", tags=["Owner Management Portal"])

def _check_admin_auth(request: Request) -> bool:
    # Accept header secret or query secret or cookie
    secret = request.headers.get("X-Admin-Secret") or request.query_params.get("secret") or request.cookies.get("bj_admin_auth")
    return secret == settings.API_KEY_WRITE_SECRET

@router.get("/portal", response_class=HTMLResponse)
async def owner_portal_ui(request: Request, db: Session = Depends(get_db)):
    auth_secret = request.query_params.get("secret", "")
    is_authenticated = _check_admin_auth(request)

    # Fetch stats
    total_devices = db.query(AuthorizedDevice).count()
    active_devices = db.query(AuthorizedDevice).filter(AuthorizedDevice.status == "ACTIVE").count()
    revoked_devices = db.query(AuthorizedDevice).filter(AuthorizedDevice.status == "REVOKED").count()
    total_invitations = db.query(DownloadInvitation).count()
    active_invitations = db.query(DownloadInvitation).filter(DownloadInvitation.is_revoked == False).count()
    recent_quotes_count = db.query(MarketPrice).count()

    devices = db.query(AuthorizedDevice).order_by(desc(AuthorizedDevice.last_seen_at)).limit(50).all()
    codes = db.query(ActivationCode).order_by(desc(ActivationCode.created_at)).limit(20).all()
    invitations = db.query(DownloadInvitation).order_by(desc(DownloadInvitation.created_at)).limit(20).all()
    audit_logs = db.query(SecurityAuditLog).order_by(desc(SecurityAuditLog.created_at)).limit(30).all()
    releases = db.query(AppRelease).order_by(desc(AppRelease.version_code)).limit(5).all()

    device_rows = ""
    for d in devices:
        status_color = "#10B981" if d.status == "ACTIVE" else "#EF4444"
        revoke_action = f"""<form method="POST" action="/admin/devices/revoke?secret={auth_secret}" style="display:inline;">
            <input type="hidden" name="device_id" value="{d.device_id}">
            <button type="submit" class="btn-danger" onclick="return confirm('Revoke device {d.device_id}?');">Revoke</button>
        </form>""" if d.status == "ACTIVE" else "<span style='color:#94A3B8;'>Revoked</span>"

        device_rows += f"""<tr>
            <td><code>{d.device_id[:16]}...</code></td>
            <td><strong>{d.device_label or 'Unnamed'}</strong></td>
            <td><span style="background:{status_color}22; color:{status_color}; padding:3px 8px; border-radius:12px; font-weight:bold; font-size:11px;">{d.status}</span></td>
            <td>{d.app_version or '1.0.0'}</td>
            <td>{d.activated_at.strftime('%Y-%m-%d %H:%M') if d.activated_at else '-'}</td>
            <td>{d.last_seen_at.strftime('%Y-%m-%d %H:%M') if d.last_seen_at else '-'}</td>
            <td>{revoke_action}</td>
        </tr>"""

    code_rows = ""
    for c in codes:
        status = "Used" if c.is_used else ("Expired" if c.expires_at and c.expires_at < datetime.now(timezone.utc) else "Valid")
        color = "#EF4444" if c.is_used else ("#F59E0B" if status == "Expired" else "#10B981")
        code_rows += f"""<tr>
            <td><strong style="font-family:monospace; font-size:14px; color:#FFD078;">{c.code}</strong></td>
            <td>{c.device_label or '-'}</td>
            <td><span style="color:{color}; font-weight:bold;">{status}</span></td>
            <td>{c.expires_at.strftime('%Y-%m-%d %H:%M') if c.expires_at else 'Never'}</td>
            <td>{c.used_by_device_id or '-'}</td>
        </tr>"""

    inv_rows = ""
    for inv in invitations:
        inv_url = f"{request.base_url}download?token={inv.token}"
        inv_rows += f"""<tr>
            <td><strong>{inv.recipient_name or 'General User'}</strong></td>
            <td><code>{inv.token[:12]}...</code></td>
            <td>{inv.download_count} / {inv.max_downloads}</td>
            <td>{inv.expires_at.strftime('%Y-%m-%d %H:%M') if inv.expires_at else 'Never'}</td>
            <td><button class="btn-sm" onclick="navigator.clipboard.writeText('{inv_url}'); alert('Copied invitation link to clipboard!');">Copy Link</button></td>
        </tr>"""

    log_rows = ""
    for l in audit_logs:
        log_rows += f"""<tr>
            <td>{l.created_at.strftime('%Y-%m-%d %H:%M:%S')}</td>
            <td><code>{l.event_type}</code></td>
            <td>{l.device_id or '-'}</td>
            <td>{l.ip_address or '-'}</td>
            <td style="font-size:12px; color:#CBD5E1;">{l.details or '-'}</td>
        </tr>"""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>BJ JEWELLERS — Owner Management Portal</title>
  <style>
    * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
    body {{ background: #070D19; color: #E2E8F0; margin: 0; padding: 24px; }}
    .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #D4AF37; padding-bottom: 16px; margin-bottom: 24px; }}
    .brand-title {{ font-size: 24px; font-weight: bold; color: #FFD078; letter-spacing: 1px; }}
    .brand-sub {{ font-size: 13px; color: #94A3B8; margin-top: 4px; }}
    .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-bottom: 24px; }}
    .stat-card {{ background: #0F1D38; border: 1px solid #1E293B; border-radius: 10px; padding: 18px; }}
    .stat-val {{ font-size: 26px; font-weight: bold; color: #FFD078; margin-top: 6px; }}
    .stat-lbl {{ font-size: 12px; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.5px; }}
    .actions-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 28px; }}
    .card {{ background: #0F1D38; border: 1px solid #1E293B; border-radius: 12px; padding: 20px; margin-bottom: 24px; }}
    h3 {{ color: #FFD078; margin-top: 0; border-bottom: 1px solid #1E293B; padding-bottom: 10px; font-size: 16px; }}
    input, button, select {{ padding: 10px 14px; border-radius: 6px; border: 1px solid #334155; font-size: 14px; }}
    input {{ background: #070D19; color: #FFFFFF; width: 100%; margin-bottom: 12px; }}
    .btn-gold {{ background: #D4AF37; color: #070D19; font-weight: bold; border: none; cursor: pointer; transition: 0.2s; }}
    .btn-gold:hover {{ background: #FFD078; }}
    .btn-danger {{ background: #EF4444; color: white; border: none; padding: 5px 10px; font-size: 12px; border-radius: 4px; cursor: pointer; }}
    .btn-sm {{ background: #1E293B; color: #FFD078; border: 1px solid #334155; padding: 4px 10px; font-size: 12px; cursor: pointer; border-radius: 4px; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 13px; }}
    th {{ background: #132247; color: #FFD078; text-align: left; padding: 10px; font-weight: 600; border-bottom: 2px solid #1E293B; }}
    td {{ padding: 10px; border-bottom: 1px solid #1E293B; vertical-align: middle; }}
    tr:hover {{ background: #13224744; }}
  </style>
</head>
<body>

  <div class="header">
    <div>
      <div class="brand-title">👑 BJ JEWELLERS — Owner Management Portal</div>
      <div class="brand-sub">BALAMURUGAN JEWEL MANUFACTURERS • Sukrawarpettai, Coimbatore (UDYAM-TN-03-0020333)</div>
    </div>
    <div>
      <a href="/docs" target="_blank" class="btn-sm" style="text-decoration:none; padding:8px 14px;">Swagger API Docs</a>
      <a href="/" class="btn-sm" style="text-decoration:none; padding:8px 14px; margin-left:8px;">Public Website</a>
    </div>
  </div>

  <div class="stats-grid">
    <div class="stat-card">
      <div class="stat-lbl">Active Devices</div>
      <div class="stat-val">{active_devices} <span style="font-size:14px; color:#10B981;">(Online)</span></div>
    </div>
    <div class="stat-card">
      <div class="stat-lbl">Revoked Devices</div>
      <div class="stat-val" style="color:#EF4444;">{revoked_devices}</div>
    </div>
    <div class="stat-card">
      <div class="stat-lbl">Active Invitations</div>
      <div class="stat-val">{active_invitations} <span style="font-size:13px; color:#94A3B8;">({total_invitations} total)</span></div>
    </div>
    <div class="stat-card">
      <div class="stat-lbl">Stored Market Quotes</div>
      <div class="stat-val">{recent_quotes_count}</div>
    </div>
  </div>

  <div class="actions-grid">
    <!-- Generate Activation Code -->
    <div class="card">
      <h3>🔑 Generate Device Activation Code</h3>
      <p style="font-size:13px; color:#94A3B8;">Create a cryptographically random single-use code to authorize an employee or retailer device.</p>
      <form method="POST" action="/admin/codes/generate?secret={auth_secret}">
        <input type="text" name="label" placeholder="Device Label (e.g. Sales Desk 1, Artisan Coimbatore)" required>
        <button type="submit" class="btn-gold" style="width:100%;">Generate Activation Code</button>
      </form>
    </div>

    <!-- Generate Download Invitation -->
    <div class="card">
      <h3>📥 Generate Private APK Download Link</h3>
      <p style="font-size:13px; color:#94A3B8;">Issue a secure, time-limited download URL with max download quota.</p>
      <form method="POST" action="/admin/invitations/generate?secret={auth_secret}">
        <input type="text" name="recipient" placeholder="Recipient Name (e.g. Coimbatore Branch Manager)" required>
        <button type="submit" class="btn-gold" style="width:100%;">Create Download Invitation</button>
      </form>
    </div>
  </div>

  <!-- Authorized Devices Table -->
  <div class="card">
    <h3>📱 Authorized Devices ({len(devices)})</h3>
    <table>
      <thead>
        <tr>
          <th>Device ID</th>
          <th>Label</th>
          <th>Status</th>
          <th>App Version</th>
          <th>Activated Date</th>
          <th>Last Seen</th>
          <th>Actions</th>
        </tr>
      </thead>
      <tbody>
        {device_rows if device_rows else '<tr><td colspan="7" style="text-align:center; color:#94A3B8; padding:20px;">No registered devices yet. Generate an activation code above.</td></tr>'}
      </tbody>
    </table>
  </div>

  <!-- Recent Activation Codes -->
  <div class="card">
    <h3>🎫 Recent Activation Codes ({len(codes)})</h3>
    <table>
      <thead>
        <tr>
          <th>Code</th>
          <th>Assigned Label</th>
          <th>Status</th>
          <th>Expires At</th>
          <th>Redeemed By Device</th>
        </tr>
      </thead>
      <tbody>
        {code_rows if code_rows else '<tr><td colspan="5" style="text-align:center; color:#94A3B8; padding:20px;">No activation codes generated yet.</td></tr>'}
      </tbody>
    </table>
  </div>

  <!-- Download Invitations -->
  <div class="card">
    <h3>🔗 Private Download Invitations ({len(invitations)})</h3>
    <table>
      <thead>
        <tr>
          <th>Recipient</th>
          <th>Token</th>
          <th>Downloads</th>
          <th>Expires</th>
          <th>Actions</th>
        </tr>
      </thead>
      <tbody>
        {inv_rows if inv_rows else '<tr><td colspan="5" style="text-align:center; color:#94A3B8; padding:20px;">No download invitations generated yet.</td></tr>'}
      </tbody>
    </table>
  </div>

  <!-- Security Audit Logs -->
  <div class="card">
    <h3>🛡️ Security Audit Logs</h3>
    <table>
      <thead>
        <tr>
          <th>Timestamp</th>
          <th>Event</th>
          <th>Device ID</th>
          <th>IP Address</th>
          <th>Details</th>
        </tr>
      </thead>
      <tbody>
        {log_rows if log_rows else '<tr><td colspan="5" style="text-align:center; color:#94A3B8; padding:20px;">No security events recorded yet.</td></tr>'}
      </tbody>
    </table>
  </div>

</body>
</html>
"""
    return HTMLResponse(content=html)

@router.post("/codes/generate")
async def generate_code_action(label: str = Form(...), secret: str = Query(""), db: Session = Depends(get_db)):
    DeviceAuthService.create_activation_code(db, label=label.strip(), hours_valid=72)
    return RedirectResponse(url=f"/admin/portal?secret={secret}", status_code=303)

@router.post("/invitations/generate")
async def generate_invitation_action(recipient: str = Form(...), secret: str = Query(""), db: Session = Depends(get_db)):
    DistributionService.create_invitation(db, recipient_name=recipient.strip(), max_downloads=5, hours_valid=72)
    return RedirectResponse(url=f"/admin/portal?secret={secret}", status_code=303)

@router.post("/devices/revoke")
async def revoke_device_action(device_id: str = Form(...), secret: str = Query(""), db: Session = Depends(get_db)):
    DeviceAuthService.revoke_device(db, device_id=device_id.strip(), reason="Revoked via Owner Portal")
    return RedirectResponse(url=f"/admin/portal?secret={secret}", status_code=303)
