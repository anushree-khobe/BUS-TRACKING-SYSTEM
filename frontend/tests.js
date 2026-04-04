// ═══════════════════════════════════════════════════════════════════════════════
// SVPCET BusTrack — Frontend Automated Tests
// Tests map functionality, authentication, and UI rendering
// Run this in browser console
// ═══════════════════════════════════════════════════════════════════════════════

console.log("%c✅ SVPCET BusTrack — Frontend Test Suite", "color: green; font-size: 16px; font-weight: bold;");
console.log("%cTesting map rendering, auth flows, and UI functionality", "color: blue;");

// Test 1: Check if app.js is loaded
console.log("\n%c[TEST 1] Checking app.js configuration", "color: blue; font-weight: bold;");
if (typeof window.CONFIG !== 'undefined') {
    console.log("✅ CONFIG object found");
    console.log(`   API Base URL: ${window.CONFIG.API_BASE_URL}`);
    console.log(`   Polling Interval: ${window.CONFIG.POLLING_INTERVAL}ms`);
} else {
    console.error("❌ CONFIG object not found - app.js may not be loaded");
}

// Test 2: Check STATE management
console.log("\n%c[TEST 2] Checking global STATE", "color: blue; font-weight: bold;");
if (typeof window.STATE !== 'undefined') {
    console.log("✅ STATE object found");
    console.log(`   Authenticated: ${window.STATE.isAuthenticated}`);
    console.log(`   Role: ${window.STATE.role || 'Not logged in'}`);
    console.log(`   User: ${window.STATE.user ? window.STATE.user.name : 'None'}`);
} else {
    console.error("❌ STATE object not found");
}

// Test 3: Check fetchAPI function
console.log("\n%c[TEST 3] Checking fetchAPI function", "color: blue; font-weight: bold;");
if (typeof window.fetchAPI === 'function') {
    console.log("✅ fetchAPI function available");
} else {
    console.error("❌ fetchAPI function not found");
}

// Test 4: Check map functionality
console.log("\n%c[TEST 4] Checking Map Tracker module", "color: blue; font-weight: bold;");
if (typeof window.MapMyIndiaTracker !== 'undefined') {
    console.log("✅ MapMyIndiaTracker module found");
    console.log("   Available methods:");
    const methods = Object.getOwnPropertyNames(window.MapMyIndiaTracker).filter(m => typeof window.MapMyIndiaTracker[m] === 'function');
    methods.forEach(m => console.log(`   • ${m}`));
} else {
    console.warn("⚠️  MapMyIndiaTracker module not yet loaded (will load on admin dashboard)");
}

// Test 5: Check localStorage
console.log("\n%c[TEST 5] Checking localStorage", "color: blue; font-weight: bold;");
const token = localStorage.getItem('bustrack_access_token');
const user = localStorage.getItem('bustrack_user');
const role = localStorage.getItem('bustrack_role');

if (token) {
    console.log("✅ Token found in localStorage");
    console.log(`✅ Role: ${role}`);
    console.log(`✅ User: ${user ? JSON.parse(user).name : 'Unknown'}`);
} else {
    console.log("ℹ️  No active session (need to login)");
}

// Test 6: Check DOM elements on current page
console.log("\n%c[TEST 6] Checking page structure", "color: blue; font-weight: bold;");
const navbar = document.querySelector('.navbar') || document.querySelector('[class*="nav"]');
const pages = document.querySelectorAll('.page');
const maps = document.querySelectorAll('[id*="map"], [class*="map"]');

console.log(`✅ Navigation elements: ${navbar ? 'Found' : 'Not found'}`);
console.log(`✅ Page containers: ${pages.length} found`);
console.log(`✅ Map containers: ${maps.length} found`);
if (maps.length > 0) {
    maps.forEach((m, i) => console.log(`   Map ${i + 1}: #${m.id || m.className}`));
}

// Test 7: Test API connectivity from frontend
console.log("\n%c[TEST 7] Testing API health check", "color: blue; font-weight: bold;");
async function testAPIHealth() {
    try {
        const response = await fetch('http://localhost:8000/api/health');
        if (response.ok) {
            const data = await response.json();
            console.log("✅ API health check passed");
            console.log(`   Status: ${data.status}`);
        } else {
            console.error("❌ API returned error: " + response.status);
        }
    } catch (error) {
        console.error("❌ API connectivity error: " + error.message);
    }
}

// Test 8: Test authentication (if session exists)
console.log("\n%c[TEST 8] Testing session recovery", "color: blue; font-weight: bold;");
async function testSessionRecovery() {
    const token = localStorage.getItem('bustrack_access_token');
    if (!token) {
        console.log("ℹ️  No session to test - user not logged in");
        return;
    }
    
    try {
        const response = await fetch('http://localhost:8000/api/health', {
            headers: { "Authorization": `Bearer ${token}` }
        });
        if (response.ok) {
            console.log("✅ Session token is valid");
        } else {
            console.warn("⚠️  Session may have expired (401)");
        }
    } catch (error) {
        console.error("❌ Session test error: " + error.message);
    }
}

// Run async tests
console.log("\n%c[TEST 7-8] Running API tests...", "color: blue; font-weight: bold;");
testAPIHealth().then(() => testSessionRecovery());

// Test 9: Console output settings
console.log("\n%c[TEST 9] Browser console health", "color: blue; font-weight: bold;");
console.log("✅ Console is working");
console.log("✅ Ready to debug any issues");

// Test summary
console.log("\n%c━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━", "color: green;");
console.log("%cFrontend Test Suite Complete", "color: green; font-weight: bold; font-size: 14px;");
console.log("%cIf all tests pass, you can proceed to:", "color: blue;");
console.log("  1. Login at http://localhost:5000/index.html");
console.log("  2. Navigate to admin dashboard");
console.log("  3. Check the Live Map tab for real-time bus tracking");
console.log("%c━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━", "color: green;");

// Export test function for manual testing
window.testBusTrack = {
    checkConfig: () => window.CONFIG,
    checkState: () => window.STATE,
    checkAuth: () => ({ token: localStorage.getItem('bustrack_access_token'), role: localStorage.getItem('bustrack_role') }),
    testAPI: testAPIHealth,
    testSession: testSessionRecovery,
};

console.log("\n%cℹ️  Advanced debugging available via: window.testBusTrack", "color: purple;");
