// ═══════════════════════════════════════════════════════════════════════════════
// SVPCET BusTrack — MapMyIndia Integration Module
// Real-time GPS Tracking & Live Map Display
// ═══════════════════════════════════════════════════════════════════════════════

/**
 * MapMyIndia Configuration
 * Documentation: https://www.mapmyindia.com/api/advanced-maps/doc/
 */

const MAPMYINDIA_CONFIG = {
    API_KEY: "",  // Will be loaded from server
    MAP_STYLE: "https://mt0.google.com/vt/lyrs=m&hl=en&gl=IN&x={x}&y={y}&z={z}",
    DEFAULT_ZOOM: 14,
    DEFAULT_CENTER: [21.1458, 79.0882],  // SVPCET Campus, Nagpur
    REFRESH_INTERVAL: 5000,  // 5 seconds
};

// ─────────────────────────────────────────────────────────────────────────────
// MAP INSTANCE & STATE
// ─────────────────────────────────────────────────────────────────────────────

let MAP_INSTANCE = null;
let BUS_MARKERS = {};
let GEO_MARKERS = {};
let ROUTE_LINES = {};

// ─────────────────────────────────────────────────────────────────────────────
// MAP INITIALIZATION
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Initialize Map with Basic OpenStreetMap (fallback if MapMyIndia unavailable)
 * Uses Leaflet for map rendering
 */
function initializeMap(elementId, center = MAPMYINDIA_CONFIG.DEFAULT_CENTER, zoom = MAPMYINDIA_CONFIG.DEFAULT_ZOOM) {
    console.log("🗺️  Initializing Map...");
    
    const mapContainer = document.getElementById(elementId);
    if (!mapContainer) {
        console.error(`❌ Map container not found: ${elementId}`);
        return null;
    }
    
    // Load Leaflet CSS if not already loaded
    if (!document.querySelector('link[href*="leaflet"]')) {
        const leafletCSS = document.createElement('link');
        leafletCSS.rel = 'stylesheet';
        leafletCSS.href = 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css';
        document.head.appendChild(leafletCSS);
    }
    
    // Load Leaflet JS if not already loaded
    if (typeof L === 'undefined') {
        const leafletJS = document.createElement('script');
        leafletJS.src = 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js';
        leafletJS.onload = () => {
            MAP_INSTANCE = createLeafletMap(elementId, center, zoom);
            console.log("✅ Leaflet Map Initialized");
        };
        document.head.appendChild(leafletJS);
        return null;
    }
    
    MAP_INSTANCE = createLeafletMap(elementId, center, zoom);
    return MAP_INSTANCE;
}

/**
 * Create Leaflet Map Instance
 */
function createLeafletMap(elementId, center, zoom) {
    try {
        const map = L.map(elementId).setView(center, zoom);
        
        // Add OpenStreetMap tiles (fallback)
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors',
            maxZoom: 19,
        }).addTo(map);
        
        // Add OpenTopoMap for better terrain
        L.tileLayer('https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenTopoMap',
            maxZoom: 17,
            opacity: 0.7,
        }).addTo(map);
        
        console.log("✅ Leaflet Map Created Successfully");
        return map;
    } catch (error) {
        console.error("❌ Error creating Leaflet map:", error);
        return null;
    }
}

// ─────────────────────────────────────────────────────────────────────────────
// BUS MARKERS & TRACKING
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Add or Update Bus Marker on Map
 */
function addBusMarker(busMeta) {
    const { bus_id, latitude, longitude, speed, heading, status, driver_name, route_id } = busMeta;
    
    if (!MAP_INSTANCE) {
        console.warn("⚠️  Map not initialized");
        return;
    }
    
    try {
        // Remove old marker if exists
        if (BUS_MARKERS[bus_id]) {
            MAP_INSTANCE.removeLayer(BUS_MARKERS[bus_id]);
        }
        
        // Create custom icon
        const busIcon = L.divIcon({
            html: `
                <div style="
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    width: 40px;
                    height: 40px;
                    background: linear-gradient(135deg, #12803f, #1aab55);
                    border-radius: 50%;
                    border: 3px solid #ffffff;
                    box-shadow: 0 0 10px rgba(26,171,85,0.6);
                    font-size: 20px;
                    color: white;
                    font-weight: bold;
                    transform: rotate(${heading || 0}deg);
                    cursor: pointer;
                    transition: all 0.3s ease;
                " title="Bus ${bus_id}">
                    🚌
                </div>
            `,
            iconSize: [40, 40],
            className: 'bus-marker-icon',
        });
        
        // Create marker
        const marker = L.marker([latitude, longitude], { icon: busIcon })
            .addTo(MAP_INSTANCE)
            .bindPopup(`
                <div style="font-size: 12px; color: #333;">
                    <strong>Bus ${bus_id}</strong><br/>
                    Route: ${route_id}<br/>
                    Driver: ${driver_name}<br/>
                    Speed: ${speed} km/h<br/>
                    Status: ${status}<br/>
                    Lat: ${latitude.toFixed(4)}<br/>
                    Lng: ${longitude.toFixed(4)}
                </div>
            `);
        
        BUS_MARKERS[bus_id] = marker;
        
        // Draw route line if moving
        if (heading && ROUTE_LINES[bus_id]) {
            updateBusRoute(bus_id, latitude, longitude);
        }
        
        console.log(`✓ Bus ${bus_id} marker updated at [${latitude.toFixed(4)}, ${longitude.toFixed(4)}]`);
        
    } catch (error) {
        console.error(`❌ Error adding bus marker:`, error);
    }
}

/**
 * Update Route Line for Bus
 */
function updateBusRoute(bus_id, latitude, longitude) {
    const routeLine = ROUTE_LINES[bus_id];
    
    if (routeLine) {
        const points = routeLine.getLatLngs();
        points.push([latitude, longitude]);
        
        // Keep only last 50 points to avoid performance issues
        if (points.length > 50) {
            points.shift();
        }
        
        routeLine.setLatLngs(points);
    } else {
        // Create new route line
        const polyline = L.polyline([[latitude, longitude]], {
            color: '#1aab55',
            weight: 3,
            opacity: 0.7,
            dashArray: '5, 5',
        }).addTo(MAP_INSTANCE);
        
        ROUTE_LINES[bus_id] = polyline;
    }
}

/**
 * Remove Bus Marker from Map
 */
function removeBusMarker(bus_id) {
    if (BUS_MARKERS[bus_id]) {
        MAP_INSTANCE.removeLayer(BUS_MARKERS[bus_id]);
        delete BUS_MARKERS[bus_id];
    }
    
    if (ROUTE_LINES[bus_id]) {
        MAP_INSTANCE.removeLayer(ROUTE_LINES[bus_id]);
        delete ROUTE_LINES[bus_id];
    }
}

/**
 * Clear All Bus Markers
 */
function clearAllBusMarkers() {
    Object.keys(BUS_MARKERS).forEach(bus_id => removeBusMarker(bus_id));
}

// ─────────────────────────────────────────────────────────────────────────────
// ROUTE STOPS & DESTINATIONS
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Add Route Stops to Map
 */
function addRouteStops(route_id, stops, color = '#22d46a') {
    if (!MAP_INSTANCE) return;
    
    try {
        stops.forEach((stop, index) => {
            const stopIcon = L.divIcon({
                html: `
                    <div style="
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        width: 32px;
                        height: 32px;
                        background: ${color};
                        border-radius: 50%;
                        border: 2px solid white;
                        font-size: 14px;
                        color: white;
                        font-weight: bold;
                    ">
                        ${index + 1}
                    </div>
                `,
                iconSize: [32, 32],
                className: 'route-stop-icon',
            });
            
            const marker = L.marker([stop.latitude, stop.longitude], { icon: stopIcon })
                .addTo(MAP_INSTANCE)
                .bindPopup(`
                    <div style="font-size: 12px;">
                        <strong>Stop ${index + 1}: ${stop.name}</strong><br/>
                        ${stop.distance_km ? `Distance: ${stop.distance_km} km` : ''}
                    </div>
                `);
            
            GEO_MARKERS[`${route_id}-stop-${index}`] = marker;
        });
        
        console.log(`✓ Added ${stops.length} stops for Route ${route_id}`);
        
    } catch (error) {
        console.error("❌ Error adding route stops:", error);
    }
}

/**
 * Add Geofence Circle on Map
 */
function addGeofence(latitude, longitude, radius_meters = 1000, label = "Zone") {
    if (!MAP_INSTANCE) return;
    
    try {
        const circle = L.circle([latitude, longitude], {
            color: '#ff4444',
            fillColor: '#ff4444',
            fillOpacity: 0.1,
            radius: radius_meters,
            weight: 2,
            dashArray: '5, 5',
        }).addTo(MAP_INSTANCE)
            .bindPopup(`<strong>${label}</strong><br/>Radius: ${radius_meters}m`);
        
        GEO_MARKERS[`geofence-${Date.now()}`] = circle;
        console.log(`✓ Geofence added: ${label}`);
        
    } catch (error) {
        console.error("❌ Error adding geofence:", error);
    }
}

// ─────────────────────────────────────────────────────────────────────────────
// MAP INTERACTIONS
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Center Map on Location with Animation
 */
function centerMap(latitude, longitude, zoom = 16) {
    if (!MAP_INSTANCE) return;
    
    try {
        MAP_INSTANCE.setView([latitude, longitude], zoom, {
            animate: true,
            duration: 1,
        });
    } catch (error) {
        console.error("❌ Error centering map:", error);
    }
}

/**
 * Fit Map Bounds to Multiple Markers
 */
function fitMapBounds(coordinates) {
    if (!MAP_INSTANCE) return;
    
    try {
        if (coordinates.length === 0) return;
        
        const bounds = L.latLngBounds(coordinates);
        MAP_INSTANCE.fitBounds(bounds, { padding: [50, 50] });
    } catch (error) {
        console.error("❌ Error fitting bounds:", error);
    }
}

/**
 * Add Distance Measurement Tool
 */
function enableDistanceMeasurement() {
    if (!MAP_INSTANCE) return;
    
    let isDrawing = false;
    let startPoint = null;
    
    MAP_INSTANCE.on('click', function(e) {
        if (!isDrawing) {
            startPoint = e.latlng;
            isDrawing = true;
            
            // Show temporary marker
            L.marker(startPoint).addTo(MAP_INSTANCE)
                .bindPopup('📍 Start Point').openPopup();
        } else {
            const endPoint = e.latlng;
            const distance = MAP_INSTANCE.distance(startPoint, endPoint) / 1000;
            
            // Draw line
            L.polyline([startPoint, endPoint], {
                color: '#ff1744',
                weight: 2,
                opacity: 0.7,
            }).addTo(MAP_INSTANCE);
            
            // Show distance
            L.marker(endPoint).addTo(MAP_INSTANCE)
                .bindPopup(`📍 End Point<br/>Distance: ${distance.toFixed(2)} km`);
            
            console.log(`Distance: ${distance.toFixed(2)} km`);
            isDrawing = false;
            startPoint = null;
        }
    });
}

// ─────────────────────────────────────────────────────────────────────────────
// REAL-TIME TRACKING
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Start Real-Time Bus Tracking
 */
function startRealTimeTracking(bus_id) {
    console.log(`📡 Starting real-time tracking for Bus ${bus_id}`);
    
    const trackingInterval = setInterval(async () => {
        try {
            const response = await window.BusTrackApp.fetchAPI(`/admin/locations?bus_id=${bus_id}`);
            
            if (response && response.locations && response.locations.length > 0) {
                const location = response.locations[0];
                
                addBusMarker({
                    bus_id: location.bus_id,
                    latitude: location.latitude,
                    longitude: location.longitude,
                    speed: location.speed || 0,
                    heading: location.heading || 0,
                    status: location.status || "on_route",
                    driver_name: location.driver_name || "Unknown",
                    route_id: location.route_id,
                });
            }
        } catch (error) {
            console.error("Error fetching tracking data:", error);
        }
    }, MAPMYINDIA_CONFIG.REFRESH_INTERVAL);
    
    return trackingInterval;
}

/**
 * Start Realtime Tracking for All Buses
 */
function startAllBusTracking() {
    console.log("🚌 Starting real-time tracking for all buses");
    
    const trackingInterval = setInterval(async () => {
        try {
            const response = await window.BusTrackApp.fetchAPI("/admin/locations");
            
            if (response && response.locations) {
                response.locations.forEach(location => {
                    addBusMarker({
                        bus_id: location.bus_id,
                        latitude: location.latitude,
                        longitude: location.longitude,
                        speed: location.speed || 0,
                        heading: location.heading || 0,
                        status: location.status || "on_route",
                        driver_name: location.driver_name || "Unknown",
                        route_id: location.route_id,
                    });
                });
                
                // Auto-center on markers
                const coords = response.locations.map(loc => [loc.latitude, loc.longitude]);
                fitMapBounds(coords);
            }
        } catch (error) {
            console.error("Error fetching all bus locations:", error);
        }
    }, MAPMYINDIA_CONFIG.REFRESH_INTERVAL);
    
    return trackingInterval;
}

/**
 * Get User's Current Location
 */
async function getUserLocation() {
    return new Promise((resolve, reject) => {
        if (!navigator.geolocation) {
            reject(new Error("Geolocation not supported"));
            return;
        }
        
        navigator.geolocation.getCurrentPosition(
            (position) => {
                resolve({
                    latitude: position.coords.latitude,
                    longitude: position.coords.longitude,
                    accuracy: position.coords.accuracy,
                    speed: position.coords.speed,
                    heading: position.coords.heading,
                });
            },
            (error) => reject(error),
            {
                enableHighAccuracy: true,
                timeout: 10000,
                maximumAge: 0,
            }
        );
    });
}

/**
 * Watch User's Location in Real-Time
 */
function watchUserLocation(onLocationUpdate) {
    if (!navigator.geolocation) {
        console.error("Geolocation not supported");
        return null;
    }
    
    return navigator.geolocation.watchPosition(
        (position) => {
            const location = {
                latitude: position.coords.latitude,
                longitude: position.coords.longitude,
                accuracy: position.coords.accuracy,
                speed: position.coords.speed,
                heading: position.coords.heading,
                timestamp: new Date(),
            };
            
            if (onLocationUpdate) {
                onLocationUpdate(location);
            }
            
            // Update user marker on map
            if (MAP_INSTANCE) {
                if (GEO_MARKERS.userLocation) {
                    MAP_INSTANCE.removeLayer(GEO_MARKERS.userLocation);
                }
                
                const userIcon = L.divIcon({
                    html: `
                        <div style="
                            width: 30px;
                            height: 30px;
                            background: #4488ff;
                            border-radius: 50%;
                            border: 3px solid white;
                            box-shadow: 0 0 10px rgba(68,136,255,0.6);
                        "></div>
                    `,
                    iconSize: [30, 30],
                });
                
                const marker = L.marker([location.latitude, location.longitude], { icon: userIcon })
                    .addTo(MAP_INSTANCE)
                    .bindPopup("📍 You are here");
                
                GEO_MARKERS.userLocation = marker;
            }
        },
        (error) => console.error("Geolocation error:", error),
        {
            enableHighAccuracy: true,
            timeout: 10000,
            maximumAge: 0,
        }
    );
}

// ─────────────────────────────────────────────────────────────────────────────
// EXPORT FUNCTIONS
// ─────────────────────────────────────────────────────────────────────────────

window.MapMyIndiaTracker = {
    // Initialization
    init: initializeMap,
    
    // Bus Management
    addBusMarker,
    removeBusMarker,
    clearAllBusMarkers,
    
    // Route Management
    addRouteStops,
    addGeofence,
    
    // Map Controls
    centerMap,
    fitMapBounds,
    enableDistanceMeasurement,
    
    // Real-time Tracking
    startRealTimeTracking,
    startAllBusTracking,
    
    // Location Services
    getUserLocation,
    watchUserLocation,
    
    // Utilities
    MAP_INSTANCE,
    BUS_MARKERS,
    GEO_MARKERS,
};

console.log("✅ MapMyIndia Tracker module loaded");
