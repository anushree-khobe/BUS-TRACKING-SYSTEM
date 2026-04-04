@echo off
REM ═══════════════════════════════════════════════════════════════════════════════
REM SVPCET BusTrack — Quick Start for Windows
REM Double-click this file to run the entire project
REM ═══════════════════════════════════════════════════════════════════════════════

cls
echo.
echo ╔═══════════════════════════════════════════════════════════════════════════╗
echo ║                   🚌 SVPCET BusTrack - Complete Project                   ║
echo ║   St. Vincent Pallotti College of Engineering ^& Technology, Nagpur        ║
echo ╚═══════════════════════════════════════════════════════════════════════════╝
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ✗ Python is not installed or not in PATH
    echo Please install Python from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] Python found ✓
echo.

REM Check if MongoDB is running
REM Try to connect to MongoDB
mongosh --version >nul 2>&1
if errorlevel 1 (
    echo ⚠  Warning: MongoDB might not be installed or not in PATH
    echo.
)

echo [2/4] Preparing to start servers...
echo.

REM Start Backend
echo 📡 Starting Backend API Server (FastAPI)...
echo    Location: %CD%\backend
echo    Command: python -m uvicorn main:app --reload --port 8000
echo.
start "SVPCET BusTrack - Backend (FastAPI)" cmd /k "cd backend && python -m uvicorn main:app --reload --port 8000"

timeout /t 3 /nobreak

REM Start Frontend
echo.
echo 🌐 Starting Frontend Web Server...
echo    Location: %CD%\frontend
echo    Command: python -m http.server 5000
echo.
start "SVPCET BusTrack - Frontend Server" cmd /k "cd frontend && python -m http.server 5000"

timeout /t 2 /nobreak

REM Open in Browser
echo.
echo 🌍 Opening application in default browser...
timeout /t 2 /nobreak

start http://localhost:5000

REM Show final message
cls
echo.
echo ╔═══════════════════════════════════════════════════════════════════════════╗
echo ║                        🚀 PROJECT IS RUNNING 🚀                           ║
echo ╠═══════════════════════════════════════════════════════════════════════════╣
echo ║                                                                           ║
echo ║  🌐 Frontend (Web Interface)                                              ║
echo ║     → http://localhost:5000                                              ║
echo ║                                                                           ║
echo ║  🔌 Backend API (FastAPI)                                                 ║
echo ║     → http://localhost:8000                                              ║
echo ║     → API Docs: http://localhost:8000/api/docs                           ║
echo ║     → ReDoc: http://localhost:8000/api/redoc                             ║
echo ║                                                                           ║
echo ║  📊 Default Credentials:                                                  ║
echo ║                                                                           ║
echo ║     STUDENT:  21BCE0001  /  student123                                    ║
echo ║     DRIVER:   DRV-101    /  driver123                                     ║
echo ║     ADMIN:    admin@svpcet.ac.in  /  admin123                             ║
echo ║                                                                           ║
echo ║  ⚙️  Configuration:                                                        ║
echo ║     • Backend Port: 8000                                                  ║
echo ║     • Frontend Port: 5000                                                 ║
echo ║     • MongoDB: mongodb://localhost:27017                                  ║
echo ║     • Database: svpcet_bustrack                                           ║
echo ║                                                                           ║
echo ║  💡 Important Notes:                                                      ║
echo ║     1. Two new windows will open for Backend and Frontend servers         ║
echo ║     2. First window shows backend logs and API status                     ║
echo ║     3. Second window shows frontend server logs                           ║
echo ║     4. Application will open automatically in your default browser        ║
echo ║     5. Close windows to stop servers (or press Ctrl+C in each)            ║
echo ║     6. Ensure MongoDB is running on your system                           ║
echo ║                                                                           ║
echo ║  🆘 Troubleshooting:                                                       ║
echo ║     • If frontend doesn't load, manually visit: http://localhost:5000    ║
echo ║     • If you see "Connection refused", wait 5 seconds and refresh        ║
echo ║     • Check SETUP_GUIDE.md for detailed troubleshooting                   ║
echo ║                                                                           ║
echo ╚═══════════════════════════════════════════════════════════════════════════╝
echo.
echo Press any key to close this window...
pause >nul
