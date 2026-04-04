#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════════════════════
# SVPCET BusTrack — Complete Project Startup
# Starts both Backend (FastAPI) and Frontend (HTTP Server)
# ═══════════════════════════════════════════════════════════════════════════════

import os
import sys
import subprocess
import time
import platform
from pathlib import Path

# ─── CONFIGURATION ──────────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).parent
BACKEND_DIR = PROJECT_ROOT / "backend"
FRONTEND_DIR = PROJECT_ROOT / "frontend"

BACKEND_PORT = 8000
FRONTEND_PORT = 5000

# ─────────────────────────────────────────────────────────────────────────────
def print_banner():
    banner = """
    ╔═══════════════════════════════════════════════════════════════════════════╗
    ║                   🚌 SVPCET BusTrack - Complete Project                   ║
    ║   St. Vincent Pallotti College of Engineering & Technology, Nagpur        ║
    ╚═══════════════════════════════════════════════════════════════════════════╝
    """
    print(banner)

def print_progress(step, message):
    print(f"[{step}] {message}")

def check_dependencies():
    """Check if required packages are installed"""
    print_progress("1/4", "Checking dependencies...")
    
    try:
        import fastapi
        import uvicorn
        print("  ✓ FastAPI and Uvicorn installed")
    except ImportError as e:
        print(f"  ✗ Missing backend dependencies: {e}")
        print("  Install with: pip install fastapi uvicorn")
        return False
    
    return True

def start_backend():
    """Start FastAPI backend server"""
    print_progress("2/4", f"Starting Backend (FastAPI) on http://localhost:{BACKEND_PORT}")
    
    if not BACKEND_DIR.exists():
        print(f"  ✗ Backend directory not found: {BACKEND_DIR}")
        return None
    
    try:
        # Start uvicorn in background
        if platform.system() == "Windows":
            cmd = [sys.executable, "-m", "uvicorn", "main:app", "--reload", f"--port", str(BACKEND_PORT)]
            process = subprocess.Popen(
                cmd,
                cwd=str(BACKEND_DIR),
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
        else:
            cmd = [sys.executable, "-m", "uvicorn", "main:app", "--reload", f"--port", str(BACKEND_PORT)]
            process = subprocess.Popen(
                cmd,
                cwd=str(BACKEND_DIR),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        
        print("  ✓ Backend process started (PID: {})".format(process.pid))
        time.sleep(3)  # Wait for server to start
        return process
    except Exception as e:
        print(f"  ✗ Failed to start backend: {e}")
        return None

def start_frontend():
    """Start simple HTTP server for frontend"""
    print_progress("3/4", f"Starting Frontend Server on http://localhost:{FRONTEND_PORT}")
    
    if not FRONTEND_DIR.exists():
        print(f"  ✗ Frontend directory not found: {FRONTEND_DIR}")
        return None
    
    try:
        # Create simple HTTP server
        http_server_script = """
import http.server
import socketserver
import os
import webbrowser
from pathlib import Path

os.chdir(r'{frontend_dir}')

Handler = http.server.SimpleHTTPRequestHandler
PORT = {port}

with socketserver.TCPServer(("", PORT), Handler) as httpd:
    print(f"Frontend Server running at http://localhost:{{PORT}}")
    print(f"Opening in browser...")
    
    # Try to open in default browser
    try:
        webbrowser.open(f"http://localhost:{{PORT}}")
    except:
        pass
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\\nFrontend server stopped")
""".format(frontend_dir=str(FRONTEND_DIR), port=FRONTEND_PORT)
        
        if platform.system() == "Windows":
            process = subprocess.Popen(
                [sys.executable, "-c", http_server_script],
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
        else:
            process = subprocess.Popen(
                [sys.executable, "-c", http_server_script],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        
        print("  ✓ Frontend server process started (PID: {})".format(process.pid))
        time.sleep(2)
        return process
    except Exception as e:
        print(f"  ✗ Failed to start frontend: {e}")
        return None

def print_startup_info():
    """Print startup information and instructions"""
    print_progress("4/4", "Startup Complete! 🎉")
    
    info = f"""
    ╔═══════════════════════════════════════════════════════════════════════════╗
    ║                        🚀 PROJECT IS RUNNING 🚀                           ║
    ╠═══════════════════════════════════════════════════════════════════════════╣
    ║                                                                           ║
    ║  🌐 Frontend (Web Interface)                                              ║
    ║     → http://localhost:{FRONTEND_PORT}                                          ║
    ║                                                                           ║
    ║  🔌 Backend API (FastAPI)                                                 ║
    ║     → http://localhost:{BACKEND_PORT}                                         ║
    ║     → API Docs: http://localhost:{BACKEND_PORT}/api/docs                    ║
    ║     → ReDoc: http://localhost:{BACKEND_PORT}/api/redoc                      ║
    ║                                                                           ║
    ║  📊 Default Credentials:                                                  ║
    ║     ┌─ STUDENT ────────────────────────────────────────────┐              ║
    ║     │ Identifier: 21BCE0001  |  Password: student123        │              ║
    ║     └────────────────────────────────────────────────────────┘              ║
    ║     ┌─ DRIVER ──────────────────────────────────────────────┐              ║
    ║     │ Identifier: DRV-101    |  Password: driver123         │              ║
    ║     └────────────────────────────────────────────────────────┘              ║
    ║     ┌─ ADMIN ───────────────────────────────────────────────┐              ║
    ║     │ Identifier: admin@svpcet.ac.in  |  Password: admin123 │              ║
    ║     └────────────────────────────────────────────────────────┘              ║
    ║                                                                           ║
    ║  ⚙️  Configuration:                                                        ║
    ║     • Backend Port: {BACKEND_PORT}                                              ║
    ║     • Frontend Port: {FRONTEND_PORT}                                             ║
    ║     • MongoDB: mongodb://localhost:27017                                  ║
    ║     • Database: svpcet_bustrack                                           ║
    ║                                                                           ║
    ║  📁 Project Structure:                                                     ║
    ║     • Backend:  {BACKEND_DIR}                    ║
    ║     • Frontend: {FRONTEND_DIR}                   ║
    ║                                                                           ║
    ║  📌 Important:                                                             ║
    ║     1. Both servers are running in separate windows                       ║
    ║     2. Close either window to stop that server                            ║
    ║     3. Press Ctrl+C to stop the servers                                   ║
    ║     4. Ensure MongoDB is running locally                                  ║
    ║                                                                           ║
    ╚═══════════════════════════════════════════════════════════════════════════╝
    """
    print(info)

def main():
    print_banner()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Start servers
    backend_process = start_backend()
    frontend_process = start_frontend()
    
    if not backend_process or not frontend_process:
        print("\n  ✗ Failed to start one or more services")
        if backend_process:
            backend_process.terminate()
        if frontend_process:
            frontend_process.terminate()
        sys.exit(1)
    
    # Print startup info
    print_startup_info()
    
    # Keep processes running
    try:
        print("\n💡 Press Ctrl+C to stop all servers\n")
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down servers...")
        backend_process.terminate()
        frontend_process.terminate()
        time.sleep(2)
        print("✅ All servers stopped")
        sys.exit(0)

if __name__ == "__main__":
    main()
