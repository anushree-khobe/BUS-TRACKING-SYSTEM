// Test script to debug login flow in browser console
// Paste this into browser console on http://localhost:5000/index.html

console.log("🧪 SVPCET BusTrack - Login Flow Test");
console.log("================================\n");

// Test 1: Check if app.js is loaded
console.log("✅ Test 1: Check app.js loaded");
console.log(`   CONFIG exists: ${typeof window.CONFIG !== 'undefined'}`);
console.log(`   STATE exists: ${typeof window.STATE !== 'undefined'}`);
console.log(`   fetchAPI exists: ${typeof window.fetchAPI === 'function'}`);
console.log(`   handleLoginSubmit exists: ${typeof window.handleLoginSubmit === 'function'}`);

// Test 2: Simulate login without backend
console.log("\n✅ Test 2: Test routing logic");
window.STATE.role = "admin";
window.STATE.token = "test-token";
window.STATE.user = { name: "Test Admin", id: "123" };
window.STATE.isAuthenticated = true;

console.log("   Would redirect to: admin.html");
console.log("   Current pathname:", window.location.pathname);
console.log("   Current file:", window.location.pathname.substring(window.location.pathname.lastIndexOf('/') + 1));

// Test 3: Test routing function
console.log("\n✅ Test 3: Call routeAfterLogin()");
console.log("   This WILL redirect in 3 seconds...");
console.log("   Press Ctrl+C to cancel\n");

// Don't actually redirect, just log what would happen
const currentFile = window.location.pathname.substring(window.location.pathname.lastIndexOf('/') + 1).toLowerCase();
const targetPage = "admin.html";
console.log(`   Current: ${currentFile}`);
console.log(`   Target: ${targetPage}`);
console.log(`   Would redirect: ${currentFile !== targetPage}`);

// Test 4: Test login form elements
console.log("\n✅ Test 4: Check form elements");
console.log(`   Login identifier input: ${document.getElementById("loginIdentifier") ? "FOUND" : "NOT FOUND"}`);
console.log(`   Login password input: ${document.getElementById("loginPassword") ? "FOUND" : "NOT FOUND"}`);
console.log(`   Role tabs: ${document.querySelectorAll(".role-tab").length} found`);

// Test 5: Test localStorage
console.log("\n✅ Test 5: Check localStorage");
const token = localStorage.getItem("bustrack_access_token");
const role = localStorage.getItem("bustrack_role");
console.log(`   Token exists: ${token ? "YES" : "NO"}`);
console.log(`   Role: ${role || "NONE"}`);

console.log("\n✅ Login flow test complete!");
console.log("\n📝 Next steps:");
console.log("   1. Try logging in with: admin@svpcet.ac.in / admin123");
console.log("   2. Open browser DevTools (F12) and go to Console tab");
console.log("   3. You should see redirect logs");
console.log("   4. Check that admin.html loads without errors");
