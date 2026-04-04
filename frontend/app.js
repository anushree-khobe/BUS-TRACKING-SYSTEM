// ═══════════════════════════════════════════════════════════════════════
// SVPCET BusTrack — app.js  (shared utilities)
// St. Vincent Pallotti College of Engineering & Technology, Nagpur
// ═══════════════════════════════════════════════════════════════════════

// ── API Base URL (empty = same origin, works when served via FastAPI) ─
window.API_BASE = '';

// ── Storage Keys (ONE standard set used everywhere) ──────────────────
const STORAGE_KEYS = {
    TOKEN:  'token',
    ROLE:   'role',
    NAME:   'name',
    UID:    'user_id',
    EXTRA:  'extra',
};

// ── Page Map ──────────────────────────────────────────────────────────
const PAGE_MAP = {
    student: 'dashboard.html',
    driver:  'driver.html',
    admin:   'admin.html',
};

// ── Global Logout (called by all pages) ──────────────────────────────
window.logout = function () {
    Object.values(STORAGE_KEYS).forEach(k => localStorage.removeItem(k));
    // Also clean up any legacy keys
    ['bustrack_access_token','bustrack_user','bustrack_role','bustrack_last_activity'].forEach(k=>localStorage.removeItem(k));
    window.location.href = 'index.html';
};

// ── Auth Guard (call from any protected page) ─────────────────────────
window.requireAuth = function () {
    const token = localStorage.getItem(STORAGE_KEYS.TOKEN);
    if (!token) { window.location.href = 'index.html'; return false; }
    return true;
};

// ── Greeting helper ───────────────────────────────────────────────────
window.getGreeting = function () {
    const h = new Date().getHours();
    return h < 12 ? 'Good Morning' : h < 17 ? 'Good Afternoon' : 'Good Evening';
};

// ── Toast helper (fallback if page doesn't define its own) ────────────
if (!window.toast) {
    window.toast = function (msg, type = 'success') {
        const t = document.getElementById('toast');
        if (!t) return;
        t.textContent = (type === 'success' ? '✅ ' : '⚠️ ') + msg;
        t.className = 'toast show ' + (type === 'success' ? 'success' : 'error');
        setTimeout(() => t.classList.remove('show'), 3500);
    };
}

console.log('✅ SVPCET BusTrack app.js loaded — API Base:', window.API_BASE || '(same origin)');
