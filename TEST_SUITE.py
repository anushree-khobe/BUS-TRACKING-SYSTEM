#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════════════════════
# SVPCET BusTrack — Comprehensive Test Suite
# Tests all API endpoints, authentication, and functionality
# ═══════════════════════════════════════════════════════════════════════════════

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000/api"
FRONTEND_URL = "http://localhost:5000"

# Colors for output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'

def test_section(title):
    """Print section header"""
    print(f"\n{Colors.BLUE}{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}{Colors.RESET}\n")

def test_pass(msg):
    """Print pass message"""
    print(f"{Colors.GREEN}✅ PASS:{Colors.RESET} {msg}")

def test_fail(msg, error=""):
    """Print fail message"""
    print(f"{Colors.RED}❌ FAIL:{Colors.RESET} {msg}")
    if error:
        print(f"   Error: {error}")

def test_warning(msg):
    """Print warning"""
    print(f"{Colors.YELLOW}⚠️  WARN:{Colors.RESET} {msg}")

def test_info(msg):
    """Print info"""
    print(f"{Colors.BLUE}ℹ️  INFO:{Colors.RESET} {msg}")

# ═══════════════════════════════════════════════════════════════════════════════
# TEST 1: HEALTH CHECKS
# ═══════════════════════════════════════════════════════════════════════════════

def test_health_checks():
    test_section("1. HEALTH CHECKS")
    
    # Test backend
    try:
        r = requests.get(f"{BASE_URL}/health", timeout=5)
        if r.status_code == 200:
            test_pass("Backend API is responding")
        else:
            test_fail("Backend returned status", r.status_code)
    except Exception as e:
        test_fail("Backend connectivity", str(e))
        return False
    
    # Test root endpoint
    try:
        r = requests.get("http://localhost:8000/", timeout=5)
        if r.status_code == 200:
            data = r.json()
            test_pass(f"Backend app info: {data.get('app')} v{data.get('version')}")
        else:
            test_fail("Root endpoint failed")
    except Exception as e:
        test_fail("Root endpoint unreachable", str(e))
    
    return True

# ═══════════════════════════════════════════════════════════════════════════════
# TEST 2: AUTHENTICATION
# ═══════════════════════════════════════════════════════════════════════════════

def test_authentication():
    test_section("2. AUTHENTICATION TESTS")
    
    tokens = {}
    
    # Test student login
    try:
        r = requests.post(f"{BASE_URL}/auth/login", json={
            "identifier": "21BCE0001",
            "password": "student123",
            "role": "student"
        }, timeout=5)
        if r.status_code == 200:
            data = r.json()
            tokens['student'] = data.get('access_token')
            test_pass(f"Student login successful: {data.get('name')}")
        else:
            test_fail("Student login", r.text)
    except Exception as e:
        test_fail("Student login", str(e))
    
    # Test driver login
    try:
        r = requests.post(f"{BASE_URL}/auth/login", json={
            "identifier": "DRV-101",
            "password": "driver123",
            "role": "driver"
        }, timeout=5)
        if r.status_code == 200:
            data = r.json()
            tokens['driver'] = data.get('access_token')
            test_pass(f"Driver login successful: {data.get('name')}")
        else:
            test_fail("Driver login", r.text)
    except Exception as e:
        test_fail("Driver login", str(e))
    
    # Test admin login
    try:
        r = requests.post(f"{BASE_URL}/auth/login", json={
            "identifier": "admin@svpcet.ac.in",
            "password": "admin123",
            "role": "admin"
        }, timeout=5)
        if r.status_code == 200:
            data = r.json()
            tokens['admin'] = data.get('access_token')
            test_pass(f"Admin login successful: {data.get('name')}")
        else:
            test_fail("Admin login", r.text)
    except Exception as e:
        test_fail("Admin login", str(e))
    
    return tokens

# ═══════════════════════════════════════════════════════════════════════════════
# TEST 3: API ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

def test_api_endpoints(tokens):
    test_section("3. API ENDPOINT TESTS")
    
    admin_token = tokens.get('admin')
    if not admin_token:
        test_fail("Cannot test endpoints - no admin token")
        return
    
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Test admin overview
    try:
        r = requests.get(f"{BASE_URL}/admin/overview", headers=headers, timeout=5)
        if r.status_code == 200:
            data = r.json()
            stats = data.get('stats', {})
            test_pass(f"Admin overview: {stats.get('total_students')} students, "
                     f"{stats.get('active_buses')} buses, {stats.get('pending_approvals')} pending")
        else:
            test_fail("Admin overview", r.text)
    except Exception as e:
        test_fail("Admin overview", str(e))
    
    # Test live locations
    try:
        r = requests.get(f"{BASE_URL}/admin/locations", headers=headers, timeout=5)
        if r.status_code == 200:
            data = r.json()
            test_pass(f"Live locations: {len(data.get('locations', []))} buses tracked")
        else:
            test_fail("Live locations", r.text)
    except Exception as e:
        test_fail("Live locations", str(e))
    
    # Test routes
    try:
        r = requests.get(f"{BASE_URL}/location/routes", headers=headers, timeout=5)
        if r.status_code == 200:
            data = r.json()
            test_pass(f"Routes: {data.get('total_routes')} routes configured")
        else:
            test_fail("Routes endpoint", r.text)
    except Exception as e:
        test_fail("Routes endpoint", str(e))
    
    # Test schedules
    try:
        r = requests.get(f"{BASE_URL}/schedules", timeout=5)
        if r.status_code == 200:
            data = r.json()
            test_pass(f"Schedules: {len(data.get('routes', []))} routes available")
        else:
            test_fail("Schedules", r.text)
    except Exception as e:
        test_fail("Schedules", str(e))

# ═══════════════════════════════════════════════════════════════════════════════
# TEST 4: MAPMYINDIA INTEGRATION
# ═══════════════════════════════════════════════════════════════════════════════

def test_mapmyindia(tokens):
    test_section("4. MAPMYINDIA INTEGRATION TESTS")
    
    admin_token = tokens.get('admin')
    if not admin_token:
        test_fail("Cannot test - no admin token")
        return
    
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Test geocoding
    try:
        r = requests.post(f"{BASE_URL}/location/geocode", 
            json={"latitude": 21.1458, "longitude": 79.0882, "bus_id": "101", "driver_id": "DRV-101", "speed": 0, "heading": 0},
            headers=headers, timeout=5)
        if r.status_code == 200:
            data = r.json()
            test_pass(f"Geocoding: {data.get('address', 'Address found')}")
        else:
            test_warning(f"Geocoding returned: {r.status_code}")
    except Exception as e:
        test_warning(f"Geocoding error: {str(e)}")
    
    # Test distance calculation
    try:
        r = requests.post(f"{BASE_URL}/location/distance",
            params={"origin_lat": 21.1320, "origin_lng": 79.0850, 
                   "dest_lat": 21.1458, "dest_lng": 79.0882},
            headers=headers, timeout=5)
        if r.status_code == 200:
            data = r.json()
            test_pass(f"Distance: {data.get('distance_km', 0):.2f} km, "
                     f"{data.get('estimated_minutes', 0)} min")
        else:
            test_warning(f"Distance calc returned: {r.status_code}")
    except Exception as e:
        test_warning(f"Distance calculation: {str(e)}")
    
    # Test nearest stops
    try:
        r = requests.get(f"{BASE_URL}/location/nearest-stops/A",
            params={"latitude": 21.1320, "longitude": 79.0850},
            headers=headers, timeout=5)
        if r.status_code == 200:
            data = r.json()
            test_pass(f"Nearest stop on Route A: {data.get('nearest_stop', {}).get('name', 'Found')}")
        else:
            test_warning(f"Nearest stops: {r.status_code}")
    except Exception as e:
        test_warning(f"Nearest stops: {str(e)}")

# ═══════════════════════════════════════════════════════════════════════════════
# TEST 5: LOCATION TRACKING
# ═══════════════════════════════════════════════════════════════════════════════

def test_location_tracking(tokens):
    test_section("5. LOCATION TRACKING TESTS")
    
    driver_token = tokens.get('driver')
    if not driver_token:
        test_fail("Cannot test - no driver token")
        return
    
    headers = {"Authorization": f"Bearer {driver_token}"}
    
    # Simulate location update
    try:
        r = requests.post(f"{BASE_URL}/location/update",
            json={
                "bus_id": "101",
                "driver_id": "DRV-101",
                "latitude": 21.1320 + (0.001 * time.time() % 10),
                "longitude": 79.0850 + (0.001 * time.time() % 10),
                "speed": 35.5,
                "heading": 45.0
            },
            headers=headers, timeout=5)
        if r.status_code == 200:
            test_pass("Location update sent successfully")
        else:
            test_fail("Location update", r.text)
    except Exception as e:
        test_fail("Location update", str(e))
    
    # Get bus location
    try:
        r = requests.get(f"{BASE_URL}/location/bus/101", headers=headers, timeout=5)
        if r.status_code == 200:
            data = r.json()
            test_pass(f"Bus 101 location: {data.get('latitude'):.4f}, {data.get('longitude'):.4f}, "
                     f"Speed: {data.get('speed')} km/h")
        else:
            test_fail("Get bus location", r.text)
    except Exception as e:
        test_fail("Get bus location", str(e))

# ═══════════════════════════════════════════════════════════════════════════════
# TEST 6: FRONTEND ASSETS
# ═══════════════════════════════════════════════════════════════════════════════

def test_frontend_assets():
    test_section("6. FRONTEND ASSET TESTS")
    
    files_to_check = [
        "index.html",
        "admin.html",
        "dashboard.htm",
        "driver.html",
        "app.js",
        "map-tracker.js",
    ]
    
    for filename in files_to_check:
        try:
            r = requests.get(f"{FRONTEND_URL}/{filename}", timeout=5)
            if r.status_code == 200:
                size_kb = len(r.content) / 1024
                test_pass(f"{filename}: {size_kb:.1f} KB")
            else:
                test_fail(f"{filename}: Status {r.status_code}")
        except Exception as e:
            test_fail(f"{filename}: Cannot fetch", str(e))

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN TEST RUNNER
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    print(f"\n{Colors.BLUE}{'='*70}")
    print("  SVPCET BusTrack — Comprehensive Test Suite")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*70}{Colors.RESET}\n")
    
    test_info(f"Testing Backend: {BASE_URL}")
    test_info(f"Testing Frontend: {FRONTEND_URL}")
    
    # Run tests
    if not test_health_checks():
        test_fail("Backend not responding - stopping tests")
        return
    
    tokens = test_authentication()
    test_api_endpoints(tokens)
    test_mapmyindia(tokens)
    test_location_tracking(tokens)
    test_frontend_assets()
    
    # Summary
    test_section("TEST SUITE COMPLETED")
    print(f"{Colors.GREEN}")
    print("✅ All critical systems tested")
    print("✅ See results above for any failures")
    print(f"{Colors.RESET}\n")

if __name__ == "__main__":
    main()
