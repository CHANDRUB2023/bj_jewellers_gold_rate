# BJ JEWELLERS — OWNER & ADMINISTRATOR PORTAL GUIDE

**Enterprise**: BALAMURUGAN JEWEL MANUFACTURERS  
**Portal URL**: `https://bj-jewellers.com/admin/portal` (Local: `http://127.0.0.1:8000/admin/portal`)  
**Target Users**: Business Owner, Operations Manager, Technical Administrator  

---

## 1. Overview & Capabilities

The Owner Portal is a web-based dashboard for managing the private distribution and device authorization lifecycle of the BJ JEWELLERS ecosystem:

1. **Active Device Monitoring**: View all connected Android phones, tablets, and artisan devices with their Device Installation ID, label, app version, activation date, and last seen timestamp.
2. **One-Time Code Generator**: Instantly generate cryptographically random, single-use activation codes (`BJ-XXXX-XXXX`) for newly provisioned staff or partner devices.
3. **Invitation Link Generator**: Generate quota-limited download links for distributing the official release APK to new artisans or clients.
4. **Instant Remote Revocation**: Immediately revoke lost, compromised, or decommissioned devices to prevent access to internal business rates.
5. **Real-Time Security Audit Log**: Review audit events including code redemptions, device revocations, and unauthorized download attempts.

---

## 2. Common Operator Tasks

### Task 1: Generate an Activation Code for a New Artisan or Staff Device
1. Log into the Owner Portal at `/admin/portal`.
2. In the **Generate Device Activation Code** card:
   - Enter a descriptive label (e.g., `Workshop Bench 4 - Coimbatore` or `Showroom Counter Tablet`).
   - Select the validity duration (e.g., 24 hours, 7 days, up to a strict maximum of 30 days / 720 hours).
   - Click **Generate Activation Code**.
3. Copy the generated code (e.g., `BJ-XXXX-XXXX`) and send it via WhatsApp or SMS to the recipient.

### Task 2: Create a Download Invitation Link for a Partner
1. In the **Generate Download Invitation** card:
   - Enter the recipient's name or workshop name (e.g., `Murugan Goldsmith Unit`).
   - Specify the maximum permitted downloads (default: 5 downloads).
   - Specify expiration days (default: 7 days).
   - Click **Generate Invitation Link**.
2. Share the generated link (`https://bj-jewellers.com/download?token=...`).

### Task 3: Revoke a Lost or Stolen Device
1. Navigate to the **Authorized Devices** table.
2. Locate the device by its Device ID (`BJ-DEV-...`) or label.
3. Click the red **Revoke** button next to the device record.
4. Enter the reason (e.g., `Lost phone`, `Employee decommissioned`).
5. The device status transitions immediately to `REVOKED` in PostgreSQL. Any subsequent rate sync attempts from that device will be refused with HTTP 401/403.
