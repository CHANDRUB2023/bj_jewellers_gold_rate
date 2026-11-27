# BJ JEWELLERS — Cloud Deployment & DevOps Runbook

**Enterprise:** BALAMURUGAN JEWEL MANUFACTURERS  
**Application:** BJ JEWELLERS Financial Market Backend & Android Application  

---

## 1. Cloud Architecture Overview

```
                        [ Internet / Android App Clients ]
                                       │
                                       │ HTTPS (443) / WSS (TLS 1.3)
                                       ▼
                       ┌──────────────────────────────┐
                       │  Nginx Reverse Proxy & SSL   │
                       │   Rate Limiting (20 req/s)   │
                       └──────────────┬───────────────┘
                                       │
                        Internal Docker Bridge (HTTP)
                                       │
                                       ▼
                       ┌──────────────────────────────┐
                       │  FastAPI Application Server  │
                       │  (4 Uvicorn Workers, Python) │
                       └──────────────┬───────────────┘
                                       │
                        Connection Pool (SQLAlchemy)
                                       │
                                       ▼
                       ┌──────────────────────────────┐
                       │   PostgreSQL 16 Database     │
                       │   Tables: 15, Timeseries     │
                       └──────────────────────────────┘
```

---

## 2. Server Prerequisites (Ubuntu 22.04 LTS / Debian 12 / AWS EC2 / DigitalOcean)

```bash
# 1. Update OS and install Docker & Docker Compose
sudo apt-get update && sudo apt-get upgrade -y
sudo apt-get install -y docker.io docker-compose git certbot python3-certbot-nginx curl ufw

# 2. Configure Firewall (UFW)
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP (Let's Encrypt verification)
sudo ufw allow 443/tcp   # HTTPS / WSS
sudo ufw enable
```

---

## 3. Deployment Steps

```bash
# 1. Clone repository to /opt/bj-jewellers
cd /opt
sudo git clone <YOUR_GIT_REPO_URL> bj-jewellers
cd /opt/bj-jewellers

# 2. Configure Production Environment
cp backend/.env.example backend/.env
sudo nano backend/.env
```

Ensure production `.env` contains:
```env
APP_NAME=BJ JEWELLERS Market Backend
APP_ENV=production
LOG_LEVEL=INFO
DATABASE_URL=postgresql+psycopg://bj_app:YourStrongPasswordHere@db:5432/bj_jewellers
API_KEY_WRITE_SECRET=GenerateAStrong32CharSecretHere
METALS_DEV_API_KEY=your_metals_dev_api_key
GOLDAPI_IO_API_KEY=your_goldapi_io_key
```

```bash
# 3. Generate Free SSL Certificate using Certbot
sudo certbot certonly --standalone -d api.bjjewellers.com --agree-tos -m chandrubpersonal@gmail.com

# 4. Start Containers
sudo docker-compose up -d --build

# 5. Verify Health
curl -I https://api.bjjewellers.com/health
```

---

## 4. Automated Database Backup Strategy

Add a daily cron job to back up PostgreSQL to an offsite location or S3:
```bash
sudo crontab -e
```
Add:
```cron
0 2 * * * docker exec bj_jewellers_db pg_dump -U bj_app bj_jewellers | gzip > /opt/backups/bj_db_$(date +\%F).sql.gz
```

To restore from backup:
```bash
gunzip < /opt/backups/bj_db_2026-11-27.sql.gz | docker exec -i bj_jewellers_db psql -U bj_app -d bj_jewellers
```

---

## 5. Android Production Release Keystore Generation

To generate a dedicated release keystore for signing Google Play AABs:
```bash
keytool -genkeypair -v -keystore bj-release-key.jks -alias bjjewellers -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=BALAMURUGAN JEWEL MANUFACTURERS, OU=Production, O=BJ JEWELLERS, L=Coimbatore, ST=Tamil Nadu, C=IN"
```

Configure `keystore.properties` (never commit this file):
```properties
storeFile=/path/to/bj-release-key.jks
storePassword=YourStorePassword
keyAlias=bjjewellers
keyPassword=YourKeyPassword
```

In `app/build.gradle.kts`:
```kotlin
val keystorePropertiesFile = rootProject.file("keystore.properties")
if (keystorePropertiesFile.exists()) {
    val props = Properties().apply { load(FileInputStream(keystorePropertiesFile)) }
    android.signingConfigs.create("release") {
        storeFile = file(props["storeFile"] as String)
        storePassword = props["storePassword"] as String
        keyAlias = props["keyAlias"] as String
        keyPassword = props["keyPassword"] as String
    }
    android.buildTypes.getByName("release").signingConfig = android.signingConfigs.getByName("release")
}
```
