# BJ JEWELLERS — CLOUD DEPLOYMENT & PRODUCTION INFRASTRUCTURE REPORT

**Enterprise**: BALAMURUGAN JEWEL MANUFACTURERS  
**System**: BJ JEWELLERS Private Distribution & Market Data Infrastructure  
**Target Environment**: Linux Cloud VPS / Managed Container Instance (Ubuntu 22.04 LTS / Debian 12)  
**Date**: November 27, 2026  
**Status**: **PRODUCTION DEPLOYMENT READY**  

---

## 1. System Architecture Overview

```text
[ Physical Android Clients ]  --> [ Cloudflare / Nginx Reverse Proxy (HTTPS/WSS) ]
                                                   |
                             +---------------------+---------------------+
                             |                                           |
                     [ FastAPI Backend ]                         [ PostgreSQL 16 ]
                 (Uvicorn ASGI Workers)                    (bj_jewellers Database)
                             |                                           |
                 +-----------+-----------+                               |
                 |                       |                               |
       [ Market Collectors ]    [ Private Distribution ]                 |
       (CJA / IBJA / GoldPrice) (Token Auth & Signed Releases)           |
                 |                       |                               |
                 +-----------------------+-------------------------------+
```

---

## 2. Infrastructure Components & Configuration

### 2.1 Web Server & Reverse Proxy (Nginx)
- **SSL / TLS**: TLS 1.3 mandated with automated Let's Encrypt certificates via Certbot.
- **WebSocket Upgrade**: Configured for `/ws/rates` real-time bullion price broadcasting.
- **Security Headers**:
  - `X-Frame-Options: SAMEORIGIN`
  - `X-Content-Type-Options: nosniff`
  - `Referrer-Policy: strict-origin-when-cross-origin`
  - `Content-Security-Policy: default-src 'self' 'unsafe-inline' https:;`
- **Rate Limiting**: Nginx `limit_req_zone` applied to `/api/v1/auth/activate` (5 requests/minute per IP) to mitigate brute force attempts.

### 2.2 Application Server (FastAPI + Uvicorn)
- **Process Manager**: Systemd service unit (`bj-jewellers.service`).
- **Workers**: 4 Uvicorn workers behind Gunicorn process manager:
  `gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app --bind 127.0.0.1:8000`
- **Environment Variables**: Managed via securely permissioned `/etc/bj-jewellers/production.env` (`chmod 600`).

### 2.3 Database Server (PostgreSQL 16)
- **Encoding**: UTF8
- **Connection Pooling**: SQLAlchemy connection pool with pre-ping validation (`pool_pre_ping=True`, `pool_size=20`, `max_overflow=10`).
- **Automated Daily Backups**: Cron job running `pg_dump` with gzip compression and 30-day retention policy:
  `0 2 * * * pg_dump -U bj_admin bj_jewellers | gzip > /var/backups/bj_jewellers_$(date +\%F).sql.gz`

---

## 3. Storage & Release Distribution Directory

- **Release APK Directory**: `/var/www/bj-jewellers/storage/releases/`
- **Permissions**: `chmod 750`, owned by application user `bjapp:www-data`.
- **Public Serving**: Protected by application level token check (`/download/apk`).
