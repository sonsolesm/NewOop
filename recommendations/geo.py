"""Small geo utilities. No external geo library required for this scope."""

from math import asin, cos, radians, sin, sqrt

EARTH_RADIUS_KM = 6371.0


def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance between two lat/lon points, in kilometres."""
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_KM * asin(sqrt(a))


def nearest_point(lat: float, lon: float, points):
    """Return (point, distance_km) for the closest of `points`, or (None, None)."""
    if not points:
        return None, None

    closest = min(points, key=lambda p: haversine_distance_km(lat, lon, p.latitude, p.longitude))
    distance = haversine_distance_km(lat, lon, closest.latitude, closest.longitude)
    return closest, round(distance, 2)
