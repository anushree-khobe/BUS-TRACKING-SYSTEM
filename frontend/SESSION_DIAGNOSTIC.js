// 🔍 DIAGNOSTIC SCRIPT - Run this in browser console to debug session
// Paste this into DevTools Console (F12) when on admin.html

console.log("=== BUS TRACKING SYSTEM - SESSION DIAGNOSTIC ===\n");

// Check localStorage
console.log("📦 LOCALSTORAGE CONTENTS:");
const bustrack_token = localStorage.getItem('bustrack_access_token');
const bustrack_user = localStorage.getItem('bustrack_user');
const bustrack_role = localStorage.getItem('bustrack_role');

console.log("  bustrack_access_token:", bustrack_token ? "✅ EXISTS" : "❌ MISSING");
console.log("  bustrack_user:", bustrack_user ? "✅ EXISTS" : "❌ MISSING");
console.log("  bustrack_role:", bustrack_role ? "✅ EXISTS" : "❌ MISSING");

// Check STATE object
console.log("\n📊 STATE OBJECT:");
console.log("  STATE.isAuthenticated:", window.STATE?.isAuthenticated);
console.log("  STATE.token:", window.STATE?.token ? "✅ SET" : "❌ NOT SET");
console.log("  STATE.user:", window.STATE?.user);
console.log("  STATE.role:", window.STATE?.role);

// Test session recovery
console.log("\n🔄 TESTING SESSION RECOVERY:");
if (typeof window.recoverSession === 'function') {
    window.recoverSession();
    console.log("  After recovery:");
    console.log("  STATE.isAuthenticated:", window.STATE?.isAuthenticated);
    console.log("  STATE.token available:", !!window.STATE?.token);
} else {
    console.error("  ❌ recoverSession function not found");
}

// Test loading buses
console.log("\n🚌 TESTING loadAllBuses:");
if (typeof window.loadAllBuses === 'function') {
    window.loadAllBuses().then(buses => {
        console.log("  Loaded buses:", buses);
    }).catch(err => {
        console.error("  Error loading buses:", err);
    });
} else {
    console.error("  ❌ loadAllBuses function not found");
}

console.log("\n=== END DIAGNOSTIC ===");
