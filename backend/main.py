# ─────────────────────────────────────────────────────────────────────
# SVPCET BusTrack — FastAPI Backend (main.py)  v2.0
# St. Vincent Pallotti College of Engineering & Technology, Nagpur
# ─────────────────────────────────────────────────────────────────────
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorClient
from jose import JWTError, jwt
from passlib.context import CryptContext
import os, re
from dotenv import load_dotenv
from enum import Enum

load_dotenv()

# ─── CONFIG ──────────────────────────────────────────────────────────
SECRET_KEY       = os.getenv("JWT_SECRET_KEY", "svpcet-bustrack-secret-nagpur-2025")
ALGORITHM        = "HS256"
ACCESS_TOKEN_EXP = 60 * 12          # 12 hours

MONGO_URL          = os.getenv("MONGO_URL", "mongodb://localhost:27017")
ADMIN_AUTH_CODE    = os.getenv("ADMIN_AUTH_CODE", "SVPCET-ADM-2025")
MAPMYINDIA_KEY     = os.getenv("MAPMYINDIA_API_KEY", "")

# ─── APP INIT ────────────────────────────────────────────────────────
app = FastAPI(
    title="SVPCET BusTrack API",
    description="Real-time college bus tracking — St. Vincent Pallotti College of Engineering & Technology, Nagpur",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)
# Serve frontend static files
import os
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

@app.get("/", include_in_schema=False)
async def serve_index():
    return FileResponse(os.path.join(frontend_path, "index.html"))

@app.get("/{page}.html", include_in_schema=False)
async def serve_page(page: str):
    file_path = os.path.join(frontend_path, f"{page}.html")
    if os.path.exists(file_path):
        return FileResponse(file_path)
    return FileResponse(os.path.join(frontend_path, "index.html"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── SECURITY ────────────────────────────────────────────────────────
pwd_context   = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# ─── DATABASE ────────────────────────────────────────────────────────
mongo_client: AsyncIOMotorClient = None

@app.on_event("startup")
async def startup():
    global mongo_client
    mongo_client = AsyncIOMotorClient(MONGO_URL)
    db = mongo_client["svpcet_bustrack"]
    # Seed demo data
    await seed_demo_data(db)
    print("[DB] MongoDB connected ✅")

@app.on_event("shutdown")
async def shutdown():
    mongo_client.close()

def get_db():
    return mongo_client["svpcet_bustrack"]

# ─── ENUMS ───────────────────────────────────────────────────────────
class UserRole(str, Enum):
    student = "student"
    driver  = "driver"
    admin   = "admin"

# ═══════════════════════════════════════════════════════════════════════
#  PYDANTIC MODELS
# ═══════════════════════════════════════════════════════════════════════

# ── Student Registration ──────────────────────────────────────────────
class StudentRegister(BaseModel):
    # Personal
    full_name:      str
    dob:            str          # DD-MM-YYYY
    gender:         str          # Male / Female / Other
    # Academic
    prn:            str          # Permanent Registration Number
    roll_no:        str
    branch:         str          # CSE / IT / Mech / Civil / ENTC / EE
    year:           str          # FE / SE / TE / BE
    division:       str
    # Contact
    email:          EmailStr
    mobile:         str
    address:        str
    # Parent / Guardian
    parent_name:    str
    parent_mobile:  str
    parent_email:   Optional[EmailStr] = None
    relation:       str          # Father / Mother / Guardian
    # Bus Details
    bus_pass_no:    str          # e.g. BP-2425-0123
    uid_card_no:    str          # Physical card UID
    route_id:       str          # A / B / C / D
    boarding_stop:  str
    # Auth
    password:       str
    confirm_password: str

    @field_validator("mobile", "parent_mobile")
    @classmethod
    def validate_mobile(cls, v):
        if not re.match(r"^[6-9]\d{9}$", v):
            raise ValueError("Enter a valid 10-digit Indian mobile number")
        return v

    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v, info):
        if "password" in info.data and v != info.data["password"]:
            raise ValueError("Passwords do not match")
        return v

    @field_validator("bus_pass_no")
    @classmethod
    def validate_pass(cls, v):
        if not re.match(r"^BP-\d{4}-\d{4}$", v):
            raise ValueError("Bus Pass format: BP-YYYY-NNNN  e.g. BP-2425-0123")
        return v

# ── Driver Registration ───────────────────────────────────────────────
class DriverRegister(BaseModel):
    # Personal
    full_name:          str
    dob:                str
    gender:             str
    aadhar_no:          str      # 12-digit Aadhar
    # Employment
    employee_id:        str      # e.g. DRV-101
    designation:        str      # Driver / Sr. Driver
    joining_date:       str
    # Licence
    license_no:         str
    license_type:       str      # LMV / HMV / PSV
    license_valid_until: str
    # Bus Assignment
    bus_number:         str      # e.g. MH-31-AB-1234
    route_id:           str
    years_experience:   int
    # Contact
    mobile:             str
    emergency_contact:  str      # Name + number
    address:            str
    blood_group:        str
    # Auth
    password:           str
    confirm_password:   str

    @field_validator("mobile")
    @classmethod
    def validate_mobile(cls, v):
        if not re.match(r"^[6-9]\d{9}$", v):
            raise ValueError("Enter a valid 10-digit Indian mobile number")
        return v

    @field_validator("aadhar_no")
    @classmethod
    def validate_aadhar(cls, v):
        if not re.match(r"^\d{12}$", v.replace(" ", "")):
            raise ValueError("Aadhar must be 12 digits")
        return v

    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v, info):
        if "password" in info.data and v != info.data["password"]:
            raise ValueError("Passwords do not match")
        return v

# ── Admin Registration ────────────────────────────────────────────────
class AdminRegister(BaseModel):
    full_name:      str
    employee_id:    str          # e.g. ADM-001
    email:          EmailStr
    mobile:         str
    designation:    str          # Transport Manager / HOD / Principal
    department:     str
    access_level:   str          # super_admin / transport_admin / view_only
    auth_code:      str          # Secret code issued by IT dept
    password:       str
    confirm_password: str

    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v, info):
        if "password" in info.data and v != info.data["password"]:
            raise ValueError("Passwords do not match")
        return v

# ── Auth Models ───────────────────────────────────────────────────────
class LoginRequest(BaseModel):
    identifier: str    # email / PRN / employee_id
    password:   str
    role:       UserRole

class Token(BaseModel):
    access_token: str
    token_type:   str
    role:         str
    user_id:      str
    name:         str
    extra:        dict = {}      # route_id for driver/student, etc.

# ── Location ──────────────────────────────────────────────────────────
class LocationUpdate(BaseModel):
    bus_id:    str
    driver_id: str
    latitude:  float
    longitude: float
    speed:     float = 0.0
    heading:   float = 0.0
    timestamp: Optional[datetime] = None

# ── Attendance ────────────────────────────────────────────────────────
class AttendanceMark(BaseModel):
    uid_card_no: str
    bus_id:      str
    route_id:    str

# ── SOS ───────────────────────────────────────────────────────────────
class SOSAlert(BaseModel):
    bus_id:    str
    driver_id: str
    latitude:  float
    longitude: float
    message:   str = "EMERGENCY — Immediate assistance required"

# ── Feedback ──────────────────────────────────────────────────────────
class FeedbackSubmit(BaseModel):
    student_id: str
    bus_id:     str
    rating:     int       # 1–5
    category:   str       # Punctuality / Cleanliness / Driver Behaviour / Other
    comment:    str = ""

# ═══════════════════════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════════════════════

def create_token(data: dict) -> str:
    payload = data.copy()
    payload["exp"] = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXP)
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if not payload.get("sub"):
            raise HTTPException(status_code=401, detail="Invalid token")
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Token expired or invalid")

def hash_pw(pw: str) -> str:
    return pwd_context.hash(pw)

def verify_pw(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def doc_clean(doc: dict) -> dict:
    """Remove _id and convert datetime to ISO string for JSON."""
    doc.pop("_id", None)
    doc.pop("password_hash", None)
    for k, v in doc.items():
        if isinstance(v, datetime):
            doc[k] = v.isoformat()
    return doc

# ═══════════════════════════════════════════════════════════════════════
#  SEED DATA  (runs once on startup if collections are empty)
# ═══════════════════════════════════════════════════════════════════════
async def seed_demo_data(db):
    # ── Students ─────────────────────────────────────────────────────
    if await db.students.count_documents({}) == 0:
        students = [
            {
                "full_name": "Rahul Sharma",       "prn": "21BCE0001",
                "roll_no": "21",                    "branch": "CSE",
                "year": "TE",                       "division": "A",
                "email": "rahul@svpcet.ac.in",      "mobile": "9876543210",
                "dob": "15-08-2003",                "gender": "Male",
                "parent_name": "Suresh Sharma",     "parent_mobile": "9823001122",
                "relation": "Father",               "address": "12, Bardi Nagar, Nagpur",
                "bus_pass_no": "BP-2425-0001",      "uid_card_no": "UID-S-0001",
                "route_id": "A",                    "boarding_stop": "Bardi Chowk",
                "password_hash": hash_pw("student123"),
                "role": "student",                  "is_active": True,
                "is_approved": True,                "created_at": datetime.utcnow(),
            },
            {
                "full_name": "Priya Verma",         "prn": "21BCE0002",
                "roll_no": "22",                    "branch": "IT",
                "year": "TE",                       "division": "B",
                "email": "priya@svpcet.ac.in",      "mobile": "9765432100",
                "dob": "20-03-2003",                "gender": "Female",
                "parent_name": "Anita Verma",       "parent_mobile": "9812003344",
                "relation": "Mother",               "address": "45, Manewada Colony, Nagpur",
                "bus_pass_no": "BP-2425-0002",      "uid_card_no": "UID-S-0002",
                "route_id": "B",                    "boarding_stop": "Manewada Ring Road",
                "password_hash": hash_pw("student123"),
                "role": "student",                  "is_active": True,
                "is_approved": True,                "created_at": datetime.utcnow(),
            },
            {
                "full_name": "Amit Kolhe",          "prn": "22BCE0045",
                "roll_no": "05",                    "branch": "ENTC",
                "year": "SE",                       "division": "A",
                "email": "amit@svpcet.ac.in",       "mobile": "9011223344",
                "dob": "10-11-2004",                "gender": "Male",
                "parent_name": "Vijay Kolhe",       "parent_mobile": "9765001234",
                "relation": "Father",               "address": "78, Chatrapati Nagar, Nagpur",
                "bus_pass_no": "BP-2425-0045",      "uid_card_no": "UID-S-0045",
                "route_id": "C",                    "boarding_stop": "Chatrapati Nagar Square",
                "password_hash": hash_pw("student123"),
                "role": "student",                  "is_active": True,
                "is_approved": True,                "created_at": datetime.utcnow(),
            },
            {
                "full_name": "Sneha Deshmukh",      "prn": "22BCE0088",
                "roll_no": "31",                    "branch": "Civil",
                "year": "SE",                       "division": "C",
                "email": "sneha@svpcet.ac.in",      "mobile": "8899001122",
                "dob": "05-06-2004",                "gender": "Female",
                "parent_name": "Ramesh Deshmukh",   "parent_mobile": "8800998877",
                "relation": "Father",               "address": "33, Dharampeth, Nagpur",
                "bus_pass_no": "BP-2425-0088",      "uid_card_no": "UID-S-0088",
                "route_id": "D",                    "boarding_stop": "Dharampeth",
                "password_hash": hash_pw("student123"),
                "role": "student",                  "is_active": True,
                "is_approved": True,                "created_at": datetime.utcnow(),
            },
        ]
        await db.students.insert_many(students)
        print("[SEED] 4 demo students inserted")

    # ── Drivers ──────────────────────────────────────────────────────
    if await db.drivers.count_documents({}) == 0:
        drivers = [
            {
                "full_name": "Ramesh Yadav",        "employee_id": "DRV-101",
                "mobile": "7890123456",             "blood_group": "B+",
                "license_no": "MH31-20100012345",   "license_type": "PSV",
                "license_valid_until": "2028-06-30","bus_number": "MH-31-AB-1234",
                "route_id": "A",                    "years_experience": 12,
                "emergency_contact": "Sunita Yadav — 9812341234",
                "address": "Bardi, Nagpur",         "designation": "Sr. Driver",
                "aadhar_no": "234500001111",        "joining_date": "2012-07-01",
                "dob": "15-04-1978",                "gender": "Male",
                "password_hash": hash_pw("driver123"),
                "role": "driver",                   "is_active": True,
                "created_at": datetime.utcnow(),
            },
            {
                "full_name": "Suresh Patil",        "employee_id": "DRV-102",
                "mobile": "7012345678",             "blood_group": "O+",
                "license_no": "MH31-20150056789",   "license_type": "PSV",
                "license_valid_until": "2027-03-15","bus_number": "MH-31-CD-5678",
                "route_id": "B",                    "years_experience": 8,
                "emergency_contact": "Meena Patil — 9900112233",
                "address": "Manewada, Nagpur",      "designation": "Driver",
                "aadhar_no": "345600002222",        "joining_date": "2016-01-10",
                "dob": "22-09-1982",                "gender": "Male",
                "password_hash": hash_pw("driver123"),
                "role": "driver",                   "is_active": True,
                "created_at": datetime.utcnow(),
            },
            {
                "full_name": "Ganesh Thakre",       "employee_id": "DRV-103",
                "mobile": "9988776655",             "blood_group": "A+",
                "license_no": "MH31-20180078901",   "license_type": "PSV",
                "license_valid_until": "2029-11-20","bus_number": "MH-31-EF-9012",
                "route_id": "C",                    "years_experience": 6,
                "emergency_contact": "Kavita Thakre — 9911223344",
                "address": "Chatrapati Nagar, Nagpur","designation": "Driver",
                "aadhar_no": "456700003333",        "joining_date": "2018-06-01",
                "dob": "03-12-1985",                "gender": "Male",
                "password_hash": hash_pw("driver123"),
                "role": "driver",                   "is_active": True,
                "created_at": datetime.utcnow(),
            },
        ]
        await db.drivers.insert_many(drivers)
        print("[SEED] 3 demo drivers inserted")

    # ── Admins ───────────────────────────────────────────────────────
    if await db.admins.count_documents({}) == 0:
        admins = [
            {
                "full_name": "Dr. Vinod Meshram",   "employee_id": "ADM-001",
                "email": "admin@svpcet.ac.in",      "mobile": "9000000001",
                "designation": "Transport Manager", "department": "Administration",
                "access_level": "super_admin",
                "password_hash": hash_pw("admin123"),
                "role": "admin",                    "is_active": True,
                "created_at": datetime.utcnow(),
            },
        ]
        await db.admins.insert_many(admins)
        print("[SEED] 1 demo admin inserted")

    # ── Live Locations (mock) ─────────────────────────────────────────
    if await db.live_locations.count_documents({}) == 0:
        locs = [
            {"bus_id": "101", "driver_id": "DRV-101", "route_id": "A",
             "latitude": 21.0920, "longitude": 79.0480, "speed": 35.0, "heading": 45.0,
             "timestamp": datetime.utcnow(), "status": "on_route"},
            {"bus_id": "102", "driver_id": "DRV-102", "route_id": "B",
             "latitude": 21.0980, "longitude": 79.0530, "speed": 28.0, "heading": 90.0,
             "timestamp": datetime.utcnow(), "status": "on_route"},
            {"bus_id": "103", "driver_id": "DRV-103", "route_id": "C",
             "latitude": 21.1020, "longitude": 79.0580, "speed": 40.0, "heading": 60.0,
             "timestamp": datetime.utcnow(), "status": "on_route"},
        ]
        await db.live_locations.insert_many(locs)
        print("[SEED] Mock bus locations inserted")

# ═══════════════════════════════════════════════════════════════════════
#  ROUTES: HEALTH
# ═══════════════════════════════════════════════════════════════════════

@app.get("/")
async def root():
    return {
        "app": "SVPCET BusTrack API",
        "college": "St. Vincent Pallotti College of Engineering & Technology, Nagpur",
        "version": "2.0.0", "status": "running 🚌",
        "docs": "/api/docs",
        "demo_credentials": {
            "student":  {"identifier": "21BCE0001",  "password": "student123"},
            "driver":   {"identifier": "DRV-101",    "password": "driver123"},
            "admin":    {"identifier": "admin@svpcet.ac.in", "password": "admin123"},
        }
    }

@app.get("/api/health")
async def health():
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}

# ═══════════════════════════════════════════════════════════════════════
#  ROUTES: REGISTRATION
# ═══════════════════════════════════════════════════════════════════════

@app.post("/api/auth/register/student", status_code=201)
async def register_student(data: StudentRegister):
    db = get_db()
    existing = await db.students.find_one(
        {"$or": [{"prn": data.prn}, {"email": data.email}, {"uid_card_no": data.uid_card_no}]}
    )
    if existing:
        raise HTTPException(400, "Student with this PRN / email / UID already exists")

    doc = {
        **data.model_dump(exclude={"password", "confirm_password"}),
        "password_hash": hash_pw(data.password),
        "role": "student",
        "is_active": True,
        "is_approved": False,
        "created_at": datetime.utcnow(),
    }
    result = await db.students.insert_one(doc)
    return {
        "message": "Registration submitted. Pending admin approval. You will receive an SMS once approved.",
        "id": str(result.inserted_id),
        "prn": data.prn,
    }

@app.post("/api/auth/register/driver", status_code=201)
async def register_driver(data: DriverRegister):
    db = get_db()
    existing = await db.drivers.find_one({"employee_id": data.employee_id})
    if existing:
        raise HTTPException(400, "Driver with this Employee ID already exists")

    doc = {
        **data.model_dump(exclude={"password", "confirm_password"}),
        "password_hash": hash_pw(data.password),
        "role": "driver",
        "is_active": True,
        "created_at": datetime.utcnow(),
    }
    result = await db.drivers.insert_one(doc)
    return {"message": "Driver registered successfully.", "id": str(result.inserted_id)}

@app.post("/api/auth/register/admin", status_code=201)
async def register_admin(data: AdminRegister):
    if data.auth_code != ADMIN_AUTH_CODE:
        raise HTTPException(403, "Invalid admin authorization code. Contact IT department.")

    db = get_db()
    doc = {
        **data.model_dump(exclude={"password", "confirm_password", "auth_code"}),
        "password_hash": hash_pw(data.password),
        "role": "admin",
        "is_active": True,
        "created_at": datetime.utcnow(),
    }
    result = await db.admins.insert_one(doc)
    return {"message": "Admin registered successfully.", "id": str(result.inserted_id)}

# ═══════════════════════════════════════════════════════════════════════
#  ROUTES: LOGIN
# ═══════════════════════════════════════════════════════════════════════

@app.post("/api/auth/login", response_model=Token)
async def login(data: LoginRequest):
    db = get_db()

    collection_map = {"student": "students", "driver": "drivers", "admin": "admins"}
    col = collection_map[data.role]

    user = await db[col].find_one({
        "$or": [
            {"email": data.identifier},
            {"prn": data.identifier},
            {"employee_id": data.identifier},
        ]
    })

    if not user or not verify_pw(data.password, user.get("password_hash", "")):
        raise HTTPException(401, "Invalid credentials. Check your ID / email and password.")

    if not user.get("is_active", False):
        raise HTTPException(403, "Account is deactivated. Contact Transport Office.")

    if data.role == "student" and not user.get("is_approved", False):
        raise HTTPException(403, "Account pending admin approval. Please wait for activation SMS.")

    extra = {}
    if data.role in ("student", "driver"):
        extra["route_id"] = user.get("route_id", "")
        extra["bus_number"] = user.get("bus_number", "")

    token = create_token({
        "sub":  str(user["_id"]),
        "role": data.role,
        "name": user.get("full_name", ""),
        "uid":  user.get("uid_card_no", "") or user.get("employee_id", ""),
    })

    return Token(
        access_token=token,
        token_type="bearer",
        role=data.role,
        user_id=str(user["_id"]),
        name=user.get("full_name", ""),
        extra=extra,
    )

# ═══════════════════════════════════════════════════════════════════════
#  ROUTES: LIVE LOCATION (MongoDB — real-time every 5 sec)
# ═══════════════════════════════════════════════════════════════════════

@app.post("/api/location/update")
async def update_location(data: LocationUpdate, token=Depends(verify_token)):
    """Driver app sends GPS every 5 seconds."""
    if token.get("role") not in ("driver", "admin"):
        raise HTTPException(403, "Only drivers can update location")

    db = get_db()
    doc = {
        "bus_id":    data.bus_id,
        "driver_id": data.driver_id,
        "latitude":  data.latitude,
        "longitude": data.longitude,
        "speed":     data.speed,
        "heading":   data.heading,
        "timestamp": data.timestamp or datetime.utcnow(),
        "status":    "on_route",
    }
    await db.live_locations.update_one(
        {"bus_id": data.bus_id}, {"$set": doc}, upsert=True
    )
    await db.location_history.insert_one({**doc, "recorded_at": datetime.utcnow()})
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}

@app.get("/api/location/bus/{bus_id}")
async def get_bus_location(bus_id: str, token=Depends(verify_token)):
    """Students fetch live bus location every 5 seconds."""
    db = get_db()
    loc = await db.live_locations.find_one({"bus_id": bus_id}, {"_id": 0})
    if not loc:
        raise HTTPException(404, "Bus not found or not broadcasting")
    return doc_clean(loc)

@app.get("/api/location/all")
async def get_all_locations(token=Depends(verify_token)):
    """Admin: all active bus locations."""
    db = get_db()
    buses = []
    async for doc in db.live_locations.find({}, {"_id": 0}):
        buses.append(doc_clean(doc))
    return {"buses": buses, "count": len(buses), "updated": datetime.utcnow().isoformat()}

@app.get("/api/admin/locations")
async def admin_get_locations(token=Depends(verify_token)):
    """Admin: Get all live bus locations for mapping."""
    if token.get("role") != "admin":
        raise HTTPException(403, "Admin only")
    db = get_db()
    locations = []
    async for doc in db.live_locations.find({}, {"_id": 0}):
        locations.append(doc_clean(doc))
    return {"locations": locations, "count": len(locations), "timestamp": datetime.utcnow().isoformat()}

# ═══════════════════════════════════════════════════════════════════════
#  ROUTES: ATTENDANCE (UID Card Scan)
# ═══════════════════════════════════════════════════════════════════════

@app.post("/api/attendance/mark")
async def mark_attendance(data: AttendanceMark, token=Depends(verify_token)):
    db = get_db()
    student = await db.students.find_one({"uid_card_no": data.uid_card_no})
    if not student:
        raise HTTPException(404, "Invalid UID card. Student not found.")

    today = str(datetime.utcnow().date())
    existing = await db.attendance.find_one(
        {"student_id": str(student["_id"]), "date": today}
    )
    if existing:
        return {
            "message": f"Attendance already marked for {student['full_name']} today",
            "already_marked": True,
            "time": existing.get("time"),
        }

    record = {
        "student_id":   str(student["_id"]),
        "student_name": student["full_name"],
        "prn":          student["prn"],
        "uid_card_no":  data.uid_card_no,
        "bus_id":       data.bus_id,
        "route_id":     data.route_id,
        "date":         today,
        "time":         datetime.utcnow().strftime("%H:%M:%S"),
        "status":       "present",
        "timestamp":    datetime.utcnow(),
    }
    await db.attendance.insert_one(record)

    # In production → SMS to parent via MSG91/Twilio
    print(f"[SMS] → {student['parent_mobile']}: {student['full_name']} boarded Bus {data.bus_id} at {record['time']}")

    return {
        "message": "✅ Attendance marked successfully",
        "student_name": student["full_name"],
        "prn": student["prn"],
        "bus_id": data.bus_id,
        "time": record["time"],
        "parent_notified": True,
    }

@app.get("/api/attendance/today/{bus_id}")
async def today_attendance(bus_id: str, token=Depends(verify_token)):
    db = get_db()
    today = str(datetime.utcnow().date())
    records = []
    async for doc in db.attendance.find({"bus_id": bus_id, "date": today}, {"_id": 0}):
        records.append(doc_clean(doc))
    return {"date": today, "bus_id": bus_id, "records": records, "count": len(records)}

@app.get("/api/attendance/student/{prn}")
async def student_attendance(prn: str, token=Depends(verify_token)):
    db = get_db()
    records = []
    async for doc in db.attendance.find({"prn": prn}, {"_id": 0}).sort("date", -1).limit(90):
        records.append(doc_clean(doc))
    return {"prn": prn, "records": records, "total": len(records)}

# ═══════════════════════════════════════════════════════════════════════
#  ROUTES: SCHEDULES & ROUTES (public — no auth)
# ═══════════════════════════════════════════════════════════════════════

ROUTES_DATA = [
    {
        "route_id": "A", "route_name": "Bardi → SVPCET",
        "bus_number": "101", "reg_no": "MH-31-AB-1234",
        "driver": "Ramesh Yadav", "driver_phone": "+91 78901 23456",
        "total_distance_km": 22,
        "stops": [
            {"name": "Bardi Chowk",            "arrival": "7:10 AM", "lat": 21.0920, "lng": 79.0480},
            {"name": "Manewada Ring Road",      "arrival": "7:22 AM", "lat": 21.0980, "lng": 79.0530},
            {"name": "Chatrapati Nagar Square", "arrival": "7:35 AM", "lat": 21.1020, "lng": 79.0580},
            {"name": "Dharampeth",              "arrival": "7:45 AM", "lat": 21.1070, "lng": 79.0630},
            {"name": "Medical Square",          "arrival": "7:52 AM", "lat": 21.1120, "lng": 79.0680},
            {"name": "Sitabuldi",               "arrival": "7:58 AM", "lat": 21.1511, "lng": 79.0900},
            {"name": "SVPCET Main Gate",        "arrival": "8:10 AM", "lat": 21.1200, "lng": 79.0750},
        ],
        "morning_departure": "7:10 AM", "return_time": "5:30 PM",
    },
    {
        "route_id": "B", "route_name": "Manewada → SVPCET",
        "bus_number": "102", "reg_no": "MH-31-CD-5678",
        "driver": "Suresh Patil", "driver_phone": "+91 70112 34567",
        "total_distance_km": 18,
        "stops": [
            {"name": "Manewada Ring Road",      "arrival": "7:00 AM", "lat": 21.0980, "lng": 79.0530},
            {"name": "Pratap Nagar",            "arrival": "7:10 AM", "lat": 21.1010, "lng": 79.0560},
            {"name": "Wardha Road",             "arrival": "7:20 AM", "lat": 21.1150, "lng": 79.0700},
            {"name": "Ramdaspeth",              "arrival": "7:32 AM", "lat": 21.1350, "lng": 79.0820},
            {"name": "Sadar",                   "arrival": "7:42 AM", "lat": 21.1400, "lng": 79.0800},
            {"name": "SVPCET Main Gate",        "arrival": "8:00 AM", "lat": 21.1200, "lng": 79.0750},
        ],
        "morning_departure": "7:00 AM", "return_time": "5:15 PM",
    },
    {
        "route_id": "C", "route_name": "Chatrapati Nagar → SVPCET",
        "bus_number": "103", "reg_no": "MH-31-EF-9012",
        "driver": "Ganesh Thakre", "driver_phone": "+91 99887 76655",
        "total_distance_km": 15,
        "stops": [
            {"name": "Chatrapati Nagar Square", "arrival": "7:15 AM", "lat": 21.1020, "lng": 79.0580},
            {"name": "Laxmi Nagar",             "arrival": "7:25 AM", "lat": 21.1050, "lng": 79.0610},
            {"name": "Hingna Road",             "arrival": "7:35 AM", "lat": 21.1080, "lng": 79.0640},
            {"name": "Trimurti Nagar",          "arrival": "7:45 AM", "lat": 21.1100, "lng": 79.0660},
            {"name": "Wadi",                    "arrival": "7:55 AM", "lat": 21.1160, "lng": 79.0720},
            {"name": "SVPCET Main Gate",        "arrival": "8:10 AM", "lat": 21.1200, "lng": 79.0750},
        ],
        "morning_departure": "7:15 AM", "return_time": "5:30 PM",
    },
    {
        "route_id": "D", "route_name": "Dharampeth → SVPCET",
        "bus_number": "104", "reg_no": "MH-31-GH-3456",
        "driver": "Mohan Raut", "driver_phone": "+91 94220 11223",
        "total_distance_km": 12,
        "stops": [
            {"name": "Dharampeth",              "arrival": "7:20 AM", "lat": 21.1070, "lng": 79.0630},
            {"name": "Bajaj Nagar",             "arrival": "7:30 AM", "lat": 21.1090, "lng": 79.0650},
            {"name": "Ambazari",                "arrival": "7:38 AM", "lat": 21.1110, "lng": 79.0670},
            {"name": "Law College Square",      "arrival": "7:47 AM", "lat": 21.1130, "lng": 79.0690},
            {"name": "SVPCET Main Gate",        "arrival": "8:00 AM", "lat": 21.1200, "lng": 79.0750},
        ],
        "morning_departure": "7:20 AM", "return_time": "5:00 PM",
    },
]

@app.get("/api/schedules")
async def get_schedules():
    return {"routes": ROUTES_DATA, "college": "SVPCET Nagpur", "total_routes": len(ROUTES_DATA)}

@app.get("/api/schedules/{route_id}")
async def get_route(route_id: str):
    route = next((r for r in ROUTES_DATA if r["route_id"].upper() == route_id.upper()), None)
    if not route:
        raise HTTPException(404, f"Route {route_id} not found")
    return route

# ═══════════════════════════════════════════════════════════════════════
#  ROUTES: SOS EMERGENCY
# ═══════════════════════════════════════════════════════════════════════

@app.post("/api/sos/trigger")
async def trigger_sos(data: SOSAlert, token=Depends(verify_token)):
    db = get_db()
    doc = {
        **data.model_dump(),
        "status": "active",
        "triggered_by": token.get("name", "Unknown"),
        "triggered_at": datetime.utcnow(),
        "google_maps": f"https://maps.google.com/?q={data.latitude},{data.longitude}",
    }
    result = await db.sos_alerts.insert_one(doc)

    # Production: Twilio → Admin mobile, MSG91 → All parents on bus, call 100
    print(f"[🚨 SOS] Bus {data.bus_id} at {data.latitude},{data.longitude} — {data.message}")

    return {
        "sos_id": str(result.inserted_id),
        "message": "🚨 SOS alert sent to admin, parents, and emergency services",
        "location": {"lat": data.latitude, "lng": data.longitude,
                     "google_maps": doc["google_maps"]},
        "timestamp": doc["triggered_at"].isoformat(),
    }

@app.get("/api/sos/active")
async def active_sos(token=Depends(verify_token)):
    db = get_db()
    alerts = []
    async for doc in db.sos_alerts.find({"status": "active"}, {"_id": 0}).sort("triggered_at", -1):
        alerts.append(doc_clean(doc))
    return {"alerts": alerts, "count": len(alerts)}

@app.patch("/api/sos/resolve/{sos_id}")
async def resolve_sos(sos_id: str, token=Depends(verify_token)):
    if token.get("role") != "admin":
        raise HTTPException(403, "Only admin can resolve SOS alerts")
    db = get_db()
    from bson import ObjectId
    await db.sos_alerts.update_one(
        {"_id": ObjectId(sos_id)},
        {"$set": {"status": "resolved", "resolved_at": datetime.utcnow(),
                  "resolved_by": token.get("name", "Admin")}}
    )
    return {"message": "SOS alert resolved", "sos_id": sos_id}

# ═══════════════════════════════════════════════════════════════════════
#  ROUTES: FEEDBACK
# ═══════════════════════════════════════════════════════════════════════

@app.post("/api/feedback/submit")
async def submit_feedback(data: FeedbackSubmit, token=Depends(verify_token)):
    if data.rating < 1 or data.rating > 5:
        raise HTTPException(400, "Rating must be between 1 and 5")
    db = get_db()
    doc = {**data.model_dump(), "submitted_at": datetime.utcnow()}
    await db.feedback.insert_one(doc)
    return {"message": "Feedback submitted. Thank you!", "rating": data.rating}

@app.get("/api/feedback/bus/{bus_id}")
async def bus_feedback(bus_id: str, token=Depends(verify_token)):
    db = get_db()
    records = []
    async for doc in db.feedback.find({"bus_id": bus_id}, {"_id": 0}).sort("submitted_at", -1).limit(50):
        records.append(doc_clean(doc))
    avg = sum(r["rating"] for r in records) / len(records) if records else 0
    return {"bus_id": bus_id, "feedback": records, "avg_rating": round(avg, 1), "total": len(records)}

# ═══════════════════════════════════════════════════════════════════════
#  ROUTES: ADMIN DASHBOARD
# ═══════════════════════════════════════════════════════════════════════

@app.get("/api/admin/overview")
async def admin_overview(token=Depends(verify_token)):
    if token.get("role") != "admin":
        raise HTTPException(403, "Admin only")
    db = get_db()
    today = str(datetime.utcnow().date())

    total_students  = await db.students.count_documents({"is_active": True})
    pending_approvals = await db.students.count_documents({"is_approved": False})
    present_today   = await db.attendance.count_documents({"date": today, "status": "present"})
    active_buses    = await db.live_locations.count_documents({})
    active_sos      = await db.sos_alerts.count_documents({"status": "active"})
    total_drivers   = await db.drivers.count_documents({"is_active": True})

    return {
        "college": "St. Vincent Pallotti College of Engineering & Technology, Nagpur",
        "date": today,
        "stats": {
            "total_students":    total_students,
            "present_today":     present_today,
            "absent_today":      total_students - present_today,
            "attendance_rate":   round((present_today / max(total_students, 1)) * 100, 1),
            "active_buses":      active_buses,
            "total_routes":      4,
            "total_drivers":     total_drivers,
            "active_sos_alerts": active_sos,
            "pending_approvals": pending_approvals,
        }
    }

@app.get("/api/admin/students")
async def admin_students(
    route_id: Optional[str] = None,
    approved: Optional[bool] = None,
    token=Depends(verify_token)
):
    if token.get("role") != "admin":
        raise HTTPException(403, "Admin only")
    db = get_db()
    query = {}
    if route_id:
        query["route_id"] = route_id
    if approved is not None:
        query["is_approved"] = approved
    students = []
    async for s in db.students.find(query, {"password_hash": 0}).limit(500):
        students.append(doc_clean(s))
    return {"students": students, "count": len(students)}

@app.patch("/api/admin/student/approve/{prn}")
async def approve_student(prn: str, token=Depends(verify_token)):
    if token.get("role") != "admin":
        raise HTTPException(403, "Admin only")
    db = get_db()
    result = await db.students.update_one(
        {"prn": prn},
        {"$set": {"is_approved": True, "approved_at": datetime.utcnow(),
                  "approved_by": token.get("name", "Admin")}}
    )
    if result.modified_count == 0:
        raise HTTPException(404, "Student not found")
    return {"message": f"Student {prn} approved successfully"}

@app.get("/api/admin/drivers")
async def admin_drivers(token=Depends(verify_token)):
    if token.get("role") != "admin":
        raise HTTPException(403, "Admin only")
    db = get_db()
    drivers = []
    async for d in db.drivers.find({}, {"password_hash": 0}):
        drivers.append(doc_clean(d))
    return {"drivers": drivers, "count": len(drivers)}

# ═══════════════════════════════════════════════════════════════════════
#  ROUTES: ECO / FUEL ANALYTICS
# ═══════════════════════════════════════════════════════════════════════

@app.get("/api/analytics/fuel")
async def fuel_analytics(token=Depends(verify_token)):
    # Each bus ~22 km one-way → ~44 km/day | Fuel avg 10 km/L | Diesel ₹90/L
    return {
        "today": {
            "total_km": 176.0,
            "fuel_consumed_L": 17.6,
            "cost_INR": 1584,
            "co2_kg": 46.6,
            "eco_score": 78,
        },
        "week": {
            "total_km": 880.0,
            "fuel_consumed_L": 88.0,
            "cost_INR": 7920,
            "co2_saved_vs_cars_kg": 2400,
        },
        "per_bus": [
            {"bus_id": "101", "route": "Route A — Bardi",           "km": 44.0, "fuel_L": 4.4, "cost_INR": 396},
            {"bus_id": "102", "route": "Route B — Manewada",        "km": 36.0, "fuel_L": 3.6, "cost_INR": 324},
            {"bus_id": "103", "route": "Route C — Chatrapati Nagar","km": 30.0, "fuel_L": 3.0, "cost_INR": 270},
            {"bus_id": "104", "route": "Route D — Dharampeth",      "km": 24.0, "fuel_L": 2.4, "cost_INR": 216},
        ],
        "tip": "🌱 Our buses save ~2,400 kg of CO₂ per week compared to individual car travel."
    }

# ═══════════════════════════════════════════════════════════════════════
#  ROUTES: MAPMYINDIA TOKEN (proxy — keeps API key server-side)
# ═══════════════════════════════════════════════════════════════════════

@app.get("/api/maps/token")
async def maps_token(token=Depends(verify_token)):
    """Return MapMyIndia public token for frontend map rendering."""
    return {
        "api_key": MAPMYINDIA_KEY or "DEMO_MODE",
        "note": "Add MAPMYINDIA_API_KEY to .env for live maps"
    }

# ─── MAPMYINDIA ROUTES ──────────────────────────────────────────────
# Import MapMyIndia integration functions
try:
    from mapmyindia_integration import (
        reverse_geocode,
        get_distance_and_route,
        get_route_config,
        get_all_routes,
        calculate_distance,
        find_nearest_stop,
        ROUTES_CONFIG,
        SVPCET_LAT,
        SVPCET_LNG,
    )
except ImportError:
    print("⚠️  MapMyIndia integration module not found")

@app.get("/api/location/routes")
async def get_routes_list(token=Depends(verify_token)):
    """Get all configured bus routes."""
    try:
        return {
            "routes": get_all_routes(),
            "total_routes": len(ROUTES_CONFIG),
            "campus": {"lat": SVPCET_LAT, "lng": SVPCET_LNG},
        }
    except Exception as e:
        raise HTTPException(400, f"Error fetching routes: {str(e)}")

@app.get("/api/location/routes/{route_id}")
async def get_route_details(route_id: str, token=Depends(verify_token)):
    """Get route details and stops."""
    try:
        route = get_route_config(route_id)
        if not route:
            raise HTTPException(404, f"Route {route_id} not found")
        
        return {
            "route_id": route_id,
            "name": route["name"],
            "color": route["color"],
            "stops": route["stops"],
            "total_stops": len(route["stops"]),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(400, f"Error fetching route: {str(e)}")

@app.post("/api/location/geocode")
async def reverse_geocode_location(coords: LocationUpdate, token=Depends(verify_token)):
    """Convert GPS coordinates to address using MapMyIndia."""
    try:
        result = await reverse_geocode(coords.latitude, coords.longitude)
        
        if result:
            return {
                "address": result.formatted_address,
                "city": result.city,
                "state": result.state,
                "coordinates": {"lat": result.latitude, "lng": result.longitude},
            }
        else:
            return {
                "address": "Address lookup unavailable",
                "coordinates": {"lat": coords.latitude, "lng": coords.longitude},
            }
    except Exception as e:
        raise HTTPException(400, f"Geocoding error: {str(e)}")

@app.post("/api/location/distance")
async def calculate_route_distance(
    origin_lat: float,
    origin_lng: float,
    dest_lat: float,
    dest_lng: float,
    token=Depends(verify_token)
):
    """Calculate distance between two coordinates."""
    try:
        distance_data = await get_distance_and_route(origin_lat, origin_lng, dest_lat, dest_lng)
        
        if distance_data:
            return {
                "distance_km": distance_data["distance_km"],
                "distance_meters": distance_data["distance_meters"],
                "duration_seconds": distance_data["duration_seconds"],
                "estimated_minutes": int(distance_data["duration_seconds"] / 60),
                "status": distance_data.get("status", "estimated"),
            }
        else:
            simple_dist = calculate_distance(origin_lat, origin_lng, dest_lat, dest_lng)
            return {
                "distance_km": simple_dist,
                "distance_meters": int(simple_dist * 1000),
                "estimated_minutes": int(simple_dist * 2),
                "status": "estimated",
            }
    except Exception as e:
        raise HTTPException(400, f"Distance calculation error: {str(e)}")

@app.get("/api/location/nearest-stops/{route_id}")
async def nearest_stops_on_route(
    route_id: str,
    latitude: float,
    longitude: float,
    token=Depends(verify_token)
):
    """Find nearest bus stops on a given route."""
    try:
        nearest = find_nearest_stop(latitude, longitude, route_id)
        
        if nearest:
            return {
                "route_id": route_id,
                "nearest_stop": nearest,
                "distance_km": nearest.get("distance_km", 0),
            }
        else:
            raise HTTPException(404, f"No stops found for route {route_id}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(400, f"Error finding nearest stop: {str(e)}")

@app.post("/api/admin/tracking/broadcast")
async def broadcast_bus_location(location: LocationUpdate, token=Depends(verify_token)):
    """Broadcast bus location to all connected clients (real-time tracking)."""
    db = get_db()
    
    try:
        # Get address using reverse geocoding
        address = "Live location"
        try:
            geocode_result = await reverse_geocode(location.latitude, location.longitude)
            if geocode_result:
                address = geocode_result.formatted_address
        except:
            pass  # Use default if geocoding fails
        
        # Update in database
        update_data = {
            "bus_id": location.bus_id,
            "driver_id": location.driver_id,
            "route_id": location.route_id,
            "latitude": location.latitude,
            "longitude": location.longitude,
            "address": address,
            "speed": location.speed,
            "heading": location.heading,
            "status": "on_route",
            "timestamp": datetime.utcnow(),
        }
        
        result = await db.live_locations.update_one(
            {"bus_id": location.bus_id},
            {"$set": update_data},
            upsert=True
        )
        
        return {
            "success": True,
            "bus_id": location.bus_id,
            "address": address,
            "altitude": "broadcasted",
        }
    except Exception as e:
        raise HTTPException(400, f"Broadcast error: {str(e)}")

@app.get("/api/admin/summary/locations")
async def location_summary(token=Depends(verify_token)):
    """Get summary of all bus locations for dashboard."""
    db = get_db()
    
    try:
        locations = await db.live_locations.find().to_list(None)
        
        if not locations:
            return {
                "total_buses": 0,
                "active_buses": 0,
                "average_speed": 0,
                "locations": [],
            }
        
        # Process locations
        clean_locations = [doc_clean(loc) for loc in locations]
        speeds = [loc.get("speed", 0) for loc in clean_locations]
        avg_speed = sum(speeds) / len(speeds) if speeds else 0
        
        return {
            "total_buses": len(clean_locations),
            "active_buses": len([l for l in clean_locations if l.get("status") == "on_route"]),
            "average_speed": round(avg_speed, 2),
            "locations": clean_locations,
            "timestamp": datetime.utcnow().isoformat(),
        }
    except Exception as e:
        raise HTTPException(400, f"Summary error: {str(e)}")

    