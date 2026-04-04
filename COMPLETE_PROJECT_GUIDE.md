# SVPCET BusTrack — Complete Project Guide

**Project:** Real-Time Bus Tracking System  
**College:** St. Vincent Pallotti College of Engineering & Technology, Nagpur  
**Version:** 1.0  
**Last Updated:** April 4, 2026  
**Status:** Production Ready

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [System Architecture](#2-system-architecture)
3. [Requirements](#3-requirements)
4. [Installation & Setup](#4-installation--setup)
5. [Running the Project](#5-running-the-project)
6. [Features & User Flows](#6-features--user-flows)
7. [API Reference](#7-api-reference)
8. [Bug Fixes Log](#8-bug-fixes-log)
9. [Testing](#9-testing)
10. [Deployment](#10-deployment)
11. [Troubleshooting](#11-troubleshooting)

---

## 1. Project Overview

SVPCET BusTrack is a browser-based college bus tracking system. It serves three types of users — students who track their bus, drivers who broadcast their location and mark attendance, and administrators who oversee everything. No mobile app installation is required; the entire system runs in any modern browser.

The system uses FastAPI to serve both the backend API and the frontend HTML pages from a single port (8000), eliminating cross-origin issues in development and simplifying deployment.

### Key Numbers

| Metric | Value |
|---|---|
| Backend lines of code | 1,147 |
| Frontend lines of code | 1,300+ |
| API endpoints | 35 |
| Database collections | 7 |
| Supported roles | 3 (Student, Driver, Admin) |
| Bus routes (Nagpur) | 4 |
| GPS update interval | 5 seconds |

---

## 2. System Architecture

```
Browser (http://localhost:8000)
         │
         ▼
┌─────────────────────────────────┐
│   FastAPI (Port 8000)           │
│                                 │
│   /             → index.html   │
│   /{page}.html  → page file    │
│   /api/*        → API routes   │
│   /static/*     → JS/CSS/img   │
└──────────────┬──────────────────┘
               │ async motor driver
               ▼
┌─────────────────────────────────┐
│   MongoDB Atlas (Cloud)         │
│                                 │
│   Collections:                  │
│   • users                       │
│   • buses                       │
│   • routes                      │
│   • stops                       │
│   • live_locations              │
│   • sos_alerts                  │
│   • attendance                  │
└─────────────────────────────────┘
```

### Frontend Page Map

| Page | File | Who Sees It |
|---|---|---|
| Login / Register | `index.html` | Everyone (unauthenticated) |
| Student Dashboard | `dashboard.html` | Students |
| Driver Dashboard | `driver.html` | Drivers |
| Admin Control Panel | `admin.html` | Admins |
| Shared JS utilities | `app.js` | All pages |

### Authentication Flow

```
User submits login form
        │
        ▼
POST /api/auth/login
        │
        ▼
Server validates credentials → returns JWT token
        │
        ▼
Browser stores: token, role, name, user_id in localStorage
        │
        ▼
Redirect: student→dashboard.html, driver→driver.html, admin→admin.html
```

---

## 3. Requirements

### System Requirements

| Requirement | Minimum | Recommended |
|---|---|---|
| Python | 3.10 | 3.11+ |
| RAM | 512 MB | 1 GB+ |
| Disk space | 200 MB | 500 MB |
| Browser | Chrome 90+, Firefox 88+, Edge 90+ | Latest Chrome |
| Internet | Required (MongoDB Atlas + CDN fonts/maps) | Stable broadband |
| OS | Windows 10, macOS 12, Ubuntu 20.04 | Any modern OS |

### Python Dependencies

Create `backend/requirements.txt` with exactly these versions. Version pinning is critical — especially for bcrypt.

```txt
fastapi==0.111.0
uvicorn[standard]==0.29.0
python-multipart==0.0.9
motor==3.4.0
pymongo==4.7.3
asyncpg==0.29.0
sqlalchemy==2.0.30
alembic==1.13.1
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
bcrypt==4.0.1
python-dotenv==1.0.1
pydantic[email]==2.7.1
email-validator==2.1.1
httpx==0.27.0
python-dateutil==2.9.0
haversine==2.8.1
aiofiles==23.2.1
```

The `aiofiles` package is required for FastAPI's `StaticFiles` to serve the frontend. Without it the server will throw an import error on startup.

The bcrypt version must be exactly `4.0.1`. Newer versions break passlib's internal interface on Windows and cause a `500 Internal Server Error` on every login attempt.

### External Services

| Service | Required | Free Tier | Purpose |
|---|---|---|---|
| MongoDB Atlas | Yes | 512 MB | Primary database |
| MapMyIndia API | Optional | Yes | Indian map tiles |
| Leaflet.js (CDN) | Yes | Free | Interactive maps (fallback) |
| Google Fonts (CDN) | Optional | Free | Syne + DM Sans fonts |

---

## 4. Installation & Setup

### Step 1 — Get the code

```bash
git clone https://github.com/your-username/svpcet-bustrack.git
cd svpcet-bustrack
```

Or unzip the downloaded archive to a folder on your desktop.

### Step 2 — Create the Python virtual environment

```bash
cd backend

# Create environment
python -m venv venv

# Activate — Windows PowerShell
venv\Scripts\activate

# Activate — Mac or Linux
source venv/bin/activate

# You should now see (venv) before your terminal prompt
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

If you see a bcrypt error during install, run:

```bash
pip uninstall bcrypt -y
pip install bcrypt==4.0.1
pip install passlib[bcrypt]==1.7.4 --force-reinstall
```

### Step 4 — Set up MongoDB Atlas

1. Go to [cloud.mongodb.com](https://cloud.mongodb.com) and sign up free
2. Click **Build a Database** → choose **Free (M0)** → Region: **Mumbai (ap-south-1)**
3. Set a database username and password (example: user `svpcet`, password `bustrack2025`)
4. Under **Network Access**, click **Add IP Address** → **Allow Access from Anywhere** (`0.0.0.0/0`) for development
5. Click **Connect** → **Drivers** → copy the connection string

Your connection string will look like:
```
mongodb+srv://svpcet:bustrack2025@cluster0.abc123.mongodb.net/
```

### Step 5 — Create the `.env` file

Create a file called `.env` inside the `backend/` folder:

```env
# Database
MONGO_URL=mongodb+srv://svpcet:bustrack2025@cluster0.abc123.mongodb.net/svpcet_bustrack

# Authentication
JWT_SECRET_KEY=svpcet-bustrack-nagpur-super-secret-change-this-2025
ADMIN_AUTH_CODE=SVPCET-ADM-2025

# Maps (optional — Leaflet/OSM works without this)
MAPMYINDIA_API_KEY=your_key_here
```

Replace the `MONGO_URL` value with your actual connection string from step 4.

Never commit `.env` to GitHub. Add it to `.gitignore`:
```
backend/.env
backend/venv/
__pycache__/
*.pyc
```

### Step 6 — Verify the frontend is in the right place

Your folder structure must look like this:

```
BUS-TRACKING-SYSTEM/           ← root folder
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── .env
│   └── venv/
└── frontend/
    ├── index.html
    ├── dashboard.html
    ├── driver.html
    ├── admin.html
    └── app.js
```

The `frontend/` folder must be one level up from `backend/`. The server code resolves `os.path.join(os.path.dirname(__file__), "..", "frontend")` to find it.

If you still have `dashboard.htm` in the frontend folder, delete it. Only `dashboard.html` should exist.

---

## 5. Running the Project

### Start the server

```bash
# Make sure you are in the backend folder with venv active
cd backend
venv\Scripts\activate        # Windows
uvicorn main:app --reload --port 8000
```

### Expected startup output

```
[SEED] 4 demo students inserted
[SEED] 3 demo drivers inserted
[SEED] 1 demo admin inserted
[SEED] Mock bus locations inserted
[DB] MongoDB connected ✅
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

### Open the app

| URL | What You See |
|---|---|
| http://localhost:8000 | Login page |
| http://localhost:8000/admin.html | Admin dashboard (requires login) |
| http://localhost:8000/api/docs | Interactive API documentation |
| http://localhost:8000/api/schedules | All Nagpur routes (JSON) |

### Demo credentials

| Role | Identifier | Password |
|---|---|---|
| Student | `21BCE0001` | `student123` |
| Driver | `DRV-101` | `driver123` |
| Admin | `admin@svpcet.ac.in` | `admin123` |

---

## 6. Features & User Flows

### Student Flow

1. Register with full details: name, PRN, roll number, branch, year, parent details, bus pass number, UID card number, boarding stop
2. Wait for admin approval (status shows "Pending")
3. Once approved, login and see:
   - Live bus location on interactive map updating every 5 seconds
   - ETA to college and current next stop
   - Driver name, phone, bus number
   - Attendance history (last 5 days)
   - Full route schedule with all stops and times
   - SOS button for personal emergencies

### Driver Flow

1. Register with: employee ID, designation, licence number, licence type, expiry date, bus number, route, blood group, Aadhar number, emergency contact
2. Login to see the driver dashboard
3. Click **Start GPS Broadcast** — device sends GPS coordinates to server every 5 seconds
4. Scan or type student UID to mark attendance — parent is notified automatically
5. Hit SOS button with emergency type and description if needed
6. View full route details, stop timings, and today's student list

### Admin Flow

1. Login with email and password (requires auth code during registration: `SVPCET-ADM-2025`)
2. Overview dashboard shows: total students, attendance rate, active buses, pending approvals, open SOS alerts
3. Approve pending student registrations with one click
4. Live map shows all 4 buses with real-time positions
5. Students section: search, filter by route or status, view full profiles
6. Drivers section: all driver details, licence validity, bus assignment
7. SOS section: active alerts with GPS coordinates, resolve button, auto-refresh every 10 seconds
8. Fuel analytics: daily fuel per bus, weekly cost summary, CO₂ saved vs individual cars

---

## 7. API Reference

Full interactive documentation is at `http://localhost:8000/api/docs` when the server is running.

### Authentication

```
POST /api/auth/login
Body: { "identifier": "...", "password": "...", "role": "student|driver|admin" }
Returns: { "access_token": "...", "role": "...", "name": "...", "user_id": "..." }

POST /api/auth/register/student
POST /api/auth/register/driver
POST /api/auth/register/admin
```

All protected endpoints require the header:
```
Authorization: Bearer <token>
```

### Admin Endpoints

```
GET  /api/admin/stats                     → Overview numbers
GET  /api/admin/locations                 → All live bus coordinates
GET  /api/admin/buses                     → Bus list
GET  /api/admin/students/pending          → Awaiting approval
POST /api/admin/students/approve          → Approve a student
GET  /api/admin/drivers                   → All drivers
GET  /api/admin/alerts/sos               → Active SOS alerts
POST /api/admin/alerts/sos/{id}/resolve  → Resolve an alert
```

### Student Endpoints

```
GET /api/student/profile                 → Student profile
GET /api/student/buses                   → Available buses
GET /api/student/route                   → Current route details
GET /api/student/attendance              → Attendance history
```

### Driver Endpoints

```
GET  /api/driver/profile                 → Driver profile
POST /api/driver/location                → Push GPS update
POST /api/driver/route/start            → Start route
POST /api/driver/route/end              → End route
POST /api/driver/attendance/mark        → Mark student present via UID
```

### Shared Endpoints

```
GET  /api/schedules                      → All routes and stops
POST /api/sos                            → Trigger SOS alert
GET  /api/fuel/daily                     → Daily fuel stats
GET  /api/fuel/weekly                    → Weekly fuel summary
```

---

## 8. Bug Fixes Log

This section documents every issue encountered during development and how it was resolved.

### Bug 1 — bcrypt version conflict

**Symptom:** Server crashes on startup with `AttributeError` inside passlib when hashing passwords during demo data seeding.

**Root cause:** passlib 1.7.4 uses `bcrypt.__about__.__version__` internally. bcrypt versions above 4.0 removed this attribute.

**Fix:** Pin bcrypt to exactly 4.0.1.
```bash
pip uninstall bcrypt -y
pip install bcrypt==4.0.1
pip install passlib[bcrypt]==1.7.4 --force-reinstall
```

### Bug 2 — Redirect loop on login page

**Symptom:** Opening `index.html` from the filesystem causes the browser to bounce between `index.html → admin.html → index.html` infinitely.

**Root cause:** `recoverSession()` was calling `routeAfterLogin()` on every page load including on `index.html` itself. Old localStorage keys from previous sessions triggered a redirect even without a valid login.

**Fix:** Session recovery now only restores data into the `STATE` object — it never triggers navigation. Navigation only happens after a deliberate login action. Old keys (`bustrack_access_token`, `bustrack_role`) are cleaned up on every page load.

### Bug 3 — "Session expired" on map click

**Symptom:** Clicking the Live Map tab on the admin dashboard shows "Session expired. Please login again." and redirects to the login page.

**Root cause:** `recoverSession()` was not being called when admin.html loaded. `STATE.token` remained null. The map's first API call got a 401, which triggered an automatic logout.

**Fix:** All three dashboard pages call `recoverSession()` immediately on load before any API calls. If the token is still unavailable, the map falls back to demo bus locations rather than redirecting.

### Bug 4 — Missing `/api/admin/locations` endpoint

**Symptom:** Admin map showed a 404 error in the browser console.

**Root cause:** The frontend called `GET /api/admin/locations` but this route was not defined in `main.py`.

**Fix:** Added the endpoint to `main.py`. It reads from the `live_locations` MongoDB collection and returns all buses with their current coordinates, speed, heading, and status.

### Bug 5 — CORS errors when opening files directly

**Symptom:** `fetch()` calls fail with "CORS policy: No 'Access-Control-Allow-Origin' header" when HTML files are opened via `file:///`.

**Root cause:** Browsers block cross-origin requests from `file://` origins to `http://` servers.

**Fix:** FastAPI now serves all frontend files using `StaticFiles` and route handlers. Access the app only through `http://localhost:8000`, never by double-clicking HTML files.

### Bug 6 — `dashboard.htm` vs `dashboard.html` conflict

**Symptom:** Login redirected to `dashboard.htm` which did not exist, showing a 404.

**Root cause:** Two versions of the dashboard file existed — `.htm` and `.html`. Some redirects pointed to the old `.htm` extension.

**Fix:** The `.htm` file was deleted. All redirects in `index.html`, `app.js`, and `main.py` now consistently reference `dashboard.html`.

### Bug 7 — aiofiles not installed

**Symptom:** Server fails to start with `RuntimeError: The "aiofiles" package is required to use StaticFiles`.

**Root cause:** `aiofiles` is not pulled in by FastAPI itself — it must be listed explicitly.

**Fix:** Added `aiofiles==23.2.1` to `requirements.txt`.

---

## 9. Testing

### Manual Test Checklist

Run through these steps after every code change.

**Login and routing**

- Open http://localhost:8000
- Select Student role → enter `21BCE0001` / `student123` → click Sign In → should land on green student dashboard
- Click Sign Out → should return to login page
- Select Driver role → enter `DRV-101` / `driver123` → should land on driver dashboard
- Select Admin role → enter `admin@svpcet.ac.in` / `admin123` → should land on admin dashboard

**Admin dashboard**

- Click Live Map in the sidebar → map should render with 4 bus markers, no "session expired" error
- Click Students → table should list students with search and filter working
- Click SOS → should show active alerts (may be empty)
- Click Fuel → should show per-bus fuel cards and weekly summary

**Driver dashboard**

- Click Start GPS Broadcast → button should change to "Broadcasting…" and send location every 5 seconds
- Type `STU001` in the UID field and click Mark → should show "Attendance marked" confirmation
- Click SOS → dropdown and submit should work

**Session persistence**

- Login as admin → close the browser tab → reopen http://localhost:8000/admin.html → should load dashboard without redirecting to login (session recovered from localStorage)

**Logout cleanup**

- Login → click Sign Out → press browser back button → should be on login page, not the dashboard

### API Smoke Test (terminal)

With the server running:

```bash
# Health check
curl http://localhost:8000

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"identifier":"admin@svpcet.ac.in","password":"admin123","role":"admin"}'

# Get schedules (no auth needed)
curl http://localhost:8000/api/schedules
```

---

## 10. Deployment

This section covers deploying to a Linux VPS (Ubuntu 22.04). The same steps apply to Render, Railway, or any cloud provider with minor adjustments.

### Step 1 — Prepare the server

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install python3.11 python3.11-venv python3-pip nginx -y
```

### Step 2 — Upload code

```bash
# On your server
mkdir -p /var/www/svpcet-bustrack
cd /var/www/svpcet-bustrack
git clone https://github.com/your-username/svpcet-bustrack.git .
```

### Step 3 — Backend virtual environment

```bash
cd backend
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn
```

### Step 4 — Production `.env`

```bash
cat > /var/www/svpcet-bustrack/backend/.env << 'EOF'
MONGO_URL=mongodb+srv://svpcet:STRONG_PASSWORD@cluster0.xxxxx.mongodb.net/svpcet_bustrack
JWT_SECRET_KEY=CHANGE_THIS_TO_A_LONG_RANDOM_STRING_IN_PRODUCTION
ADMIN_AUTH_CODE=SVPCET-ADM-PROD-2025
MAPMYINDIA_API_KEY=your_production_key
EOF

chmod 600 /var/www/svpcet-bustrack/backend/.env
```

### Step 5 — Systemd service

Create `/etc/systemd/system/svpcet-bustrack.service`:

```ini
[Unit]
Description=SVPCET BusTrack Backend
After=network.target

[Service]
User=www-data
WorkingDirectory=/var/www/svpcet-bustrack/backend
Environment="PATH=/var/www/svpcet-bustrack/backend/venv/bin"
ExecStart=/var/www/svpcet-bustrack/backend/venv/bin/gunicorn \
    -k uvicorn.workers.UvicornWorker \
    -w 4 \
    --bind 127.0.0.1:8000 \
    main:app
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable svpcet-bustrack
sudo systemctl start svpcet-bustrack
sudo systemctl status svpcet-bustrack
```

### Step 6 — Nginx reverse proxy

Create `/etc/nginx/sites-available/svpcet-bustrack`:

```nginx
server {
    listen 80;
    server_name bustrack.svpcet.edu.in;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_read_timeout 60s;
    }

    gzip on;
    gzip_types text/plain text/css application/json application/javascript;
}
```

```bash
sudo ln -s /etc/nginx/sites-available/svpcet-bustrack /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 7 — HTTPS with Let's Encrypt

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d bustrack.svpcet.edu.in
```

Certbot edits the Nginx config automatically to enable HTTPS and redirect HTTP.

### Step 8 — MongoDB Atlas production settings

1. In Atlas Network Access, remove `0.0.0.0/0`
2. Add only your server's public IP address
3. Enable Atlas backups (free tier: manual snapshots)

### Step 9 — Firewall

```bash
sudo ufw allow 22    # SSH
sudo ufw allow 80    # HTTP
sudo ufw allow 443   # HTTPS
sudo ufw enable
sudo ufw status
```

### Step 10 — Verify deployment

```bash
curl https://bustrack.svpcet.edu.in/api/schedules
```

Should return JSON with all 4 Nagpur routes.

---

## 11. Troubleshooting

### Server won't start — bcrypt error

```bash
pip uninstall bcrypt -y
pip install bcrypt==4.0.1
pip install passlib[bcrypt]==1.7.4 --force-reinstall
uvicorn main:app --reload --port 8000
```

### Server won't start — aiofiles error

```bash
pip install aiofiles==23.2.1
```

### MongoDB connection fails

Check that your `MONGO_URL` in `.env` is correct. Test it:

```python
# Run: python -c "..."
import asyncio, motor.motor_asyncio
client = motor.motor_asyncio.AsyncIOMotorClient("YOUR_MONGO_URL")
async def test():
    await client.admin.command('ping')
    print("Connected!")
asyncio.run(test())
```

If this fails, verify your Atlas username, password, cluster hostname, and that your IP is whitelisted in Network Access.

### Login says "Invalid credentials"

The demo data is seeded on startup. If seeding failed (e.g. due to bcrypt error), no users exist in the database. Fix the bcrypt issue, stop the server, and restart — it seeds fresh data on every startup.

### "Session expired" error on any dashboard

1. Press F12 → Console tab — note the exact error
2. If you see 401: your token expired — log out and log in again
3. If you see 404: an API endpoint is missing — check `main.py` has `/api/admin/locations`
4. If STATE.token is null: clear localStorage (F12 → Application → Local Storage → Clear All) and login again

### Map not showing

Leaflet.js loads from a CDN. If you are offline, the map tiles will not load. The bus markers and popups still work — only the background tile layer is missing. In a fully offline environment, you would need to self-host map tiles.

### PowerShell permission error (`Access is denied`)

Run PowerShell as Administrator: press Windows key → type PowerShell → right-click → Run as administrator.

### Port 8000 already in use

```bash
# Find and kill the process using port 8000
netstat -ano | findstr :8000          # Windows — note the PID
taskkill /PID <PID_NUMBER> /F

# Then restart
uvicorn main:app --reload --port 8000
```

---

*For further help, open the browser console (F12), check the error message, and refer to the relevant section above.*
