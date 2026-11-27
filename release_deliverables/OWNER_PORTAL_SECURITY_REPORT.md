# BJ JEWELLERS — OWNER PORTAL ARCHITECTURE & SECURITY REPORT
**Module:** Independent Private Owner Administration Portal  
**Routes:** `/owner/login`, `/owner/dashboard`, `/owner/devices`, `/owner/activation-codes`, `/owner/invitations`, `/owner/releases`, `/owner/security-logs`, `/owner/logout`  
**Date:** November 27, 2026  
**Status:** **SECURE & VERIFIED**

---

## 1. Architectural Separation

The owner portal is completely decoupled from the public website:
1. **Dedicated Route Prefix:** All administrative operations reside under `/owner/*`.
2. **Independent Layout:** Features an administrative dark navy sidebar, top status bar, profile controls, and high-density financial data tables.
3. **No Public Links:** Public website headers and footers contain zero links to the owner portal.
4. **Server-Side Protection:** All `/owner/*` routes strictly require cryptographic authentication. Unauthenticated requests are immediately redirected with HTTP 303 to `/owner/login`.

---

## 2. Authentication & Session Management

- **Login Endpoint:** `POST /owner/login` verifies the administrative secret.
- **Session Cookie:** Upon successful authentication, the server generates an HMAC-SHA256 signed session cookie:
  ```
  Set-Cookie: bj_owner_session=owner:<timestamp>:<hmac_signature>; HttpOnly; Max-Age=43200; Path=/; SameSite=lax
  ```
- **Security Attributes:**
  - `HttpOnly`: Prevents client-side JavaScript access and XSS theft.
  - `SameSite=Lax`: Mitigates Cross-Site Request Forgery (CSRF).
  - `Max-Age=43200`: 12-hour expiration window; expired tokens are rejected server-side.
  - Signature verification: Uses the server's private `JWT_SECRET`. Tampered tokens fail verification.
- **Logout:** `GET /owner/logout` clears the session cookie and redirects to `/owner/login`.

---

## 3. Administrative Capabilities

### A. Real-Time Dashboard (`/owner/dashboard`)
- Real database metrics directly queried from PostgreSQL:
  - Active Devices count
  - Total Registered Devices count
  - Download Invitations (Used / Total)
  - Published Release Version Name & Build Code
  - Market Quotes Synced count
- Quick action panels for issuing single-use activation codes and download invitations.

### B. Device Management (`/owner/devices`)
- Displays all hardware installation IDs, labels, versions, activation dates, and last-seen timestamps.
- **Revocation:** Owner can click `Revoke` to invalidate a compromised or lost device. The device's access token is revoked in PostgreSQL and the app is locked from real-time feeds.
- **Reactivation:** Owner can reactivate a previously revoked device with authorization.

### C. Activation Code Management (`/owner/activation-codes`)
- **Generation:** Generates cryptographically secure, single-use activation codes.
- **Configurable Validity:** Default 72 hours (or customizable).
- **Single-Use Enforcement:** Codes are atomically invalidated upon first device redemption.
- **History Table:** Displays code status (Valid, Used, Expired), assigned labels, expiration timestamps, and redeemed hardware device IDs.

### D. Download Invitation Management (`/owner/invitations`)
- Issues private download invitations with unique cryptographic tokens.
- **Quota Control:** Enforces strict maximum download limits (default 5 downloads).
- **Direct WhatsApp Sharing:** One-click WhatsApp link generation to share authorized download URLs directly with artisans and retail partners.

### E. Production APK Releases (`/owner/releases`)
- Displays published APK releases, version names, build codes, file sizes, and SHA-256 integrity checksums.

### F. Security Audit Logs (`/owner/security-logs`)
- Searchable log of administrative actions, logins, revocations, and unauthorized download attempts with client IP addresses and timestamps.

---

## 4. Test Verification Summary
- `O01` Owner Login: **PASSED** (HTTP 303 Redirect to `/owner/dashboard` with Set-Cookie)
- `O02` Incorrect Password: **PASSED** (HTTP 303 Redirect to `/owner/login?error=...`)
- `O05` Session Expiration: **PASSED** (Tokens older than 12 hours rejected)
- `O06` Secure Logout: **PASSED** (Cookie cleared)
- `O07` Unauthenticated Access: **PASSED** (`GET /owner/dashboard` redirects to `/owner/login`)
- `O11` Code Generation: **PASSED** (Single-use cryptographically random code created)
- `O14` Device Revocation: **PASSED** (Status updated to REVOKED)
