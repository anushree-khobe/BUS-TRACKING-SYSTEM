# 🚌 SVPCET BusTrack

**Real-Time Bus Tracking System**  
St. Vincent Pallotti College of Engineering & Technology, Nagpur

[![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)](/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)](/)
[![MongoDB](https://img.shields.io/badge/Database-MongoDB%20Atlas-47A248)](/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)](/)

---

## 📖 What Is This?

SVPCET BusTrack is a web application that lets students track college buses in real time, allows drivers to broadcast their GPS location, and gives administrators full control over routes, attendance, SOS alerts, and fuel analytics — all from a browser, no app install needed.

---

## ✨ Features

| Feature | Who Uses It |
|---|---|
| Live bus location on map (updates every 5 sec) | Student, Admin |
| GPS broadcasting from driver's device | Driver |
| Attendance via UID card scan | Driver, Admin |
| SOS emergency alert system | Driver, Admin |
| Student registration & approval workflow | Student, Admin |
| Daily route schedule & stop information | Student |
| Fuel & CO₂ eco analytics | Admin |
| Role-based dashboards (Student / Driver / Admin) | All |

---

## 🗂️ Project Structure

```
BUS-TRACKING-SYSTEM/
├── backend/
│   ├── main.py                    # FastAPI server — all 35 API endpoints
│   ├── mapmyindia_integration.py  # GPS & map services
│   ├── requirements.txt           # Python dependencies
│   └── .env                       # Secrets (never commit this)
│
└── frontend/
    ├── index.html                 # Login + Registration page
    ├── dashboard.html             # Student dashboard
    ├── driver.html                # Driver dashboard
    ├── admin.html                 # Admin control panel
    └── app.js                     # Shared JS utilities
```

---

## ⚙️ Tech Stack

| Layer | Technology |
|---|---|
| Backend API | FastAPI (Python 3.10+) |
| Database | MongoDB Atlas (cloud) |
| Authentication | JWT (python-jose) |
| Password hashing | passlib + bcrypt 4.0.1 |
| Maps | Leaflet.js (OpenStreetMap tiles) |
| Frontend | Vanilla HTML5 / CSS3 / JavaScript |
| Served via | FastAPI StaticFiles |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- A free [MongoDB Atlas](https://cloud.mongodb.com) account

### 1 — Clone the repository

```bash
git clone https://github.com/your-username/svpcet-bustrack.git
cd svpcet-bustrack
```

### 2 — Set up the Python environment

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3 — Create your `.env` file

Create `backend/.env` and fill in your values:

```env
MONGO_URL=mongodb+srv://<user>:<password>@cluster0.xxxxx.mongodb.net/svpcet_bustrack
JWT_SECRET_KEY=svpcet-bustrack-nagpur-super-secret-2025
ADMIN_AUTH_CODE=SVPCET-ADM-2025
MAPMYINDIA_API_KEY=your_key_here
```

Get a free MongoDB connection string at [cloud.mongodb.com](https://cloud.mongodb.com).  
Get a MapMyIndia key at [maps.mapmyindia.com](https://maps.mapmyindia.com) (optional — maps fall back to OpenStreetMap).

### 4 — Start the server

```bash
uvicorn main:app --reload --port 8000
```

On first run you will see:

```
[SEED] 4 demo students inserted
[SEED] 3 demo drivers inserted
[SEED] 1 demo admin inserted
[DB] MongoDB connected ✅
INFO:     Application startup complete.
```

### 5 — Open in browser

Go to **http://localhost:8000**

The login page loads directly. No separate frontend server needed.

---

## 🔐 Demo Login Credentials

| Role | ID | Password |
|---|---|---|
| Student | `21BCE0001` | `student123` |
| Driver | `DRV-101` | `driver123` |
| Admin | `admin@svpcet.ac.in` | `admin123` |

---

## 🗺️ Nagpur Routes

| Route | Key Stops |
|---|---|
| Route A — Bardi Express | Bardi → Manewada → Dharampeth → College |
| Route B — Chatrapati Nagar | Chatrapati Nagar → Sitabuldi → College |
| Route C — Hingna Road | Hingna → Wathoda → Ajni → College |
| Route D — Kamptee Road | Kamptee → Kalamna → College |

---

## 📡 API Overview

Interactive docs available at **http://localhost:8000/api/docs** once the server is running.

**Auth** — `/api/auth/login`, `/api/auth/register/student`, `/api/auth/register/driver`, `/api/auth/register/admin`

**Admin** — `/api/admin/stats`, `/api/admin/locations`, `/api/admin/students/pending`, `/api/admin/students/approve`, `/api/admin/drivers`, `/api/admin/alerts/sos`

**Student** — `/api/student/profile`, `/api/student/buses`, `/api/student/route`

**Driver** — `/api/driver/profile`, `/api/driver/location` (POST), `/api/driver/route/start`, `/api/driver/route/end`

**Shared** — `/api/schedules`, `/api/attendance`, `/api/sos`, `/api/fuel`

---

## 🐛 Known Issues & Fixes

**bcrypt version conflict on Windows**

```bash
pip uninstall bcrypt -y
pip install bcrypt==4.0.1
pip install passlib[bcrypt]==1.7.4 --force-reinstall
```

**MongoDB not running locally**

Use MongoDB Atlas (free cloud tier) instead. Paste your Atlas connection string into `backend/.env`.

**CORS errors when opening HTML files directly**

Do not open HTML files by double-clicking them. Always access the app through `http://localhost:8000` — the FastAPI server serves the frontend correctly.

**PowerShell quote issues with uvicorn**

Run simply as:
```bash
uvicorn main:app --reload --port 8000
```

---

## 🔒 Security Notes

- Never commit your `.env` file — it is listed in `.gitignore`
- Change `JWT_SECRET_KEY` and `ADMIN_AUTH_CODE` before any public deployment
- Restrict MongoDB Atlas network access to your server IP in production (do not leave `0.0.0.0/0` open)
- All passwords are hashed with bcrypt — plain-text passwords are never stored

---

## 🌐 Production Deployment (Render / VPS)

See **PROJECT_GUIDE.md** for the full step-by-step deployment guide covering:

- Gunicorn + Uvicorn worker setup
- Nginx reverse proxy configuration
- SSL via Let's Encrypt
- MongoDB Atlas production configuration
- Systemd service setup
- Log rotation and monitoring scripts
- Database backup cron jobs

---

## 📄 License

MIT — free to use, modify, and distribute with attribution.

---

*Built for St. Vincent Pallotti College of Engineering & Technology, Nagpur, Maharashtra, India.*
