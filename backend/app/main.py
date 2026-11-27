import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logging import setup_logging, logger
from app.db.session import init_db
from app.jobs.market_collector import start_collector, shutdown_collector, collect_market_data

# Import API routes
from app.api.routes import health, markets, candles, ibja, local_rates, alerts, purchases, ws, selling_rates, admin, ai_outlook

@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info(f"Starting {settings.APP_NAME} in [{settings.APP_ENV}] mode...")

    # 1. Initialize DB tables
    init_db()

    # 2. Trigger initial market data fetch in background
    asyncio.create_task(collect_market_data())

    # 3. Start background market collector scheduler
    start_collector()

    yield

    # Clean shutdown
    shutdown_collector()
    logger.info("Application shutdown complete.")

app = FastAPI(
    title=settings.APP_NAME,
    description="Production-grade financial market data backend for BJ JEWELLERS Android Application.",
    version="1.0.0",
    lifespan=lifespan,
)

from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.exceptions import RequestValidationError

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
        if getattr(settings, "APP_ENV", "development") == "production":
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response

# Security Headers & CORS setup
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled error processing {request.method} {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred. Please contact BJ JEWELLERS administration."}
    )

# Register routes
app.include_router(health.router)
app.include_router(markets.router)
app.include_router(candles.router)
app.include_router(ibja.router)
app.include_router(local_rates.router)
app.include_router(alerts.router)
app.include_router(purchases.router)
app.include_router(ws.router)
app.include_router(selling_rates.router)
app.include_router(admin.router)
app.include_router(ai_outlook.router)

from fastapi.responses import HTMLResponse

@app.get("/", response_class=HTMLResponse)
async def root_index():
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>BJ JEWELLERS — Market Backend</title>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #0A1128; color: #E2E8F0; margin: 0; padding: 40px 20px; display: flex; justify-content: center; }
    .card { background: #132247; border: 1px solid #D4AF37; border-radius: 12px; max-width: 650px; width: 100%; padding: 30px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); }
    h1 { color: #D4AF37; margin-top: 0; font-size: 24px; letter-spacing: 1px; }
    .status-badge { display: inline-block; background: #10B981; color: white; padding: 4px 12px; border-radius: 20px; font-weight: bold; font-size: 13px; margin-bottom: 20px; }
    p { line-height: 1.6; color: #94A3B8; font-size: 14px; }
    .links-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 25px; }
    .btn { display: block; text-align: center; background: #1C2D5A; color: #D4AF37; border: 1px solid #334155; padding: 12px 16px; border-radius: 8px; text-decoration: none; font-weight: 600; font-size: 13px; transition: all 0.2s; }
    .btn:hover { background: #D4AF37; color: #0A1128; }
    .btn.primary { background: #D4AF37; color: #0A1128; border-color: #D4AF37; grid-column: span 2; font-size: 15px; }
    .btn.primary:hover { background: #F3E5AB; }
    .footer { margin-top: 25px; font-size: 12px; color: #64748B; border-top: 1px solid #1E293B; padding-top: 15px; }
  </style>
</head>
<body>
  <div class="card">
    <h1>👑 BJ JEWELLERS</h1>
    <div class="status-badge">● SERVER ONLINE & CONNECTED</div>
    <p>Gold Ornaments Manufacturers, Coimbatore — Live Bullion Financial Backend.</p>
    <p><strong>Database:</strong> PostgreSQL (<code>bj_jewellers</code>) connected.<br>
       <strong>Collector:</strong> Automatic cycles polling GoldAPI.io, Metals.dev (MCX/IBJA), Coimbatore CJA & SLN Bullion every 5 minutes.</p>

    <div class="links-grid">
      <a href="/admin/local-rates" class="btn primary">🔐 Open Admin Rate Management Portal</a>
      <a href="/docs" class="btn">📘 Interactive Swagger API Docs</a>
      <a href="/api/v1/markets/latest" class="btn">📊 Latest Live Market Rates (JSON)</a>
      <a href="/api/v1/markets/coimbatore" class="btn">📍 Coimbatore CJA Rates (JSON)</a>
      <a href="/health" class="btn">❤️ System Health Check</a>
    </div>

    <div class="footer">
      Admin Credentials: Username: <code>admin</code> | Password: <code>bj_admin_2024</code><br>
      Host: <code>http://localhost:8000</code> or <code>http://127.0.0.1:8000</code>
    </div>
  </div>
</body>
</html>"""


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=False,
    )
