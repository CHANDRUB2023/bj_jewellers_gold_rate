import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logging import setup_logging, logger
from app.db.session import init_db
from app.jobs.market_collector import start_collector, shutdown_collector, collect_market_data

# Import API routes
from app.api.routes import (
    health, markets, candles, ibja, local_rates, alerts,
    purchases, ws, selling_rates, admin, ai_outlook,
    device_auth, app_updates, distribution, owner_portal, public_site
)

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
        path = request.url.path
        if path.startswith("/owner") or path.startswith("/admin") or path.startswith("/api"):
            response.headers["X-Robots-Tag"] = "noindex, nofollow, noarchive"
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

from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.responses import FileResponse, Response, PlainTextResponse

ERROR_DESCRIPTIONS = {
    400: ("Invalid Request", "The server could not understand the request due to invalid parameters."),
    403: ("Access Denied", "You do not have permission to access the requested resource or administration panel."),
    404: ("Page Not Found", "The requested page or endpoint could not be found on the BJ JEWELLERS server."),
    429: ("Too Many Requests", "Rate limit exceeded. Please wait a moment before sending additional requests."),
    500: ("Internal Server Error", "An internal error occurred while processing your request. Please try again shortly."),
    503: ("Service Temporarily Unavailable", "The market data service is momentarily undergoing maintenance. Please retry in a few moments."),
}

def render_branded_error_html(status_code: int, title: str, message: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{status_code} — {title} | BJ JEWELLERS</title>
  <link rel="icon" type="image/x-icon" href="/static/favicon.ico">
  <link rel="icon" type="image/svg+xml" href="/static/favicon.svg">
  <link rel="icon" type="image/png" sizes="16x16" href="/static/favicons/favicon-16x16.png">
  <link rel="icon" type="image/png" sizes="32x32" href="/static/favicons/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/static/favicons/favicon-48x48.png">
  <link rel="apple-touch-icon" sizes="180x180" href="/static/favicons/apple-touch-icon.png">
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ background: #0B1728; color: #F8FAFC; font-family: 'Inter', sans-serif; display: flex; align-items: center; justify-content: center; min-height: 100vh; padding: 24px; text-align: center; }}
    .err-card {{ background: #14243B; border: 1.5px solid #D4AF37; border-radius: 16px; padding: 48px 32px; max-width: 520px; width: 100%; box-shadow: 0 20px 60px rgba(0,0,0,0.8); }}
    .code {{ font-family: 'Cinzel', serif; font-size: 56px; font-weight: 800; color: #FFD078; letter-spacing: 2px; margin-bottom: 8px; }}
    h1 {{ font-family: 'Cinzel', serif; font-size: 20px; color: #F8FAFC; margin-bottom: 14px; }}
    p {{ font-size: 14px; color: #AAB5C4; line-height: 1.6; margin-bottom: 28px; }}
    .btn-home {{ display: inline-block; background: linear-gradient(135deg, #FFD078, #C9A45C); color: #0B1728; font-weight: 700; font-size: 14px; padding: 12px 28px; border-radius: 8px; text-decoration: none; transition: opacity 0.2s; }}
    .btn-home:hover {{ opacity: 0.9; }}
    .footer-brand {{ margin-top: 28px; font-size: 11px; color: #64748B; text-transform: uppercase; letter-spacing: 1px; }}
  </style>
</head>
<body>
  <div class="err-card">
    <div class="code">{status_code}</div>
    <h1>{title}</h1>
    <p>{message}</p>
    <a href="/" class="btn-home">← Return to Homepage</a>
    <div class="footer-brand">BJ JEWELLERS • BALAMURUGAN JEWEL MANUFACTURERS</div>
  </div>
</body>
</html>"""

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    accept = request.headers.get("accept", "")
    if "text/html" in accept and not request.url.path.startswith("/api/"):
        title, def_msg = ERROR_DESCRIPTIONS.get(exc.status_code, (f"Error {exc.status_code}", "An error occurred."))
        msg = str(exc.detail) if exc.detail and exc.detail != title else def_msg
        return HTMLResponse(
            status_code=exc.status_code,
            content=render_branded_error_html(exc.status_code, title, msg)
        )
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error processing {request.method} {request.url.path}: {exc}", exc_info=True)
    accept = request.headers.get("accept", "")
    if "text/html" in accept and not request.url.path.startswith("/api/"):
        return HTMLResponse(
            status_code=500,
            content=render_branded_error_html(500, "Internal Server Error", "An internal error occurred. Please contact BJ JEWELLERS administration.")
        )
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred. Please contact BJ JEWELLERS administration."}
    )

# Mount static directory for public website screenshots, icons, and assets
from fastapi.staticfiles import StaticFiles
import os

static_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Root Favicon, Icons, Robots, and Sitemap Endpoints
@app.get("/favicon.ico", include_in_schema=False)
async def favicon_ico():
    ico_path = os.path.join(static_dir, "favicon.ico")
    if os.path.exists(ico_path):
        return FileResponse(ico_path, media_type="image/x-icon")
    return Response(status_code=404)

@app.get("/favicon.svg", include_in_schema=False)
async def favicon_svg():
    svg_path = os.path.join(static_dir, "favicon.svg")
    if os.path.exists(svg_path):
        return FileResponse(svg_path, media_type="image/svg+xml")
    return Response(status_code=404)

@app.get("/apple-touch-icon.png", include_in_schema=False)
@app.get("/apple-touch-icon-precomposed.png", include_in_schema=False)
async def apple_touch_icon():
    path = os.path.join(static_dir, "favicons", "apple-touch-icon.png")
    if os.path.exists(path):
        return FileResponse(path, media_type="image/png")
    return Response(status_code=404)

@app.get("/robots.txt", include_in_schema=False)
async def robots_txt():
    content = """User-agent: *
Allow: /
Allow: /features
Allow: /download
Allow: /installation-guide
Allow: /about
Allow: /contact
Allow: /faq
Allow: /privacy-policy
Allow: /terms
Allow: /static/
Disallow: /owner/
Disallow: /admin/
Disallow: /api/

Sitemap: https://bj-jewellers-gold-rate.onrender.com/sitemap.xml
"""
    return PlainTextResponse(content=content.strip() + "\n", media_type="text/plain; charset=utf-8")

@app.get("/sitemap.xml", include_in_schema=False)
async def sitemap_xml():
    xml = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://bj-jewellers-gold-rate.onrender.com/</loc>
    <lastmod>2026-11-28</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>https://bj-jewellers-gold-rate.onrender.com/download</loc>
    <lastmod>2026-11-28</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.9</priority>
  </url>
  <url>
    <loc>https://bj-jewellers-gold-rate.onrender.com/features</loc>
    <lastmod>2026-11-28</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.8</priority>
  </url>
  <url>
    <loc>https://bj-jewellers-gold-rate.onrender.com/installation-guide</loc>
    <lastmod>2026-11-28</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
  </url>
  <url>
    <loc>https://bj-jewellers-gold-rate.onrender.com/about</loc>
    <lastmod>2026-11-28</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.7</priority>
  </url>
  <url>
    <loc>https://bj-jewellers-gold-rate.onrender.com/contact</loc>
    <lastmod>2026-11-28</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.7</priority>
  </url>
  <url>
    <loc>https://bj-jewellers-gold-rate.onrender.com/faq</loc>
    <lastmod>2026-11-28</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.6</priority>
  </url>
  <url>
    <loc>https://bj-jewellers-gold-rate.onrender.com/privacy-policy</loc>
    <lastmod>2026-11-28</lastmod>
    <changefreq>yearly</changefreq>
    <priority>0.5</priority>
  </url>
  <url>
    <loc>https://bj-jewellers-gold-rate.onrender.com/terms</loc>
    <lastmod>2026-11-28</lastmod>
    <changefreq>yearly</changefreq>
    <priority>0.5</priority>
  </url>
</urlset>"""
    return Response(content=xml.strip(), media_type="application/xml; charset=utf-8")

# Google Search Console Verification Endpoint (HTML File Method)
@app.get("/googlefdb4ceb2c6637fa1.html", include_in_schema=False)
@app.get("/google{token}.html", include_in_schema=False)
async def google_verification_file(token: str = "fdb4ceb2c6637fa1"):
    return HTMLResponse(content=f"google-site-verification: google{token}.html", media_type="text/html; charset=utf-8")

# Register routes
app.include_router(public_site.router)
app.include_router(device_auth.router)
app.include_router(app_updates.router)
app.include_router(distribution.router)
app.include_router(owner_portal.router)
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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=False,
    )
