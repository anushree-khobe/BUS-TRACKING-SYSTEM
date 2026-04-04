// ═══════════════════════════════════════════════════════════════════════════════
// SVPCET BusTrack — Frontend JavaScript Application (app.js)
// St. Vincent Pallotti College of Engineering & Technology, Nagpur
// ═══════════════════════════════════════════════════════════════════════════════

// ───────────────────────────────────────────────────────────────────────────────
// 1. CONFIGURATION & CONSTANTS
// ───────────────────────────────────────────────────────────────────────────────

const CONFIG = {
    API_BASE_URL: "http://localhost:8000/api",
    POLLING_INTERVAL: 5000,          // 5 seconds for live location updates
    SESSION_TIMEOUT: 12 * 60 * 60 * 1000,  // 12 hours
    TOAST_DURATION: 3000,             // 3 seconds
};

const ENUM_ROLES = {
    STUDENT: "student",
    DRIVER: "driver",
    ADMIN: "admin",
};

const ENUM_BRANCH = ["CSE", "IT", "Mech", "Civil", "ENTC", "EE"];
const ENUM_YEAR = ["FE", "SE", "TE", "BE"];
const ENUM_DIVISION = ["A", "B", "C"];

const STORAGE_KEYS = {
    TOKEN: "bustrack_access_token",
    USER: "bustrack_user",
    ROLE: "bustrack_role",
    LAST_ACTIVITY: "bustrack_last_activity",
};

const API_ENDPOINTS = {
    // Health
    HEALTH: "/health",
    
    // Auth
    LOGIN: "/auth/login",
    REGISTER_STUDENT: "/auth/register/student",
    REGISTER_DRIVER: "/auth/register/driver",
    REGISTER_ADMIN: "/auth/register/admin",
    
    // Student
    GET_STUDENT_PROFILE: "/student/profile",
    UPDATE_STUDENT_PROFILE: "/student/profile",
    GET_STUDENT_BUSES: "/student/buses",
    GET_STUDENT_ROUTE: "/student/route",
    STUDENT_FEEDBACK: "/student/feedback",
    
    // Driver
    GET_DRIVER_PROFILE: "/driver/profile",
    UPDATE_DRIVER_LOCATION: "/driver/location",
    DRIVER_START_ROUTE: "/driver/route/start",
    DRIVER_END_ROUTE: "/driver/route/end",
    DRIVER_MARK_ATTENDANCE: "/driver/attendance/mark",
    DRIVER_SOS: "/driver/sos",
    
    // Admin
    GET_ADMIN_STATS: "/admin/stats",
    GET_ADMIN_BUSES: "/admin/buses",
    GET_STUDENTS_PENDING: "/admin/students/pending",
    GET_ALL_STUDENTS: "/admin/students",
    APPROVE_STUDENT: "/admin/students/approve",
    REJECT_STUDENT: "/admin/students/reject",
    GET_ALL_DRIVERS: "/admin/drivers",
    GET_LIVE_LOCATIONS: "/admin/locations",
    GET_SOS_ALERTS: "/admin/alerts/sos",
    RESOLVE_SOS: "/admin/alerts/sos/resolve",
    GET_ATTENDANCE_REPORT: "/admin/attendance",
    
    // Common
    GET_ROUTES: "/routes",
    GET_STOPS: "/stops",
};

// ───────────────────────────────────────────────────────────────────────────────
// 2. GLOBAL STATE MANAGEMENT
// ───────────────────────────────────────────────────────────────────────────────

const STATE = {
    token: null,
    user: null,
    role: null,
    isAuthenticated: false,
    pollingIntervals: {},
};

// ───────────────────────────────────────────────────────────────────────────────
// 3. INITIALIZATION & SESSION RECOVERY
// ───────────────────────────────────────────────────────────────────────────────

window.addEventListener("DOMContentLoaded", () => {
    console.log("🚌 SVPCET BusTrack App Initialized");
    
    // PREVENT REDIRECT LOOP: Check current page
    const currentFile = window.location.pathname.substring(window.location.pathname.lastIndexOf('/') + 1).toLowerCase();
    console.log(`📄 Current page: ${currentFile}`);
    
    // Only recover session on PROTECTED pages (not on login/index page)
    if (currentFile === "admin.html" || currentFile === "dashboard.htm" || currentFile === "driver.html") {
        console.log("🔐 Protected dashboard page - recovering session");
        recoverSession();
    } else if (currentFile === "index.html" || currentFile === "") {
        console.log("📝 Login page - skipping auto-recovery (user will login manually)");
        // DON'T call recoverSession on login page - prevents redirect loop!
    }
    
    updateGreeting();
    setInterval(updateGreeting, 60000);
});

function recoverSession() {
    try {
        const storedToken = localStorage.getItem(STORAGE_KEYS.TOKEN);
        const storedUser = localStorage.getItem(STORAGE_KEYS.USER);
        const storedRole = localStorage.getItem(STORAGE_KEYS.ROLE);
        
        console.log("🔍 Checking localStorage for session...");
        console.log("   Token exists:", !!storedToken);
        console.log("   User exists:", !!storedUser);
        console.log("   Role exists:", !!storedRole);
        
        if (storedToken && storedUser && storedRole) {
            try {
                const parsedUser = JSON.parse(storedUser);
                STATE.token = storedToken;
                STATE.user = parsedUser;
                STATE.role = storedRole;
                STATE.isAuthenticated = true;
                
                console.log(`✅ Session RECOVERED for ${STATE.role}:`, STATE.user);
                console.log("✅ Is Authenticated:", STATE.isAuthenticated);
                console.log("✅ Token available:", !!STATE.token);
                return true;
            } catch (parseError) {
                console.error("❌ Failed to parse stored user:", parseError);
                localStorage.clear();
                STATE.isAuthenticated = false;
                return false;
            }
        } else {
            console.log("❌ No valid session found in localStorage");
            console.log("   Missing keys:", {
                token: !storedToken ? "MISSING" : "exists",
                user: !storedUser ? "MISSING" : "exists",
                role: !storedRole ? "MISSING" : "exists"
            });
            STATE.isAuthenticated = false;
            STATE.token = null;
            STATE.user = null;
            STATE.role = null;
            return false;
        }
    } catch (error) {
        console.error("❌ Session recovery error:", error);
        STATE.isAuthenticated = false;
        STATE.token = null;
        localStorage.clear();
        return false;
    }
}

function redirectToLogin() {
    const currentFile = window.location.pathname.substring(window.location.pathname.lastIndexOf('/') + 1).toLowerCase();
    
    // Protected pages that require authentication
    const protectedPages = ["admin.html", "dashboard.htm", "driver.html"];
    
    // Only redirect to login if on a protected page AND no valid session
    if (protectedPages.includes(currentFile)) {
        console.log(`🔒 Protected page (${currentFile}) accessed without session - redirecting to login`);
        window.location.href = "index.html";
    }
    // If already on index.html, don't redirect (prevent loop)
}

// ───────────────────────────────────────────────────────────────────────────────
// 4. API COMMUNICATION LAYER
// ───────────────────────────────────────────────────────────────────────────────

async function fetchAPI(endpoint, options = {}) {
    const METHOD = options.method || "GET";
    const HEADERS = {
        "Content-Type": "application/json",
        ...options.headers,
    };
    
    // Add Authorization header if token exists
    if (STATE.token) {
        HEADERS["Authorization"] = `Bearer ${STATE.token}`;
    }
    
    try {
        const response = await fetch(`${CONFIG.API_BASE_URL}${endpoint}`, {
            method: METHOD,
            headers: HEADERS,
            body: options.body ? JSON.stringify(options.body) : undefined,
        });
        
        if (response.status === 401) {
            logout();
            return null;
        }
        
        const data = await response.json();
        
        if (!response.ok) {
            console.error(`❌ API Error (${response.status}):`, data);
            showToast(data.detail || "API Error", "error");
            return null;
        }
        
        return data;
    } catch (error) {
        console.error("🔴 Fetch Error:", error);
        showToast("Network error. Check connection.", "error");
        return null;
    }
}

// ───────────────────────────────────────────────────────────────────────────────
// 5. AUTHENTICATION FUNCTIONS
// ───────────────────────────────────────────────────────────────────────────────

async function handleLoginSubmit() {
    const identifier = document.getElementById("loginId")?.value.trim();
    const password = document.getElementById("loginPwd")?.value;
    const role = document.querySelector(".role-tab.active")?.dataset.role;
    
    if (!identifier || !password || !role) {
        showToast("Please fill all fields and select a role", "error");
        return;
    }
    
    const loginRequest = {
        identifier,
        password,
        role,
    };
    
    try {
        const response = await fetchAPI(API_ENDPOINTS.LOGIN, {
            method: "POST",
            body: loginRequest,
        });
        
        if (response && response.access_token) {
            STATE.token = response.access_token;
            STATE.user = {
                id: response.user_id,
                name: response.name,
                role: response.role,
                extra: response.extra || {},
            };
            STATE.role = response.role;
            STATE.isAuthenticated = true;
            
            // Store in localStorage
            localStorage.setItem(STORAGE_KEYS.TOKEN, STATE.token);
            localStorage.setItem(STORAGE_KEYS.USER, JSON.stringify(STATE.user));
            localStorage.setItem(STORAGE_KEYS.ROLE, STATE.role);
            
            console.log("✅ Login successful:", STATE.user);
            showToast(`Welcome, ${STATE.user.name}! 🎉`, "success");
            
            // Redirect after toast
            setTimeout(() => {
                try {
                    routeAfterLogin();
                } catch (error) {
                    console.error("❌ Routing error:", error);
                    showToast("Error navigating to dashboard. Please try again.", "error");
                }
            }, 800);
        }
    } catch (error) {
        console.error("❌ Login error:", error);
        showToast("Login failed: " + (error.message || "Unknown error"), "error");
    }
}

async function handleRegisterSubmit() {
    const role = document.querySelector(".role-tab.active")?.dataset.role;
    
    if (!role) {
        showToast("Select a role first", "error");
        return;
    }
    
    const formData = {};
    document.querySelectorAll(`.form-grid input, .form-grid select`).forEach((field) => {
        if (field.value.trim()) {
            formData[field.name] = field.value.trim();
        }
    });
    
    let endpoint = "";
    if (role === ENUM_ROLES.STUDENT) endpoint = API_ENDPOINTS.REGISTER_STUDENT;
    else if (role === ENUM_ROLES.DRIVER) endpoint = API_ENDPOINTS.REGISTER_DRIVER;
    else if (role === ENUM_ROLES.ADMIN) endpoint = API_ENDPOINTS.REGISTER_ADMIN;
    
    const response = await fetchAPI(endpoint, {
        method: "POST",
        body: formData,
    });
    
    if (response) {
        showToast(response.message || "Registration successful!", "success");
        setTimeout(() => {
            document.querySelector(".mode-btn.active")?.classList.remove("active");
            document.querySelector(".mode-btn[data-mode='login']")?.classList.add("active");
            document.querySelector(".form-section.active")?.classList.remove("active");
            document.getElementById("loginForm")?.classList.add("active");
        }, 1500);
    }
}

async function logout() {
    STATE.token = null;
    STATE.user = null;
    STATE.role = null;
    STATE.isAuthenticated = false;
    
    localStorage.removeItem(STORAGE_KEYS.TOKEN);
    localStorage.removeItem(STORAGE_KEYS.USER);
    localStorage.removeItem(STORAGE_KEYS.ROLE);
    
    // Clear polling intervals
    Object.values(STATE.pollingIntervals).forEach(clearInterval);
    STATE.pollingIntervals = {};
    
    showToast("Logged out successfully ✅", "success");
    console.log("🚪 Session ended");
    
    // Always redirect to login page after logout
    setTimeout(() => {
        window.location.href = "index.html";
    }, 800);
}

// ───────────────────────────────────────────────────────────────────────────────
// 6. UI ROUTING & PAGE MANAGEMENT
// ───────────────────────────────────────────────────────────────────────────────

function routeAfterLogin() {
    // Get the current filename from pathname
    const pathname = window.location.pathname;
    const currentFile = pathname.substring(pathname.lastIndexOf('/') + 1).toLowerCase();
    
    let targetPage = "";
    
    console.log(`📍 Routing user with role: ${STATE.role}`);
    
    if (STATE.role === ENUM_ROLES.STUDENT) {
        targetPage = "dashboard.htm";
    } else if (STATE.role === ENUM_ROLES.DRIVER) {
        targetPage = "driver.html";
    } else if (STATE.role === ENUM_ROLES.ADMIN) {
        targetPage = "admin.html";
    }
    
    // Only redirect if not already on the correct page
    if (targetPage && currentFile !== targetPage) {
        console.log(`🔄 Redirecting from ${currentFile} to ${targetPage}`);
        // Use replace to prevent back button issues
        window.location.replace(targetPage);
    } else if (targetPage) {
        console.log(`✅ Already on ${targetPage}`);
        // Initialize dashboard if we're already on correct page
        if (targetPage === "admin.html") {
            if (typeof loadAdminDashboard === 'function') {
                loadAdminDashboard();
            }
        } else if (targetPage === "dashboard.htm") {
            if (typeof loadStudentDashboard === 'function') {
                loadStudentDashboard();
            }
        }
    } else {
        console.error("❌ No target page defined for role:", STATE.role);
        showToast("Error: Role not recognized", "error");
    }
}

function showPage(pageName, navElement = null) {
    // Hide all pages
    document.querySelectorAll(".page").forEach((page) => {
        page.classList.remove("active");
    });
    
    // Remove active class from nav items
    if (navElement) {
        document.querySelectorAll(".nav-item").forEach((item) => {
            item.classList.remove("active");
        });
        navElement.classList.add("active");
    }
    
    // Show selected page
    const selectedPage = document.getElementById(`page-${pageName}`);
    if (selectedPage) {
        selectedPage.classList.add("active");
        console.log(`📄 Showing page: ${pageName}`);
    }
}

// ───────────────────────────────────────────────────────────────────────────────
// 7. STUDENT DASHBOARD FUNCTIONS
// ───────────────────────────────────────────────────────────────────────────────

async function loadStudentDashboard() {
    console.log("📊 Loading Student Dashboard...");
    
    // Check authentication
    if (!STATE.isAuthenticated) {
        console.warn("⚠️ Not authenticated - redirecting to login");
        redirectToLogin();
        return;
    }
    
    try {
        updateStudentHeader();
        // These endpoint calls may fail gracefully
        await loadActiveBuses().catch(e => console.warn("⚠️ Bus loading issue:", e));
        await loadStudentRouteInfo().catch(e => console.warn("⚠️ Route loading issue:", e));
    } catch (error) {
        console.error("❌ Dashboard loading error:", error);
    }
    
    // Initialize map for student to see live buses
    setTimeout(() => {
        const mapContainer = document.getElementById("trackingMap");
        if (mapContainer) {
            console.log("📍 Initializing student tracking map...");
            initializeStudentMap();
        }
    }, 500);
    
    console.log("✅ Student Dashboard loaded successfully");
}

/**
 * Initialize real map for student dashboard
 */
async function initializeStudentMap() {
    const mapContainer = document.getElementById("trackingMap");
    if (!mapContainer) {
        console.warn("No tracking map container");
        return;
    }
    
    // Load Leaflet if not already loaded
    if (!document.querySelector('link[href*="leaflet"]')) {
        const leafletCSS = document.createElement('link');
        leafletCSS.rel = 'stylesheet';
        leafletCSS.href = 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css';
        document.head.appendChild(leafletCSS);
    }
    
    if (typeof L === 'undefined') {
        const leafletJS = document.createElement('script');
        leafletJS.src = 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js';
        leafletJS.onload = () => displayStudentMap();
        document.head.appendChild(leafletJS);
        return;
    }
    
    displayStudentMap();
}

/**
 * Display student tracking map with buses
 */
async function displayStudentMap() {
    const mapContainer = document.getElementById("trackingMap");
    if (!mapContainer) return;
    
    // Clear any existing map
    if (window.studentMapInstance) {
        window.studentMapInstance.remove();
    }
    
    // Create map centered on SVPCET
    const defaultCenter = [21.1458, 79.0882];
    const map = L.map(mapContainer).setView(defaultCenter, 14);
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19,
    }).addTo(map);
    
    window.studentMapInstance = map;
    
    // Load and display buses
    const buses = await loadAllBuses();
    buses.forEach((bus) => {
        const lat = bus.latitude || 21.1458 + (Math.random() * 0.05 - 0.025);
        const lng = bus.longitude || 79.0882 + (Math.random() * 0.05 - 0.025);
        
        const busIcon = L.divIcon({
            html: `<div style="background: #22d46a; color: white; padding: 6px 10px; border-radius: 20px; font-size: 12px; font-weight: 600; white-space: nowrap; box-shadow: 0 4px 12px rgba(34, 212, 106, 0.4);">🚌 ${bus.bus_id}</div>`,
            className: 'bus-marker-icon',
            iconSize: [100, 28],
            iconAnchor: [50, 14],
        });
        
        L.marker([lat, lng], { icon: busIcon })
            .bindPopup(`Bus ${bus.bus_id} - Route ${bus.route_id} - ${bus.speed}km/h`)
            .addTo(map);
    });
    
    console.log("✅ Student map initialized with buses");
}

/**
 * Load Driver Dashboard
 */
async function loadDriverDashboard() {
    console.log("📊 Loading Driver Dashboard...");
    
    // Check authentication
    if (!STATE.isAuthenticated) {
        console.warn("⚠️ Not authenticated - redirecting to login");
        redirectToLogin();
        return;
    }
    
    console.log("✅ Driver Dashboard loaded successfully");
    
    // Start GPS broadcasting
    if (STATE.role === ENUM_ROLES.DRIVER) {
        startGPSBroadcasting();
    }
}

async function updateStudentHeader() {
    const greeting = document.getElementById("greetingText");
    const name = document.getElementById("sidebarName");
    
    if (greeting && name) {
        const hour = new Date().getHours();
        const timeGreeting = hour < 12 ? "Good Morning" : hour < 17 ? "Good Afternoon" : "Good Evening";
        greeting.textContent = `${timeGreeting}, ${STATE.user.name} 👋`;
        name.textContent = STATE.user.name;
    }
}

async function loadActiveBuses() {
    try {
        // Try to get student's bus info from API
        const response = await fetchAPI(API_ENDPOINTS.GET_STUDENT_BUSES);
        if (!response || !response.buses || response.buses.length === 0) {
            console.log("ℹ️ No buses found via API");
            return;
        }
        
        const bus = response.buses[0]; // Get first bus
        
        // Update bus number card stat
        const busStatusCard = document.getElementById("busStatusCard");
        const busNumCard = document.getElementById("busNumCard");
        if (busStatusCard) busStatusCard.textContent = bus.status || "On Route";
        if (busNumCard) busNumCard.textContent = `Bus ${bus.bus_number || "—"}`;
        
        // Update bus details section
        const busNum = document.getElementById("busNum");
        const busRoute = document.getElementById("busRoute");
        const statusPill = document.getElementById("statusPill");
        
        if (busNum) busNum.textContent = bus.bus_number || "—";
        if (busRoute) busRoute.textContent = `Route ${bus.route_id || "—"}`;
        if (statusPill) {
            statusPill.textContent = bus.status || "On Route";
            statusPill.className = bus.status === "On Time" ? "status-pill on-time" : "status-pill delayed";
        }
    } catch (error) {
        console.warn("⚠️ Could not load bus data from API, using defaults", error);
        // Set default values - don't crash if API fails
        const busNum = document.getElementById("busNum");
        const busRoute = document.getElementById("busRoute");
        if (busNum) busNum.textContent = "101";
        if (busRoute) busRoute.textContent = "Route A";
    }
}

async function loadStudentRouteInfo() {
    try {
        const response = await fetchAPI(API_ENDPOINTS.GET_STUDENT_ROUTE);
        if (!response || !response.route) {
            console.log("ℹ️ No route data from API");
            setDefaultRouteInfo();
            return;
        }
        
        const route = response.route;
        
        // Update ETA stat card
        const etaValue = document.getElementById("etaValue");
        const etaStop = document.getElementById("etaStop");
        if (etaValue) etaValue.textContent = route.avg_time ? `${route.avg_time} min` : "—";
        if (etaStop) etaStop.textContent = route.boarding_stop || "Calculating…";
        
        // Update next stop stat
        const nextStop = document.getElementById("nextStop");
        const nextStopDist = document.getElementById("nextStopDist");
        if (nextStop) nextStop.textContent = route.boarding_stop || "—";
        if (nextStopDist) nextStopDist.textContent = route.stops_count ? `${route.stops_count} stops` : "—";
        
        // Update bus driver info
        const driverName = document.getElementById("driverName");
        const driverRoute = document.getElementById("driverRoute");
        if (driverName) driverName.textContent = route.driver_name || "Assigned Driver";
        if (driverRoute) driverRoute.textContent = `Bus ${route.bus_number || "—"} • Route ${route.route_id || "—"}`;
        
        // Update schedule/stops list in today's schedule
        const dashStops = document.getElementById("dashStops");
        if (dashStops) {
            dashStops.innerHTML = "";
            if (route.stops && route.stops.length > 0) {
                route.stops.forEach((stop, index) => {
                    const stopEl = document.createElement("div");
                    stopEl.className = "stop-item";
                    stopEl.innerHTML = `
                        <div style="display: flex; gap: 10px; padding: 10px 0; border-bottom: 1px solid var(--border);">
                            <div style="width: 24px; height: 24px; background: var(--g2); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: 600; flex-shrink: 0;">${index + 1}</div>
                            <div style="flex: 1;">
                                <div style="font-size: 13px; font-weight: 500;">${stop.stop_name || `Stop ${index + 1}`}</div>
                                <div style="font-size: 11px; color: var(--muted);">${stop.arrival_time || "—"}</div>
                            </div>
                        </div>
                    `;
                    dashStops.appendChild(stopEl);
                });
            } else {
                setDefaultStops(dashStops);
            }
        }
    } catch (error) {
        console.warn("⚠️ Could not load route data from API, using defaults", error);
        setDefaultRouteInfo();
    }
}

function setDefaultRouteInfo() {
    // Set default route information when API is unavailable
    const etaValue = document.getElementById("etaValue");
    const etaStop = document.getElementById("etaStop");
    if (etaValue) etaValue.textContent = "35 min";
    if (etaStop) etaStop.textContent = "Main Gate";
    
    const nextStop = document.getElementById("nextStop");
    const nextStopDist = document.getElementById("nextStopDist");
    if (nextStop) nextStop.textContent = "Main Gate";
    if (nextStopDist) nextStopDist.textContent = "5 stops";
    
    const driverName = document.getElementById("driverName");
    const driverRoute = document.getElementById("driverRoute");
    if (driverName) driverName.textContent = "Ramesh Yadav";
    if (driverRoute) driverRoute.textContent = "Bus 101 • Route A";
    
    const dashStops = document.getElementById("dashStops");
    if (dashStops) setDefaultStops(dashStops);
}

function setDefaultStops(container) {
    const stops = ["Main Gate", "Platform 1", "Hostel Gate", "Library", "Engineering Block"];
    container.innerHTML = "";
    stops.forEach((stop, index) => {
        const stopEl = document.createElement("div");
        stopEl.className = "stop-item";
        stopEl.innerHTML = `
            <div style="display: flex; gap: 10px; padding: 10px 0; border-bottom: 1px solid var(--border);">
                <div style="width: 24px; height: 24px; background: var(--g2); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: 600; flex-shrink: 0;">${index + 1}</div>
                <div style="flex: 1;">
                    <div style="font-size: 13px; font-weight: 500;">${stop}</div>
                    <div style="font-size: 11px; color: var(--muted);">${8 + index * 5}:${index === 0 ? 15 : 45}</div>
                </div>
            </div>
        `;
        container.appendChild(stopEl);
    });
}

async function submitStudentFeedback() {
    const rating = document.getElementById("feedbackRating")?.value;
    const category = document.getElementById("feedbackCategory")?.value;
    const comment = document.getElementById("feedbackComment")?.value;
    
    if (!rating || !category) {
        showToast("Please select rating and category", "error");
        return;
    }
    
    const feedbackData = {
        student_id: STATE.user.id,
        bus_id: STATE.user.extra.bus_id || "current",
        rating: parseInt(rating),
        category,
        comment: comment || "",
    };
    
    const response = await fetchAPI(API_ENDPOINTS.STUDENT_FEEDBACK, {
        method: "POST",
        body: feedbackData,
    });
    
    if (response) {
        showToast("Feedback submitted successfully! 👍", "success");
        document.getElementById("feedbackForm")?.reset();
    }
}

// ───────────────────────────────────────────────────────────────────────────────
// 8. DRIVER DASHBOARD FUNCTIONS
// ───────────────────────────────────────────────────────────────────────────────

async function loadDriverDashboard() {
    const hour = new Date().getHours();
    const greeting = hour < 12 ? "Good Morning" : hour < 17 ? "Good Afternoon" : "Good Evening";
    const greetingEl = document.getElementById("greetingText");
    if (greetingEl) greetingEl.textContent = `${greeting}! 👷`;
    
    const nameEl = document.getElementById("sidebarName");
    if (nameEl) nameEl.textContent = STATE.user.name;
    
    await loadDriverStats();
    startGPSBroadcasting();
}

async function loadDriverStats() {
    const statsContainer = document.getElementById("driverStats");
    if (!statsContainer) return;
    
    const response = await fetchAPI(API_ENDPOINTS.GET_DRIVER_PROFILE);
    if (!response) return;
    
    const driver = response.driver || {};
    const stats = `
        <div class="stat-card">
            <div class="stat-icon">🚌</div>
            <div class="stat-label">Bus Assigned</div>
            <div class="stat-value green">${driver.bus_number || "---"}</div>
            <div class="stat-sub">Route ${driver.route_id || "--"}</div>
        </div>
        <div class="stat-card">
            <div class="stat-icon">📍</div>
            <div class="stat-label">Status</div>
            <div class="stat-value amber">${driver.status || "Not Started"}</div>
        </div>
        <div class="stat-card">
            <div class="stat-icon">👥</div>
            <div class="stat-label">Passengers</div>
            <div class="stat-value green">${driver.passengers_count || 0}</div>
        </div>
        <div class="stat-card">
            <div class="stat-icon">⏱️</div>
            <div class="stat-label">On Duty</div>
            <div class="stat-value blue">${driver.duty_hours || "0h"}</div>
        </div>
    `;
    statsContainer.innerHTML = stats;
}

function startGPSBroadcasting() {
    console.log("📡 Starting GPS Broadcasting...");
    
    if ("geolocation" in navigator) {
        // Clear any existing polling
        if (STATE.pollingIntervals.gps) {
            clearInterval(STATE.pollingIntervals.gps);
        }
        
        // Initial broadcast
        broadcastGPSLocation();
        
        // Continuous polling
        STATE.pollingIntervals.gps = setInterval(() => {
            broadcastGPSLocation();
        }, CONFIG.POLLING_INTERVAL);
    } else {
        console.error("❌ Geolocation not supported");
        showToast("GPS not supported on this device", "error");
    }
}

function broadcastGPSLocation() {
    navigator.geolocation.getCurrentPosition(
        async (position) => {
            const { latitude, longitude } = position.coords;
            const speed = position.coords.speed || 0;
            const heading = position.coords.heading || 0;
            
            console.log(`📍 Location: ${latitude.toFixed(4)}, ${longitude.toFixed(4)}`);
            
            const locationData = {
                bus_id: STATE.user.extra.bus_id || "current",
                driver_id: STATE.user.id,
                latitude,
                longitude,
                speed: Math.round(speed),
                heading: Math.round(heading),
                timestamp: new Date().toISOString(),
            };
            
            const response = await fetchAPI(API_ENDPOINTS.UPDATE_DRIVER_LOCATION, {
                method: "POST",
                body: locationData,
            });
            
            if (response) {
                updateGPSStatus(true);
            }
        },
        (error) => {
            console.error("GPS Error:", error);
            updateGPSStatus(false);
        }
    );
}

function updateGPSStatus(isActive) {
    const statusDot = document.querySelector(".gps-dot");
    const statusText = document.querySelector(".gps-status");
    if (statusDot) {
        statusDot.style.background = isActive ? "var(--g4)" : "var(--red)";
    }
}

async function markAttendanceDriver() {
    const uidInput = document.getElementById("uidInput")?.value.trim();
    
    if (!uidInput) {
        showToast("Scan or enter UID Card Number", "error");
        return;
    }
    
    const attendanceData = {
        uid_card_no: uidInput,
        bus_id: STATE.user.extra.bus_id || "current",
        route_id: STATE.user.extra.route_id || "A",
    };
    
    const response = await fetchAPI(API_ENDPOINTS.DRIVER_MARK_ATTENDANCE, {
        method: "POST",
        body: attendanceData,
    });
    
    if (response) {
        showToast(`${response.message || "Attendance marked"} ✅`, "success");
        document.getElementById("uidInput").value = "";
    }
}

async function sendSOSAlert() {
    const message = document.getElementById("sosMessage")?.value || "EMERGENCY — Immediate assistance required";
    
    if (!confirm("Send SOS Alert? This will notify all admins and emergency contacts.")) {
        return;
    }
    
    navigator.geolocation.getCurrentPosition(
        async (position) => {
            const { latitude, longitude } = position.coords;
            
            const sosData = {
                bus_id: STATE.user.extra.bus_id || "current",
                driver_id: STATE.user.id,
                latitude,
                longitude,
                message,
            };
            
            const response = await fetchAPI(API_ENDPOINTS.DRIVER_SOS, {
                method: "POST",
                body: sosData,
            });
            
            if (response) {
                showToast("🚨 SOS Alert Sent! Emergency services notified.", "success");
            }
        },
        (error) => showToast("Could not get GPS location", "error")
    );
}

// ───────────────────────────────────────────────────────────────────────────────
// 9. ADMIN DASHBOARD FUNCTIONS
// ───────────────────────────────────────────────────────────────────────────────

async function loadAdminDashboard() {
    const hour = new Date().getHours();
    const greeting = hour < 12 ? "Good" : hour < 17 ? "Good Afternoon" : "Good Evening";
    const greetEl = document.getElementById("greetText");
    if (greetEl) greetEl.textContent = `${greeting}, ${STATE.user.name}! 👋`;
    
    const nameEl = document.getElementById("adminName");
    if (nameEl) nameEl.textContent = STATE.user.name;
    
    // Initialize Maps
    initializeAdminMaps();
    
    await loadAdminStats();
    await loadPendingStudents();
    await loadLiveLocations();
    await loadSOSAlerts();
}

async function loadAdminStats() {
    const response = await fetchAPI(API_ENDPOINTS.GET_ADMIN_STATS);
    if (!response) return;
    
    const stats = response.stats || {};
    
    const statCards = [
        { id: "statBuses", value: stats.buses_active || 0, label: "Active Buses", icon: "🚌" },
        { id: "statStudents", value: stats.total_students || 0, label: "Students", icon: "🎓" },
        { id: "statDrivers", value: stats.total_drivers || 0, label: "Drivers", icon: "👨‍✈️" },
        { id: "statPending", value: stats.pending_approvals || 0, label: "Pending", icon: "⏳" },
    ];
    
    statCards.forEach((stat) => {
        const el = document.getElementById(stat.id);
        if (el) {
            el.textContent = stat.value;
            const badge = document.getElementById(`nb-${stat.id.replace("stat", "").toLowerCase()}`);
            if (badge) badge.textContent = stat.value;
        }
    });
}

async function loadPendingStudents() {
    const tableBody = document.querySelector("#studentsPendingTable tbody") || 
                      document.querySelector("#approvalTable tbody");
    if (!tableBody) return;
    
    const response = await fetchAPI(API_ENDPOINTS.GET_STUDENTS_PENDING);
    if (!response || !response.students) {
        tableBody.innerHTML = "<tr><td colspan='5'>No pending students</td></tr>";
        return;
    }
    
    tableBody.innerHTML = "";
    response.students.forEach((student) => {
        const row = `
            <tr>
                <td>${student.full_name}</td>
                <td>${student.prn}</td>
                <td>${student.email}</td>
                <td>${student.branch} - ${student.year}</td>
                <td>
                    <button class="btn-sm btn-approve" onclick="approveStudent('${student._id}')">Approve</button>
                    <button class="btn-sm btn-reject" onclick="rejectStudent('${student._id}')">Reject</button>
                </td>
            </tr>
        `;
        tableBody.innerHTML += row;
    });
}

async function approveStudent(studentId) {
    if (!confirm("Approve this student registration?")) return;
    
    const response = await fetchAPI(API_ENDPOINTS.APPROVE_STUDENT, {
        method: "POST",
        body: { student_id: studentId },
    });
    
    if (response) {
        showToast("Student approved! ✅", "success");
        await loadPendingStudents();
        await loadAdminStats();
    }
}

async function rejectStudent(studentId) {
    if (!confirm("Reject this student registration?")) return;
    
    const response = await fetchAPI(API_ENDPOINTS.REJECT_STUDENT, {
        method: "POST",
        body: { student_id: studentId },
    });
    
    if (response) {
        showToast("Student registration rejected", "success");
        await loadPendingStudents();
        await loadAdminStats();
    }
}

async function loadLiveLocations() {
    const mapContainer = document.getElementById("liveMap");
    if (!mapContainer) return;
    
    const response = await fetchAPI(API_ENDPOINTS.GET_LIVE_LOCATIONS);
    if (!response || !response.locations) return;
    
    // Clear previous markers
    mapContainer.querySelectorAll(".bus-marker").forEach((marker) => marker.remove());
    
    // Add bus markers (simplified - actual map would use Leaflet/Mapbox)
    response.locations.forEach((location) => {
        const baseX = 50 + (location.longitude * 10) % 100;
        const baseY = 50 + (location.latitude * 10) % 100;
        
        const marker = document.createElement("div");
        marker.className = "bus-marker";
        marker.style.left = baseX + "%";
        marker.style.top = baseY + "%";
        marker.innerHTML = `🚌 ${location.bus_id} <span>${location.speed}km/h</span>`;
        marker.title = `Bus ${location.bus_id}: ${location.latitude.toFixed(4)}, ${location.longitude.toFixed(4)}`;
        mapContainer.appendChild(marker);
    });
}

/**
 * Load all buses for map display (called from admin.html)
 */
async function loadAllBuses() {
    console.log("🚌 Loading all buses for map...");
    
    // Validate session - TRY to recover but don't fail completely
    if (!STATE.isAuthenticated || !STATE.token) {
        console.warn("⚠️ Session not authenticated - attempting recovery...");
        const recovered = recoverSession();
        
        if (!recovered || !STATE.token) {
            console.warn("⚠️ Could not recover session - using demo buses");
            return generateDemoBuses();
        }
    }
    
    // Try to fetch real buses from API
    try {
        const response = await fetchAPI(API_ENDPOINTS.GET_LIVE_LOCATIONS);
        if (response && response.locations && response.locations.length > 0) {
            console.log(`✅ Loaded ${response.locations.length} buses from API`);
            return response.locations;
        } else {
            console.warn("⚠️ No buses in API response - using demo buses");
            return generateDemoBuses();
        }
    } catch (error) {
        console.error("❌ Error loading buses:", error);
        console.log("📦 Falling back to demo buses");
        return generateDemoBuses();
    }
}

/**
 * Generate demo buses if API is not available
 */
function generateDemoBuses() {
    console.log("📦 Generating demo buses for map...");
    return [
        { bus_id: "101", route_id: "A", latitude: 21.1500, longitude: 79.0900, speed: 25 },
        { bus_id: "102", route_id: "B", latitude: 21.1450, longitude: 79.0950, speed: 30 },
        { bus_id: "103", route_id: "C", latitude: 21.1400, longitude: 79.0850, speed: 20 },
        { bus_id: "104", route_id: "D", latitude: 21.1550, longitude: 79.0880, speed: 28 },
    ];
}

/**
 * Render full map with all buses using REAL Leaflet.js map
 */
async function renderFullMap() {
    console.log("🗺️  Rendering full map with buses (REAL MAP)...");
    
    // Try to recover session if not already authenticated
    if (!STATE.isAuthenticated || !STATE.token) {
        console.log("🔄 Session not ready - attempting recovery...");
        recoverSession();
        // Even if recovery fails, we'll still show the map with demo data
    }
    
    const mapContainer = document.getElementById("fullMap");
    if (!mapContainer) {
        console.warn("❌ Map container not found");
        showToast("Map container not found", "error");
        return;
    }
    
    // Load Leaflet if not already loaded
    if (!document.querySelector('link[href*="leaflet"]')) {
        console.log("📦 Loading Leaflet CSS...");
        const leafletCSS = document.createElement('link');
        leafletCSS.rel = 'stylesheet';
        leafletCSS.href = 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css';
        document.head.appendChild(leafletCSS);
    }
    
    if (typeof L === 'undefined') {
        console.log("📦 Loading Leaflet JS...");
        const leafletJS = document.createElement('script');
        leafletJS.src = 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js';
        leafletJS.onload = () => {
            console.log("✅ Leaflet loaded - initializing map");
            initializeRealMap();
        };
        document.head.appendChild(leafletJS);
        return;
    }
    
    // Leaflet already loaded
    initializeRealMap();
}

/**
 * Initialize the real Leaflet map and add bus markers
 */
async function initializeRealMap() {
    const mapContainer = document.getElementById("fullMap");
    if (!mapContainer) return;
    
    // Clear any existing map
    if (window.busMapInstance) {
        window.busMapInstance.remove();
    }
    
    // Create map centered on SVPCET Campus, Nagpur
    const defaultCenter = [21.1458, 79.0882];
    const map = L.map(mapContainer).setView(defaultCenter, 13);
    
    // Add OpenStreetMap tiles
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19,
    }).addTo(map);
    
    // Store map instance globally for later reference
    window.busMapInstance = map;
    
    console.log("✅ Leaflet map initialized");
    
    // Load buses and add markers
    const buses = await loadAllBuses();
    if (buses.length === 0) {
        console.warn("No buses to display");
        showToast("No active buses to display", "info");
        return;
    }
    
    // Add markers for each bus
    buses.forEach((bus) => {
        const lat = bus.latitude || 21.1458 + (Math.random() * 0.05 - 0.025);
        const lng = bus.longitude || 79.0882 + (Math.random() * 0.05 - 0.025);
        
        const busIcon = L.divIcon({
            html: `<div style="background: linear-gradient(135deg, #1aab55, #22d46a); color: white; padding: 6px 10px; border-radius: 20px; font-size: 12px; font-weight: 600; white-space: nowrap; box-shadow: 0 4px 12px rgba(34, 212, 106, 0.4); display: flex; align-items: center; gap: 4px;">🚌 Bus ${bus.bus_id}</div>`,
            className: 'bus-marker-icon',
            iconSize: [120, 30],
            iconAnchor: [60, 15],
        });
        
        const marker = L.marker([lat, lng], { icon: busIcon })
            .bindPopup(`
                <div style="font-weight: 600; color: #1aab55;">Bus ${bus.bus_id}</div>
                <div style="font-size: 12px;">Route: ${bus.route_id}</div>
                <div style="font-size: 12px;">Speed: ${bus.speed} km/h</div>
                <div style="font-size: 12px;">📍 ${lat.toFixed(4)}, ${lng.toFixed(4)}</div>
            `)
            .addTo(map);
        
        // Hover effect
        marker.on('mouseover', function() {
            this.openPopup();
        });
    });
    
    // Add a marker for SVPCET Campus
    const schoolIcon = L.divIcon({
        html: `<div style="background: #1aab55; color: white; padding: 8px; border-radius: 50%; font-size: 16px; display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 12px rgba(26, 171, 85, 0.4);">🏫</div>`,
        className: 'school-marker',
        iconSize: [32, 32],
        iconAnchor: [16, 16],
    });
    
    L.marker([21.1458, 79.0882], { icon: schoolIcon })
        .bindPopup('<strong>SVPCET Campus</strong><br>St. Vincent Pallotti College')
        .addTo(map);
    
    console.log(`✅ Rendered ${buses.length} buses on real map`);
    showToast(`📍 Showing ${buses.length} buses on map`, "success");
}

async function loadSOSAlerts() {
    const sosContainer = document.getElementById("sosAlerts");
    if (!sosContainer) return;
    
    const response = await fetchAPI(API_ENDPOINTS.GET_SOS_ALERTS);
    if (!response || !response.alerts) {
        sosContainer.innerHTML = "<p style='color: var(--muted);'>No SOS alerts</p>";
        return;
    }
    
    sosContainer.innerHTML = "";
    response.alerts.forEach((alert) => {
        const alertCard = `
            <div class="sos-alert-card" style="flex-direction: column;">
                <div style="display: flex; justify-content: space-between; width: 100%; align-items: center;">
                    <div>
                        <div style="font-weight: 600; color: var(--red);">🚨 SOS from ${alert.driver_name}</div>
                        <div style="font-size: 12px; color: var(--muted);">Bus ${alert.bus_id} • Route ${alert.route_id}</div>
                        <div style="font-size: 12px; margin-top: 4px;">${alert.message}</div>
                        <div style="font-size: 11px; color: var(--amber); margin-top: 4px;">📍 ${alert.latitude.toFixed(4)}, ${alert.longitude.toFixed(4)}</div>
                    </div>
                    <button class="btn-sm btn-resolve" onclick="resolveSOSAlert('${alert._id}')">Resolve</button>
                </div>
            </div>
        `;
        sosContainer.innerHTML += alertCard;
    });
    
    const badgeEl = document.getElementById("nb-sos");
    if (badgeEl) badgeEl.textContent = response.alerts.length;
}

async function resolveSOSAlert(alertId) {
    if (!confirm("Mark SOS as resolved?")) return;
    
    const response = await fetchAPI(API_ENDPOINTS.RESOLVE_SOS, {
        method: "POST",
        body: { alert_id: alertId },
    });
    
    if (response) {
        showToast("SOS Alert resolved ✅", "success");
        await loadSOSAlerts();
    }
}

// ───────────────────────────────────────────────────────────────────────────────
// 9.5 MAPMYINDIA INTEGRATION FOR ADMIN DASHBOARD
// ───────────────────────────────────────────────────────────────────────────────

/**
 * Initialize Admin Dashboard Maps with Real-Time Tracking
 */
async function initializeAdminMaps() {
    console.log("🗺️  Initializing Admin Maps with Real-Time Tracking...");
    
    // Wait for map tracker library to be available
    if (typeof window.MapMyIndiaTracker === 'undefined') {
        console.warn("⚠️  Waiting for MapMyIndia Tracker to load...");
        setTimeout(initializeAdminMaps, 500);
        return;
    }
    
    // Initialize Overview Map
    if (document.getElementById("overviewMap")) {
        window.MapMyIndiaTracker.init("overviewMap", [21.1458, 79.0882], 14);
        console.log("✓ Overview map initialized");
    }
    
    // Initialize Full Map
    if (document.getElementById("fullMap")) {
        window.MapMyIndiaTracker.init("fullMap", [21.1458, 79.0882], 13);
        
        // Start tracking all buses
        startAdminBusTracking();
        
        console.log("✓ Full map initialized with real-time tracking");
    }
}

/**
 * Start Real-Time Bus Tracking on Admin Maps
 */
function startAdminBusTracking() {
    console.log("📡 Starting real-time bus tracking for admin maps");
    
    STATE.pollingIntervals.adminTracking = setInterval(async () => {
        try {
            const response = await fetchAPI(API_ENDPOINTS.GET_LIVE_LOCATIONS);
            
            if (!response || !response.locations) return;
            
            // Update bus markers
            response.locations.forEach((location) => {
                window.MapMyIndiaTracker.addBusMarker({
                    bus_id: location.bus_id || "Unknown",
                    latitude: location.latitude,
                    longitude: location.longitude,
                    speed: location.speed || 0,
                    heading: location.heading || 0,
                    status: location.status || "on_route",
                    driver_name: location.driver_name || "Driver",
                    route_id: location.route_id || "Route",
                });
            });
            
            // Update timestamp
            const timeEl = document.getElementById("mapTime");
            if (timeEl) {
                const now = new Date();
                timeEl.textContent = `Last updated: ${now.toLocaleTimeString()}`;
            }
            
        } catch (error) {
            console.error("🔴 Error updating bus tracking:", error);
        }
    }, 5000); // Update every 5 seconds
}

/**
 * Display Bus Route on Map
 */
async function displayBusRoute(bus_id, route_id) {
    console.log(`📍 Displaying route for Bus ${bus_id} (Route ${route_id})`);
    
    try {
        const response = await fetchAPI(`/admin/buses/${bus_id}/route`);
        
        if (response && response.route_stops) {
            // Add route stops to map
            window.MapMyIndiaTracker.addRouteStops(
                route_id,
                response.route_stops.map(stop => ({
                    latitude: stop.latitude,
                    longitude: stop.longitude,
                    name: stop.name,
                }))
            );
            
            showToast(`Route ${route_id} displayed on map`, "success");
        }
    } catch (error) {
        console.error("Error displaying route:", error);
    }
}

/**
 * Center Map on Bus Location
 */
function centerOnBus(bus_id) {
    const marker = window.MapMyIndiaTracker.BUS_MARKERS[bus_id];
    
    if (marker) {
        const latlng = marker.getLatLng();
        window.MapMyIndiaTracker.centerMap(latlng.lat, latlng.lng, 16);
        marker.openPopup();
        showToast(`Centered on Bus ${bus_id}`, "success");
    } else {
        showToast(`Bus ${bus_id} not found on map`, "error");
    }
}

/**
 * Add Geofence Circle on Map
 */
function addSafeZone(latitude, longitude, radius_meters = 500) {
    window.MapMyIndiaTracker.addGeofence(latitude, longitude, radius_meters, "Safe Zone");
    showToast(`Safe zone added (${radius_meters}m radius)`, "success");
}

/**
 * Toggle Real-Time Tracking On/Off
 */
function toggleAdminTracking(isEnabled) {
    if (isEnabled) {
        startAdminBusTracking();
        showToast("Real-time tracking enabled 📡", "success");
    } else {
        if (STATE.pollingIntervals.adminTracking) {
            clearInterval(STATE.pollingIntervals.adminTracking);
            delete STATE.pollingIntervals.adminTracking;
        }
        showToast("Real-time tracking disabled", "info");
    }
}

/**
 * Export Bus Location Data to CSV
 */
async function exportBusLocationData() {
    try {
        const response = await fetchAPI(API_ENDPOINTS.GET_LIVE_LOCATIONS);
        
        if (!response || !response.locations) {
            showToast("No location data to export", "error");
            return;
        }
        
        // Create CSV content
        const headers = ["Bus ID", "Driver", "Route", "Latitude", "Longitude", "Speed (km/h)", "Status", "Timestamp"];
        const rows = response.locations.map(loc => [
            loc.bus_id,
            loc.driver_name || "Unknown",
            loc.route_id,
            loc.latitude.toFixed(6),
            loc.longitude.toFixed(6),
            loc.speed || 0,
            loc.status || "on_route",
            new Date(loc.timestamp).toISOString(),
        ]);
        
        const csv = [headers, ...rows]
            .map(row => row.map(cell => `"${cell}"`).join(","))
            .join("\n");
        
        // Download file
        const blob = new Blob([csv], { type: "text/csv" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `bus_locations_${new Date().toISOString().split('T')[0]}.csv`;
        a.click();
        
        showToast("Location data exported successfully ✅", "success");
        
    } catch (error) {
        console.error("Error exporting data:", error);
        showToast("Failed to export data", "error");
    }
}


// 10. UI UTILITIES & HELPERS
// ───────────────────────────────────────────────────────────────────────────────

function showToast(message, type = "info") {
    const toast = document.getElementById("toast");
    if (!toast) return;
    
    toast.textContent = message;
    toast.className = `toast show ${type}`;
    
    setTimeout(() => {
        toast.classList.remove("show");
    }, CONFIG.TOAST_DURATION);
}

function updateGreeting() {
    const elements = document.querySelectorAll("[id*='greeting'], [id*='greet']");
    elements.forEach((el) => {
        const hour = new Date().getHours();
        const greeting = hour < 12 ? "Good Morning" : hour < 17 ? "Good Afternoon" : "Good Evening";
        if (el.textContent.includes("Good")) {
            el.textContent = el.textContent.replace(/Good (Morning|Afternoon|Evening)/, greeting);
        }
    });
}

function updateCurrentTime() {
    const timeEl = document.getElementById("currentTime");
    if (timeEl) {
        const now = new Date();
        timeEl.textContent = now.toLocaleTimeString("en-US", { 
            hour: "2-digit", 
            minute: "2-digit", 
            hour12: true 
        });
    }
}

setInterval(updateCurrentTime, 1000);

// ───────────────────────────────────────────────────────────────────────────────
// 11. FORM UTILITIES
// ───────────────────────────────────────────────────────────────────────────────

function setupRoleTabs() {
    const roleTabs = document.querySelectorAll(".role-tab");
    roleTabs.forEach((tab) => {
        tab.addEventListener("click", function() {
            roleTabs.forEach((t) => t.classList.remove("active"));
            this.classList.add("active");
        });
    });
    
    // Set first role as default
    if (roleTabs.length > 0) {
        roleTabs[0].classList.add("active");
    }
}

function setupFormModeTabs() {
    const modeBtns = document.querySelectorAll(".mode-btn");
    modeBtns.forEach((btn) => {
        btn.addEventListener("click", function() {
            const mode = this.dataset.mode;
            
            // Update button state
            modeBtns.forEach((b) => b.classList.remove("active"));
            this.classList.add("active");
            
            // Update form visibility
            document.querySelectorAll(".form-section").forEach((section) => {
                section.classList.remove("active");
            });
            
            const formId = mode === "login" ? "loginForm" : "registerForm";
            document.getElementById(formId)?.classList.add("active");
        });
    });
}

// Initialize on page load
window.addEventListener("DOMContentLoaded", () => {
    setupRoleTabs();
    setupFormModeTabs();
});

// ───────────────────────────────────────────────────────────────────────────────
// 12. DATA VALIDATION & SANITIZATION
// ───────────────────────────────────────────────────────────────────────────────

function validateEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

function validateMobile(mobile) {
    const mobileRegex = /^[6-9]\d{9}$/;
    return mobileRegex.test(mobile);
}

function validatePassword(password) {
    return password.length >= 8;
}

function sanitizeInput(input) {
    return input.replace(/[<>\"']/g, "");
}

// ───────────────────────────────────────────────────────────────────────────────
// 13. EVENT LISTENERS & INITIALIZATION
// ───────────────────────────────────────────────────────────────────────────────

// Login form submission
document.addEventListener("DOMContentLoaded", () => {
    const submitLoginBtn = document.querySelector("#loginForm .btn-submit");
    if (submitLoginBtn) {
        submitLoginBtn.addEventListener("click", handleLoginSubmit);
    }
    
    const submitRegisterBtn = document.querySelector("#registerForm .btn-submit");
    if (submitRegisterBtn) {
        submitRegisterBtn.addEventListener("click", handleRegisterSubmit);
    }
});

// Logout button
document.addEventListener("DOMContentLoaded", () => {
    const logoutBtns = document.querySelectorAll(".btn-logout");
    logoutBtns.forEach((btn) => {
        btn.addEventListener("click", logout);
    });
});

// ───────────────────────────────────────────────────────────────────────────────
// 14. EXPORT FOR CONSOLE TESTING
// ───────────────────────────────────────────────────────────────────────────────

window.BusTrackApp = {
    STATE,
    CONFIG,
    fetchAPI,
    handleLoginSubmit,
    handleRegisterSubmit,
    logout,
    showToast,
    loadStudentDashboard,
    loadDriverDashboard,
    loadAdminDashboard,
};

console.log("✅ SVPCET BusTrack App Ready");
console.log("💡 Use window.BusTrackApp for debugging");
