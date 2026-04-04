# ─────────────────────────────────────────────────────────────────────
# SVPCET BusTrack — MapMyIndia Integration Module
# Real-time GPS Tracking & Location Services
# ─────────────────────────────────────────────────────────────────────

import httpx
import os
from typing import Optional, Dict, List, Tuple
from datetime import datetime
from pydantic import BaseModel

# ─── CONFIGURATION ──────────────────────────────────────────────────────
MAPMYINDIA_API_KEY = os.getenv("MAPMYINDIA_API_KEY", "")
MAPMYINDIA_BASE_URL = "https://apis.mapmyindia.com"

# SVPCET College Location (Nagpur)
SVPCET_LAT = 21.1458
SVPCET_LNG = 79.0882
SVPCET_NAME = "SVPCET, Nagpur"

# Bus Routes and Stops (Demo Data)
ROUTES_CONFIG = {
    "A": {
        "name": "Route A - Bardi to Campus",
        "color": "#1aab55",
        "stops": [
            {"name": "Bardi Chowk", "lat": 21.1320, "lng": 79.0850},
            {"name": "Cotton Market", "lat": 21.1380, "lng": 79.0865},
            {"name": "SVPCET Campus", "lat": 21.1458, "lng": 79.0882},
        ],
    },
    "B": {
        "name": "Route B - Manewada to Campus",
        "color": "#22d46a",
        "stops": [
            {"name": "Manewada Ring Road", "lat": 21.1520, "lng": 79.0920},
            {"name": "Ameerpeth", "lat": 21.1490, "lng": 79.0905},
            {"name": "SVPCET Campus", "lat": 21.1458, "lng": 79.0882},
        ],
    },
    "C": {
        "name": "Route C - Chatrapati Nagar to Campus",
        "color": "#4488ff",
        "stops": [
            {"name": "Chatrapati Nagar Square", "lat": 21.1400, "lng": 79.1020},
            {"name": "VIT Road", "lat": 21.1430, "lng": 79.0950},
            {"name": "SVPCET Campus", "lat": 21.1458, "lng": 79.0882},
        ],
    },
    "D": {
        "name": "Route D - Dharampeth to Campus",
        "color": "#ff6b6b",
        "stops": [
            {"name": "Dharampeth", "lat": 21.1280, "lng": 79.0750},
            {"name": "Zero Mile", "lat": 21.1360, "lng": 79.0800},
            {"name": "SVPCET Campus", "lat": 21.1458, "lng": 79.0882},
        ],
    },
}

# ─── PYDANTIC MODELS ────────────────────────────────────────────────────
class LocationCoords(BaseModel):
    latitude: float
    longitude: float
    accuracy: Optional[float] = None
    heading: Optional[float] = None
    speed: Optional[float] = None

class ReverseGeocodeResult(BaseModel):
    formatted_address: str
    city: str
    state: str
    postal_code: Optional[str] = None
    latitude: float
    longitude: float

class RouteStop(BaseModel):
    name: str
    latitude: float
    longitude: float
    distance_from_current: Optional[float] = None

class BusLocation(BaseModel):
    bus_id: str
    driver_id: str
    route_id: str
    latitude: float
    longitude: float
    speed: float
    heading: float
    address: Optional[str] = None
    timestamp: datetime
    status: str = "on_route"

# ─────────────────────────────────────────────────────────────────────────
# MAPmyindia API FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────

async def reverse_geocode(latitude: float, longitude: float) -> Optional[ReverseGeocodeResult]:
    """
    Convert GPS coordinates to human-readable address using MapMyIndia Reverse Geocoding API
    
    Args:
        latitude: GPS latitude coordinate
        longitude: GPS longitude coordinate
    
    Returns:
        ReverseGeocodeResult with address details or None if API call fails
    """
    if not MAPMYINDIA_API_KEY:
        print("⚠️  MapMyIndia API Key not configured. Using fallback address.")
        return None
    
    try:
        async with httpx.AsyncClient() as client:
            url = f"{MAPMYINDIA_BASE_URL}/advancedmaps/v1/rev_geocode"
            params = {
                "lat": latitude,
                "lng": longitude,
                "key": MAPMYINDIA_API_KEY,
                "region": "IND",
            }
            
            response = await client.get(url, params=params, timeout=5.0)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get("results") and len(data["results"]) > 0:
                    result = data["results"][0]
                    
                    return ReverseGeocodeResult(
                        formatted_address=result.get("formatted_address", "Address not found"),
                        city=result.get("city", ""),
                        state=result.get("state", ""),
                        postal_code=result.get("postal_code"),
                        latitude=latitude,
                        longitude=longitude,
                    )
            
            print(f"🔴 Reverse geocode error: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Reverse geocode exception: {e}")
        return None

async def get_distance_and_route(
    origin_lat: float,
    origin_lng: float,
    dest_lat: float,
    dest_lng: float
) -> Optional[Dict]:
    """
    Calculate distance and get route between two coordinates using MapMyIndia Matrix API
    
    Args:
        origin_lat, origin_lng: Starting coordinates
        dest_lat, dest_lng: Destination coordinates
    
    Returns:
        Dictionary with distance, duration, and polyline or None if API call fails
    """
    if not MAPMYINDIA_API_KEY:
        print("⚠️  MapMyIndia API Key not configured. Using fallback distance.")
        # Fallback: simple distance calculation
        lat_diff = (dest_lat - origin_lat) * 111  # km
        lng_diff = (dest_lng - origin_lng) * 111 * abs(__import__('math').cos(__import__('math').radians(origin_lat)))
        distance = (__import__('math').sqrt(lat_diff**2 + lng_diff**2))
        return {
            "distance_km": round(distance, 2),
            "distance_meters": round(distance * 1000, 0),
            "duration_seconds": int(distance * 60),
            "status": "estimated"
        }
    
    try:
        async with httpx.AsyncClient() as client:
            url = f"{MAPMYINDIA_BASE_URL}/advancedmap/v1/distance"
            params = {
                "coordinates": f"{origin_lng},{origin_lat};{dest_lng},{dest_lat}",
                "key": MAPMYINDIA_API_KEY,
            }
            
            response = await client.get(url, params=params, timeout=5.0)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get("results") and len(data["results"]) > 0:
                    result = data["results"][0]
                    
                    return {
                        "distance_km": result.get("distance", 0) / 1000,
                        "distance_meters": result.get("distance", 0),
                        "duration_seconds": result.get("duration", 0),
                        "status": "actual"
                    }
            
            return None
            
    except Exception as e:
        print(f"❌ Distance calculation exception: {e}")
        return None

async def get_route_polyline(
    origin_lat: float,
    origin_lng: float,
    dest_lat: float,
    dest_lng: float
) -> Optional[List[Tuple[float, float]]]:
    """
    Get polyline (path) between two coordinates for drawing on map
    
    Args:
        origin_lat, origin_lng: Starting coordinates
        dest_lat, dest_lng: Destination coordinates
    
    Returns:
        List of [lat, lng] coordinates forming the route polyline
    """
    if not MAPMYINDIA_API_KEY:
        # Fallback: straight line between points
        return [[origin_lat, origin_lng], [dest_lat, dest_lng]]
    
    try:
        async with httpx.AsyncClient() as client:
            url = f"{MAPMYINDIA_BASE_URL}/advancedmap/v1/route"
            params = {
                "coordinates": f"{origin_lng},{origin_lat};{dest_lng},{dest_lat}",
                "key": MAPMYINDIA_API_KEY,
                "profile": "driving",
                "overview": "full",
            }
            
            response = await client.get(url, params=params, timeout=5.0)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get("routes") and len(data["routes"]) > 0:
                    route = data["routes"][0]
                    
                    # Decode polyline if available
                    if route.get("overview_polyline"):
                        polyline = route["overview_polyline"]["points"]
                        # Decode encoded polyline
                        coordinates = decode_polyline(polyline)
                        return [[lat, lng] for lat, lng in coordinates]
            
            return [[origin_lat, origin_lng], [dest_lat, dest_lng]]
            
    except Exception as e:
        print(f"❌ Route polyline exception: {e}")
        return [[origin_lat, origin_lng], [dest_lat, dest_lng]]

def decode_polyline(encoded_polyline: str) -> List[Tuple[float, float]]:
    """Decode Google/MapMyIndia polyline encoding format"""
    polyline = encoded_polyline
    index, lat, lng = 0, 0, 0
    coordinates = []
    changes = {"latitude": 0, "longitude": 0}
    
    while index < len(polyline):
        for unit in ["latitude", "longitude"]:
            shift, result = 0, 0
            
            while True:
                byte = ord(polyline[index]) - 63
                index += 1
                result |= (byte & 0x1f) << shift
                shift += 5
                
                if not byte >= 0x20:
                    break
            
            if result & 1:
                changes[unit] = ~(result >> 1)
            else:
                changes[unit] = result >> 1
        
        lat += changes["latitude"]
        lng += changes["longitude"]
        
        coordinates.append((lat / 1e5, lng / 1e5))
    
    return coordinates

def get_route_config(route_id: str) -> Optional[Dict]:
    """Get route configuration and stops"""
    return ROUTES_CONFIG.get(route_id)

def get_all_routes() -> Dict:
    """Get all routes with their stops"""
    return ROUTES_CONFIG

def calculate_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Calculate simple distance between two coordinates in kilometers"""
    import math
    
    R = 6371  # Earth's radius in kilometers
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lng = math.radians(lng2 - lng1)
    
    a = math.sin(delta_lat / 2) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lng / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    distance = R * c
    
    return round(distance, 2)

def find_nearest_stop(latitude: float, longitude: float, route_id: str) -> Optional[Dict]:
    """Find nearest bus stop on a route"""
    route = get_route_config(route_id)
    if not route:
        return None
    
    nearest = None
    min_distance = float('inf')
    
    for stop in route["stops"]:
        distance = calculate_distance(latitude, longitude, stop["lat"], stop["lng"])
        if distance < min_distance:
            min_distance = distance
            nearest = {**stop, "distance_km": distance}
    
    return nearest

# ─────────────────────────────────────────────────────────────────────────
# EXPORT ALL FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────

__all__ = [
    "reverse_geocode",
    "get_distance_and_route",
    "get_route_polyline",
    "decode_polyline",
    "get_route_config",
    "get_all_routes",
    "calculate_distance",
    "find_nearest_stop",
    "ROUTES_CONFIG",
    "SVPCET_LAT",
    "SVPCET_LNG",
    "SVPCET_NAME",
    "MAPMYINDIA_API_KEY",
]
