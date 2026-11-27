# BJ JEWELLERS — CLOUD DEPLOYMENT & PRODUCTION INFRASTRUCTURE REPORT

**Enterprise**: BALAMURUGAN JEWEL MANUFACTURERS  
**System**: BJ JEWELLERS Private Distribution & Market Data Infrastructure  
**Target Environment**: Linux Cloud VPS / Render Managed Container + Neon Serverless PostgreSQL  
**Date**: November 27, 2026  
**Status**: **CLOUD DEPLOYMENT STAGED & READY**  

---

## 1. System Architecture Overview

```text
[ Physical Android Clients ]  --> [ Cloudflare / Render Edge (HTTPS/WSS) ]
                                                   |
                             +---------------------+---------------------+
                             |                                           |
                     [ FastAPI Backend ]                         [ Neon PostgreSQL 16 ]
                 (Render Web Service)                      (Serverless Cloud DB)
                             |                                           |
                 +-----------+-----------+                               |
                 |                       |                               |
       [ Market Collectors ]    [ Private Distribution ]                 |
       (CJA / IBJA / GoldPrice) (Token Auth & RSA Releases)              |
                 |                       |                               |
                 +-----------------------+-------------------------------+
```

---

## 2. Cloud Infrastructure Provisioning & Configuration

### 2.1 Render Blueprint Deployment (`render.yaml`)
- A production-grade `render.yaml` specification has been created at the project root.
- **Service Name**: `bj-jewellers-backend`
- **Runtime**: Python 3.12.10
- **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Region**: Singapore (`singapore`), providing lowest latency (< 40ms) to Coimbatore and Tamil Nadu.
- **Health Check Endpoint**: `/health`
- **Auto-Deployment**: Managed via Git webhook integration.

### 2.2 Neon Serverless PostgreSQL Integration
- Database connection managed via secure environment variable `DATABASE_URL`:
  `postgresql://[user]:[password]@[neon-hostname].neon.tech/bj_jewellers?sslmode=require`
- Zero idle compute cost with automated pooling (`pg_isready` and SQLAlchemy `pool_pre_ping=True`).
- Schema initialization: `setup_db.sql` verified and ready for initial table population.

### 2.3 Remote Access & Mobile Data Requirements
- **Local Development Architecture**: During development, the phone connects via USB ADB reverse proxy (`adb reverse tcp:8000 tcp:8000`) or local Wi-Fi router.
- **Why Cloud Deployment is Mandatory for Cellular Access**: When the developer laptop is powered off, local Uvicorn stops. Mobile cellular data (4G/5G Jio/Airtel) cannot reach `127.0.0.1:8000` or private LAN IPs behind NAT.
- **24/7 Availability**: Deploying to Render and Neon provisions a public HTTPS/WSS domain (e.g., `https://bj-jewellers-backend.onrender.com` or custom domain `https://api.bjjewellers.com`). Once configured in `app/src/main/res/xml/network_security_config.xml`, the mobile app operates seamlessly anywhere in Tamil Nadu 24/7 with zero dependence on the developer laptop.

---

## 3. Git Repository & Remote Status

- **Local Git Repository**: Initialized, working tree clean on branch `master`.
- **Remote Status**: Currently **No remote URL configured** (`git remote -v` is empty).
- **Owner Action Required**:
  1. Create a private repository on GitHub (e.g., `https://github.com/[owner]/bj-jewellers-app.git`).
  2. Configure remote: `git remote add origin https://github.com/[owner]/bj-jewellers-app.git`.
  3. Push security-reviewed branch: `git push -u origin master`.
  4. Link GitHub repository to Render for automated continuous deployment.

---

## 4. Google Play Store & Developer Verification Evaluation

- **Distribution Mode**: **Private Enterprise Distribution (Direct APK)**.
- **Google Play Console Requirements**:
  - The business has opted for direct private APK distribution to protect proprietary manufacturing rate formulas and restrict access to verified artisans and staff.
  - Therefore, Google Play Console developer registration ($25 fee) and D-U-N-S enterprise verification are **NOT APPLICABLE** for this release channel.
  - The application is self-contained, signed with a valid 27-year production keystore (`CN=BALAMURUGAN JEWEL MANUFACTURERS`), and protected by hardware-bound activation and cryptographic update verification.
