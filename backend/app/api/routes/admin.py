import os
from decimal import Decimal
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.local_market_service import LocalMarketService

security = HTTPBasic()
local_market_service = LocalMarketService()

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "bj_admin_2024")

def authenticate_admin(credentials: HTTPBasicCredentials = Depends(security)):
    if credentials.username != ADMIN_USERNAME or credentials.password != ADMIN_PASSWORD:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

router = APIRouter(prefix="/admin", tags=["Admin Portal"])

@router.get("", response_class=HTMLResponse)
@router.get("/local-rates", response_class=HTMLResponse)
async def get_admin_dashboard(
    username: str = Depends(authenticate_admin),
    db: Session = Depends(get_db),
    msg: str = "",
):
    cbe = local_market_service.get_latest_coimbatore_rates(db)
    dealers = local_market_service.get_latest_local_rates(db)
    audits = local_market_service.get_audit_logs(db, limit=20)

    alert_banner = f'<div class="alert alert-success">{msg}</div>' if msg else ""

    dealer_rows_html = ""
    for d in dealers:
        badge_cls = "badge-auto" if d.source_type == "AUTOMATIC" else "badge-manual"
        dealer_rows_html += f"""
        <tr>
            <td><strong>{d.product_name}</strong><br><small style="color:#8899a6">{d.city} • {d.dealer_name}</small></td>
            <td>₹ {d.buy_rate:,.2f}</td>
            <td style="color:#D4AF37; font-weight:bold;">₹ {d.sell_rate:,.2f}</td>
            <td>{d.high or '-'} / {d.low or '-'}</td>
            <td>{d.unit} ({d.delivery_terms})</td>
            <td><span class="{badge_cls}">{d.source_type}</span><br><small>{d.operator}</small></td>
        </tr>
        """

    audit_rows_html = ""
    for a in audits:
        badge_cls = "badge-auto" if a.source_type == "AUTOMATIC" else "badge-manual"
        audit_rows_html += f"""
        <tr>
            <td><small>{a.created_at.strftime('%Y-%m-%d %I:%M:%S %p')}</small></td>
            <td><strong>{a.product_name}</strong></td>
            <td>{f'₹ {a.old_value:,.2f}' if a.old_value else '-'}</td>
            <td style="color:#2ecc71; font-weight:bold;">₹ {a.new_value:,.2f}</td>
            <td><span class="{badge_cls}">{a.source_type}</span></td>
            <td>{a.operator}</td>
            <td><small>{a.notes or '-'}</small></td>
        </tr>
        """

    cbe_g22 = f"{cbe.gold_22k_per_gram:,.2f}" if cbe else "11,600.00"
    cbe_g8g = f"{cbe.gold_22k_per_8g:,.2f}" if cbe else "92,800.00"
    cbe_g18 = f"{cbe.gold_18k_per_gram:,.2f}" if cbe else "9,495.00"
    cbe_coin = f"{cbe.gold_22k_coin_per_gram:,.2f}" if cbe else "11,900.00"
    cbe_ret = f"{cbe.gold_22k_return_per_gram:,.2f}" if cbe else "10,556.00"
    cbe_silv = f"{cbe.silver_per_gram:,.2f}" if cbe else "175.00"
    cbe_time = cbe.source_timestamp if cbe else "Pending sync"
    cbe_src_type = cbe.source_type if cbe else "AUTOMATIC"
    cbe_badge = "badge-auto" if cbe_src_type == "AUTOMATIC" else "badge-manual"

    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>BJ JEWELLERS — Local Bullion Administration Portal</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background-color: #0A1128; color: #E0E6ED; margin: 0; padding: 20px; }}
            .container {{ max-width: 1200px; margin: 0 auto; }}
            header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #D4AF37; padding-bottom: 15px; margin-bottom: 25px; }}
            h1 {{ color: #D4AF37; margin: 0; font-size: 24px; }}
            h2 {{ color: #F3E5AB; font-size: 18px; margin-top: 0; }}
            .card {{ background-color: #101C3D; border: 1px solid #1E2D5A; border-radius: 8px; padding: 20px; margin-bottom: 25px; }}
            .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 20px; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 14px; }}
            th, td {{ padding: 10px 12px; text-align: left; border-bottom: 1px solid #1E2D5A; }}
            th {{ background-color: #0A1128; color: #8899a6; text-transform: uppercase; font-size: 11px; letter-spacing: 0.5px; }}
            .badge-auto {{ background: #1B4D3E; color: #2ecc71; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold; }}
            .badge-manual {{ background: #4D3800; color: #F3E5AB; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold; }}
            .btn {{ background-color: #D4AF37; color: #0A1128; border: none; padding: 10px 18px; border-radius: 5px; font-weight: bold; cursor: pointer; text-decoration: none; display: inline-block; }}
            .btn-secondary {{ background-color: #1E2D5A; color: #E0E6ED; }}
            .btn:hover {{ opacity: 0.9; }}
            input, select {{ background: #0A1128; border: 1px solid #1E2D5A; color: #fff; padding: 8px 12px; border-radius: 4px; width: 100%; box-sizing: border-box; margin-bottom: 12px; }}
            label {{ font-size: 12px; color: #8899a6; display: block; margin-bottom: 4px; font-weight: bold; }}
            .alert {{ padding: 12px 18px; border-radius: 6px; margin-bottom: 20px; font-weight: bold; }}
            .alert-success {{ background: #1B4D3E; color: #2ecc71; border: 1px solid #2ecc71; }}
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <div>
                    <h1>BJ JEWELLERS — COIMBATORE</h1>
                    <small style="color: #8899a6;">Local Gold & Silver Rate Operations • Admin Portal (Operator: {username})</small>
                </div>
                <div>
                    <form action="/admin/sync-live" method="post" style="display:inline;">
                        <button type="submit" class="btn">⚡ Sync CJA & SLN Live Feeds Now</button>
                    </form>
                </div>
            </header>

            {alert_banner}

            <!-- SECTION 1: COIMBATORE JEWELLERS ASSOCIATION (CJA) RATES -->
            <div class="card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <h2>Coimbatore Jewellers Association (CJA) Official Rates</h2>
                    <div><span class="{cbe_badge}">{cbe_src_type}</span> <small style="margin-left:8px; color:#8899a6;">Source Time: {cbe_time}</small></div>
                </div>
                <div class="grid" style="grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); margin: 15px 0;">
                    <div style="background:#0A1128; padding:12px; border-radius:6px; border-left:3px solid #D4AF37;">
                        <label>Gold 22K (per gram)</label>
                        <div style="font-size:18px; font-weight:bold; color:#D4AF37;">₹ {cbe_g22}</div>
                    </div>
                    <div style="background:#0A1128; padding:12px; border-radius:6px; border-left:3px solid #D4AF37;">
                        <label>Gold 22K (8g Sovereign)</label>
                        <div style="font-size:18px; font-weight:bold; color:#D4AF37;">₹ {cbe_g8g}</div>
                    </div>
                    <div style="background:#0A1128; padding:12px; border-radius:6px; border-left:3px solid #D4AF37;">
                        <label>22K Coin Rate</label>
                        <div style="font-size:18px; font-weight:bold; color:#E0E6ED;">₹ {cbe_coin}</div>
                    </div>
                    <div style="background:#0A1128; padding:12px; border-radius:6px; border-left:3px solid #D4AF37;">
                        <label>Gold 18K (per gram)</label>
                        <div style="font-size:18px; font-weight:bold; color:#E0E6ED;">₹ {cbe_g18}</div>
                    </div>
                    <div style="background:#0A1128; padding:12px; border-radius:6px; border-left:3px solid #D4AF37;">
                        <label>22K Return Rate</label>
                        <div style="font-size:18px; font-weight:bold; color:#E0E6ED;">₹ {cbe_ret}</div>
                    </div>
                    <div style="background:#0A1128; padding:12px; border-radius:6px; border-left:3px solid #8899a6;">
                        <label>Silver (per gram)</label>
                        <div style="font-size:18px; font-weight:bold; color:#8899a6;">₹ {cbe_silv}</div>
                    </div>
                </div>

                <!-- Manual Override Form for Coimbatore CJA -->
                <details style="margin-top: 15px; background: #0A1128; padding: 15px; border-radius: 6px;">
                    <summary style="cursor: pointer; color: #D4AF37; font-weight: bold;">✏️ Manual Fallback: Override Coimbatore Association Rates</summary>
                    <form action="/admin/coimbatore/update" method="post" style="margin-top: 15px;">
                        <div class="grid">
                            <div>
                                <label>Gold 22K Rate (per gram in ₹)</label>
                                <input type="number" step="0.01" name="g22" value="{cbe.gold_22k_per_gram if cbe else 11600.00}" required>
                            </div>
                            <div>
                                <label>Gold 18K Rate (per gram in ₹)</label>
                                <input type="number" step="0.01" name="g18" value="{cbe.gold_18k_per_gram if cbe else 9495.00}" required>
                            </div>
                            <div>
                                <label>22K Coin Rate (per gram in ₹)</label>
                                <input type="number" step="0.01" name="g_coin" value="{cbe.gold_22k_coin_per_gram if cbe else 11900.00}" required>
                            </div>
                            <div>
                                <label>22K Return Rate (per gram in ₹)</label>
                                <input type="number" step="0.01" name="g_return" value="{cbe.gold_22k_return_per_gram if cbe else 10556.00}" required>
                            </div>
                            <div>
                                <label>Silver Rate (per gram in ₹)</label>
                                <input type="number" step="0.01" name="silver" value="{cbe.silver_per_gram if cbe else 175.00}" required>
                            </div>
                            <div>
                                <label>Notes / Reason for Override</label>
                                <input type="text" name="notes" placeholder="e.g. CJA evening circular rate update" value="Admin manual rate verification">
                            </div>
                        </div>
                        <button type="submit" class="btn" style="margin-top:10px;">💾 Commit Verified Coimbatore Rates & Broadcast</button>
                    </form>
                </details>
            </div>

            <!-- SECTION 2: PHYSICAL BULLION DEALER RATES -->
            <div class="card">
                <h2>Physical Bullion Dealer Quotes (Coimbatore & Chennai)</h2>
                <table>
                    <thead>
                        <tr>
                            <th>Product / Hub</th>
                            <th>Buy Rate</th>
                            <th>Sell Rate</th>
                            <th>High / Low</th>
                            <th>Unit & Terms</th>
                            <th>Source & Operator</th>
                        </tr>
                    </thead>
                    <tbody>
                        {dealer_rows_html}
                    </tbody>
                </table>

                <!-- Manual Override Form for Local Dealer -->
                <details style="margin-top: 15px; background: #0A1128; padding: 15px; border-radius: 6px;">
                    <summary style="cursor: pointer; color: #D4AF37; font-weight: bold;">✏️ Manual Fallback: Add / Override Physical Dealer Quote</summary>
                    <form action="/admin/local-dealer/update" method="post" style="margin-top: 15px;">
                        <div class="grid">
                            <div>
                                <label>City Hub</label>
                                <select name="city">
                                    <option value="Coimbatore">Coimbatore</option>
                                    <option value="Chennai">Chennai</option>
                                    <option value="Madurai">Madurai</option>
                                    <option value="Salem">Salem</option>
                                </select>
                            </div>
                            <div>
                                <label>Product Name</label>
                                <input type="text" name="product_name" placeholder="e.g. Gold Coimbatore 9999" required>
                            </div>
                            <div>
                                <label>Buy Rate (₹)</label>
                                <input type="number" step="0.01" name="buy_rate" required>
                            </div>
                            <div>
                                <label>Sell Rate (₹)</label>
                                <input type="number" step="0.01" name="sell_rate" required>
                            </div>
                            <div>
                                <label>Unit</label>
                                <select name="unit">
                                    <option value="1g">1g</option>
                                    <option value="10g">10g</option>
                                    <option value="1kg">1kg</option>
                                </select>
                            </div>
                            <div>
                                <label>Delivery Terms</label>
                                <input type="text" name="delivery_terms" value="T+1">
                            </div>
                        </div>
                        <input type="text" name="notes" placeholder="Notes e.g. Phone confirmed with SLN Coimbatore desk" value="Admin confirmed physical quote">
                        <button type="submit" class="btn" style="margin-top:10px;">💾 Commit Dealer Quote & Broadcast</button>
                    </form>
                </details>
            </div>

            <!-- SECTION 3: AUDIT & UPDATE HISTORY -->
            <div class="card">
                <h2>Rate Change Audit History Log</h2>
                <table>
                    <thead>
                        <tr>
                            <th>Timestamp</th>
                            <th>Product</th>
                            <th>Old Price</th>
                            <th>New Price</th>
                            <th>Type</th>
                            <th>Operator</th>
                            <th>Notes</th>
                        </tr>
                    </thead>
                    <tbody>
                        {audit_rows_html}
                    </tbody>
                </table>
            </div>
        </div>
    </body>
    </html>
    """
    return html

@router.post("/coimbatore/update")
async def update_coimbatore_rates_manual(
    g22: Decimal = Form(...),
    g18: Decimal = Form(...),
    g_coin: Decimal = Form(...),
    g_return: Decimal = Form(...),
    silver: Decimal = Form(...),
    notes: str = Form("Manual admin override"),
    username: str = Depends(authenticate_admin),
    db: Session = Depends(get_db),
):
    row = local_market_service.manual_override_coimbatore(
        db=db,
        g22=g22,
        g18=g18,
        g_coin=g_coin,
        g_return=g_return,
        silver=silver,
        operator=username,
        notes=notes,
    )
    # Broadcast to websocket
    await local_market_service._broadcast_coimbatore_rates(row)
    return RedirectResponse(url="/admin/local-rates?msg=Successfully+updated+Coimbatore+Association+rates+and+broadcasted+to+app!", status_code=status.HTTP_303_SEE_OTHER)

@router.post("/local-dealer/update")
async def update_local_dealer_manual(
    city: str = Form(...),
    product_name: str = Form(...),
    buy_rate: Decimal = Form(...),
    sell_rate: Decimal = Form(...),
    unit: str = Form("10g"),
    delivery_terms: str = Form("T+1"),
    notes: str = Form("Manual dealer update"),
    username: str = Depends(authenticate_admin),
    db: Session = Depends(get_db),
):
    row = local_market_service.manual_override_local_dealer(
        db=db,
        city=city,
        product_name=product_name,
        buy_rate=buy_rate,
        sell_rate=sell_rate,
        unit=unit,
        delivery_terms=delivery_terms,
        operator=username,
        notes=notes,
    )
    await local_market_service._broadcast_physical_rates([row])
    return RedirectResponse(url="/admin/local-rates?msg=Successfully+updated+physical+dealer+quote+and+broadcasted!", status_code=status.HTTP_303_SEE_OTHER)

@router.post("/sync-live")
async def trigger_live_sync(
    username: str = Depends(authenticate_admin),
    db: Session = Depends(get_db),
):
    await local_market_service.collect_and_store_coimbatore_rates(db, operator=username)
    await local_market_service.collect_and_store_sln_physical_rates(db, operator=username)
    return RedirectResponse(url="/admin/local-rates?msg=Synced+live+from+Coimbatore+Jewellers+Association+and+SLN+Bullion!", status_code=status.HTTP_303_SEE_OTHER)
