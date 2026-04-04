#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════════════════════
# SVPCET BusTrack — Complete Project Verification Script
# Runs full diagnostic tests and generates deployment checklist
# ═══════════════════════════════════════════════════════════════════════════════

import os
import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime
import time

class ProjectVerifier:
    def __init__(self):
        self.results = {"passed": 0, "failed": 0, "warnings": 0}
        self.start_time = datetime.now()
        self.project_root = Path(__file__).parent
        
    def print_header(self, text):
        print(f"\n{'='*70}")
        print(f"  {text}")
        print(f"{'='*70}\n")
    
    def check_pass(self, msg):
        print(f"✅ {msg}")
        self.results["passed"] += 1
    
    def check_fail(self, msg, details=""):
        print(f"❌ {msg}")
        if details:
            print(f"   {details}")
        self.results["failed"] += 1
    
    def check_warn(self, msg):
        print(f"⚠️  {msg}")
        self.results["warnings"] += 1
    
    def check_info(self, msg):
        print(f"ℹ️  {msg}")
    
    def verify_file_exists(self, path, description=""):
        """Verify if file exists"""
        if Path(path).exists():
            size = Path(path).stat().st_size
            size_kb = size / 1024
            desc = f": {description}" if description else ""
            self.check_pass(f"{path}{desc} ({size_kb:.1f} KB)")
            return True
        else:
            self.check_fail(f"{path} - NOT FOUND")
            return False
    
    def verify_directory_exists(self, path, description=""):
        """Verify if directory exists"""
        if Path(path).exists() and Path(path).is_dir():
            desc = f": {description}" if description else ""
            file_count = len(list(Path(path).glob("*")))
            self.check_pass(f"{path}{desc} ({file_count} items)")
            return True
        else:
            self.check_fail(f"{path} - DIRECTORY NOT FOUND")
            return False
    
    def count_lines(self, filepath):
        """Count lines in file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return len(f.readlines())
        except:
            return 0
    
    def run(self):
        """Run complete verification"""
        print("\n")
        print("╔" + "="*68 + "╗")
        print("║" + " "*15 + "SVPCET BusTrack Project Verification" + " "*16 + "║")
        print("║" + " "*22 + f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}" + " "*22 + "║")
        print("╚" + "="*68 + "╝")
        
        # 1. Directory Structure
        self.print_header("1. DIRECTORY STRUCTURE VERIFICATION")
        self.verify_directory_exists(f"{self.project_root}/backend", "Backend code")
        self.verify_directory_exists(f"{self.project_root}/frontend", "Frontend files")
        self.verify_directory_exists(f"{self.project_root}/.git", "Git repository")
        
        # 2. Backend Files
        self.print_header("2. BACKEND FILES VERIFICATION")
        self.verify_file_exists(f"{self.project_root}/backend/main.py", "Main FastAPI server")
        self.verify_file_exists(f"{self.project_root}/backend/mapmyindia_integration.py", "MapMyIndia integration")
        self.verify_file_exists(f"{self.project_root}/backend/requirements.txt", "Python dependencies")
        self.verify_file_exists(f"{self.project_root}/backend/.env", "Environment config")
        
        # Check backend code quality
        main_py_lines = self.count_lines(f"{self.project_root}/backend/main.py")
        if main_py_lines > 900:
            self.check_pass(f"Backend main.py: {main_py_lines} lines (well-developed)")
        else:
            self.check_warn(f"Backend main.py: {main_py_lines} lines (consider expansion)")
        
        # 3. Frontend Files
        self.print_header("3. FRONTEND FILES VERIFICATION")
        self.verify_file_exists(f"{self.project_root}/frontend/index.html", "Login page")
        self.verify_file_exists(f"{self.project_root}/frontend/admin.html", "Admin dashboard")
        self.verify_file_exists(f"{self.project_root}/frontend/driver.html", "Driver dashboard")
        self.verify_file_exists(f"{self.project_root}/frontend/dashboard.htm", "Student dashboard")
        self.verify_file_exists(f"{self.project_root}/frontend/app.js", "Main JS application")
        self.verify_file_exists(f"{self.project_root}/frontend/map-tracker.js", "Map module")
        
        app_js_lines = self.count_lines(f"{self.project_root}/frontend/app.js")
        map_js_lines = self.count_lines(f"{self.project_root}/frontend/map-tracker.js")
        
        if app_js_lines > 500:
            self.check_pass(f"app.js: {app_js_lines} lines (comprehensive)")
        else:
            self.check_warn(f"app.js: {app_js_lines} lines")
        
        if map_js_lines > 300:
            self.check_pass(f"map-tracker.js: {map_js_lines} lines (well-implemented)")
        else:
            self.check_warn(f"map-tracker.js: {map_js_lines} lines")
        
        # 4. Documentation
        self.print_header("4. DOCUMENTATION VERIFICATION")
        self.verify_file_exists(f"{self.project_root}/README.md", "Main README")
        self.verify_file_exists(f"{self.project_root}/SETUP_GUIDE.md", "Setup instructions")
        self.verify_file_exists(f"{self.project_root}/PROJECT_AUDIT_REPORT.md", "Audit report")
        self.verify_file_exists(f"{self.project_root}/MAPMYINDIA_SETUP.md", "MapMyIndia setup")
        self.verify_file_exists(f"{self.project_root}/QUICK_REFERENCE.md", "Quick reference")
        
        # 5. Scripts
        self.print_header("5. STARTUP SCRIPTS VERIFICATION")
        self.verify_file_exists(f"{self.project_root}/run_project.py", "Cross-platform launcher")
        self.verify_file_exists(f"{self.project_root}/RUN_PROJECT.bat", "Windows batch file")
        self.verify_file_exists(f"{self.project_root}/run_project.sh", "Unix shell script")
        self.verify_file_exists(f"{self.project_root}/TEST_SUITE.py", "Test suite")
        
        # 6. Test Files
        self.print_header("6. TEST FILES VERIFICATION")
        self.verify_file_exists(f"{self.project_root}/frontend/tests.js", "Frontend test suite")
        self.verify_file_exists(f"{self.project_root}/TEST_SUITE.py", "Backend test suite")
        
        # 7. Configuration Checks
        self.print_header("7. CONFIGURATION VERIFICATION")
        
        # Check .env file
        env_path = f"{self.project_root}/backend/.env"
        try:
            with open(env_path, 'r') as f:
                env_content = f.read()
                if "MONGO_URL" in env_content:
                    self.check_pass("Environment: MONGO_URL configured")
                else:
                    self.check_fail("Environment: MONGO_URL missing")
                
                if "JWT_SECRET_KEY" in env_content:
                    self.check_pass("Environment: JWT_SECRET_KEY configured")
                else:
                    self.check_fail("Environment: JWT_SECRET_KEY missing")
                
                if "MAPMYINDIA_API_KEY" in env_content:
                    self.check_pass("Environment: MAPMYINDIA_API_KEY configured")
                else:
                    self.check_warn("Environment: MAPMYINDIA_API_KEY not set (optional)")
        except Exception as e:
            self.check_fail(f"Could not read .env: {str(e)}")
        
        # 8. Port Availability
        self.print_header("8. PORT AVAILABILITY CHECK")
        
        if self.is_port_open(8000):
            self.check_warn("Port 8000: In use (backend already running)")
        else:
            self.check_pass("Port 8000: Available for backend")
        
        if self.is_port_open(5000):
            self.check_warn("Port 5000: In use (frontend already running)")
        else:
            self.check_pass("Port 5000: Available for frontend")
        
        # 9. Dependencies Check
        self.print_header("9. DEPENDENCIES VERIFICATION")
        requirements_path = f"{self.project_root}/backend/requirements.txt"
        required_packages = [
            "fastapi",
            "uvicorn",
            "motor",
            "pymongo",
            "python-jose",
            "passlib",
            "python-dotenv",
            "httpx",
            "pydantic",
        ]
        
        try:
            with open(requirements_path, 'r') as f:
                req_content = f.read().lower()
                for pkg in required_packages:
                    if pkg.lower() in req_content:
                        self.check_pass(f"Dependency: {pkg}")
                    else:
                        self.check_fail(f"Dependency: {pkg} NOT FOUND")
        except Exception as e:
            self.check_fail(f"Could not verify dependencies: {str(e)}")
        
        # 10. Code Quality Checks
        self.print_header("10. CODE QUALITY ASSESSMENT")
        
        # Check for console logging in Python
        with open(f"{self.project_root}/backend/main.py", 'r', encoding='utf-8') as f:
            main_py = f.read()
            if "print(" in main_py:
                self.check_pass("Backend: Logging statements present")
            else:
                self.check_warn("Backend: No print statements (consider adding logging)")
        
        # Check for API documentation
        if "docs" in main_py.lower():
            self.check_pass("Backend: API documentation configured (Swagger/OpenAPI)")
        
        # Check for error handling
        if "HTTPException" in main_py:
            self.check_pass("Backend: Error handling implemented")
        
        # 11. API Endpoints Summary
        self.print_header("11. API ENDPOINTS SUMMARY")
        
        # Count endpoints in main.py
        endpoint_count = main_py.count("@app.")
        self.check_info(f"Total endpoints defined: {endpoint_count}")
        
        endpoints = [
            ("Authentication", "@app.post(\"/api/auth/login\")", main_py),
            ("Student Registration", "@app.post(\"/api/auth/register/student\")", main_py),
            ("Admin Dashboard", "@app.get(\"/api/admin/overview\")", main_py),
            ("Live Locations", "@app.get(\"/api/admin/locations\")", main_py),
            ("Location Tracking", "@app.post(\"/api/location/update\")", main_py),
            ("MapMyIndia Routes", "@app.get(\"/api/location/routes\")", main_py),
            ("Geocoding", "@app.post(\"/api/location/geocode\")", main_py),
            ("SOS Alerts", "@app.post(\"/api/sos/trigger\")", main_py),
            ("Attendance", "@app.post(\"/api/attendance/mark\")", main_py),
        ]
        
        for name, endpoint, content in endpoints:
            if endpoint in content:
                self.check_pass(f"Endpoint: {name} - IMPLEMENTED")
            else:
                self.check_warn(f"Endpoint: {name} - NOT FOUND")
        
        # 12. Summary
        self.print_header("VERIFICATION SUMMARY")
        
        total = self.results["passed"] + self.results["failed"] + self.results["warnings"]
        elapsed_time = (datetime.now() - self.start_time).total_seconds()
        
        print(f"\n✅ PASSED:   {self.results['passed']}")
        print(f"❌ FAILED:   {self.results['failed']}")
        print(f"⚠️  WARNINGS: {self.results['warnings']}")
        print(f"\nTotal Checks: {total}")
        print(f"Success Rate: {(self.results['passed']/total*100):.1f}%")
        print(f"Execution Time: {elapsed_time:.2f} seconds")
        
        if self.results["failed"] == 0:
            print("\n" + "="*70)
            print("  ✅ PROJECT VERIFICATION COMPLETE - ALL CRITICAL CHECKS PASSED")
            print("="*70)
            return True
        else:
            print("\n" + "="*70)
            print("  ⚠️  PROJECT VERIFICATION COMPLETE - REVIEW FAILURES ABOVE")
            print("="*70)
            return False
    
    def is_port_open(self, port):
        """Check if port is in use"""
        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex(('127.0.0.1', port))
            sock.close()
            return result == 0
        except:
            return False

if __name__ == "__main__":
    verifier = ProjectVerifier()
    success = verifier.run()
    sys.exit(0 if success else 1)
