import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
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

# Mount static directory for public website screenshots, icons, and assets
from fastapi.staticfiles import StaticFiles
import os

static_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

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
