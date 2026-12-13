"""Exact Inmarsat-3 F1 7th-arc geometry and open-ocean corridor masking."""
from __future__ import annotations
import numpy as np

EARTH_RADIUS_KM = 6371.0
NM_TO_KM = 1.852

# Frozen Inmarsat-3 F1 parameters at 2014-03-08 00:19:29 UTC
SAT_LAT_DEG = 1.64
SAT_LON_DEG = 64.53
ARC7_CENTRAL_ANGLE_DEG = 45.32
ARC7_SURFACE_RADIUS_KM = EARTH_RADIUS_KM * np.deg2rad(ARC7_CENTRAL_ANGLE_DEG)  # ~5039.37 km
CORRIDOR_HALF_WIDTH_NM = 100.0
CORRIDOR_HALF_WIDTH_KM = CORRIDOR_HALF_WIDTH_NM * NM_TO_KM  # 185.2 km

# Open-ocean bulk bounding box covering 20S-40S +/- 100 NM along the 7th arc without edge clipping
BBOX_LON_MIN = 78.0
BBOX_LON_MAX = 110.0
BBOX_LAT_MIN = -40.0
BBOX_LAT_MAX = -20.0


def haversine_km(lat1_deg: np.ndarray | float, lon1_deg: np.ndarray | float,
                 lat2_deg: np.ndarray | float, lon2_deg: np.ndarray | float) -> np.ndarray:
    """Great-circle distance in km on a sphere of radius EARTH_RADIUS_KM."""
    lat1 = np.deg2rad(lat1_deg)
    lon1 = np.deg2rad(lon1_deg)
    lat2 = np.deg2rad(lat2_deg)
    lon2 = np.deg2rad(lon2_deg)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat / 2.0) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2.0) ** 2
    a = np.clip(a, 0.0, 1.0)
    return 2.0 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(a))


def distance_to_7th_arc_km(lat_deg: np.ndarray | float, lon_deg: np.ndarray | float) -> np.ndarray:
    """Signed orthogonal distance (km) from the 7th arc (positive = farther east/south from satellite)."""
    d_sat = haversine_km(SAT_LAT_DEG, SAT_LON_DEG, lat_deg, lon_deg)
    return d_sat - ARC7_SURFACE_RADIUS_KM


def seventh_arc_lon_for_lat(lat_deg: np.ndarray | float) -> np.ndarray:
    """East-branch longitude (deg E) of the 7th arc for given latitude(s) in [-40, -20]."""
    lat1 = np.deg2rad(SAT_LAT_DEG)
    lat2 = np.deg2rad(lat_deg)
    psi = np.deg2rad(ARC7_CENTRAL_ANGLE_DEG)
    cos_dlon = (np.cos(psi) - np.sin(lat1) * np.sin(lat2)) / (np.cos(lat1) * np.cos(lat2))
    cos_dlon = np.clip(cos_dlon, -1.0, 1.0)
    return SAT_LON_DEG + np.rad2deg(np.arccos(cos_dlon))


def corridor_mask_grid(height: int = 400, width: int = 480) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (lat_grid, lon_grid, mask) for the 20S-40S +/-100 NM 7th-arc open-ocean corridor.

    Note: GIBS WMS EPSG:4326 images have row 0 = BBOX_LAT_MAX (-20) and row -1 = BBOX_LAT_MIN (-40).
    """
    lats = np.linspace(BBOX_LAT_MAX, BBOX_LAT_MIN, height, endpoint=False) - (
        (BBOX_LAT_MAX - BBOX_LAT_MIN) / (2.0 * height)
    )
    lons = np.linspace(BBOX_LON_MIN, BBOX_LON_MAX, width, endpoint=False) + (
        (BBOX_LON_MAX - BBOX_LON_MIN) / (2.0 * width)
    )
    lon_grid, lat_grid = np.meshgrid(lons, lats)
    dist = np.abs(distance_to_7th_arc_km(lat_grid, lon_grid))
    # Strictly open ocean within [78, 110]E, [-40, -20]S (32 deg x 20 deg; 480x400 grid = 0.0667 x 0.05 deg/px)
    mask = (dist <= CORRIDOR_HALF_WIDTH_KM) & (lat_grid >= BBOX_LAT_MIN) & (lat_grid <= BBOX_LAT_MAX)
    return lat_grid, lon_grid, mask


def polygon_intersects_corridor(points_latlon: list[tuple[float, float]]) -> bool:
    """Fast conservative check whether a granule polygon (list of (lat, lon)) intersects the 7th-arc corridor."""
    if not points_latlon:
        return False
    lats = np.array([p[0] for p in points_latlon], dtype=float)
    lons = np.array([p[1] for p in points_latlon], dtype=float)
    # Quick bounding-box rejection
    if lats.max() < BBOX_LAT_MIN or lats.min() > BBOX_LAT_MAX:
        return False
    if lons.max() < BBOX_LON_MIN or lons.min() > BBOX_LON_MAX:
        return False
    # Check vertices & edge midpoints + centroid against corridor distance
    sample_lats = np.concatenate([lats, 0.5 * (lats + np.roll(lats, -1)), [lats.mean()]])
    sample_lons = np.concatenate([lons, 0.5 * (lons + np.roll(lons, -1)), [lons.mean()]])
    in_lat = (sample_lats >= BBOX_LAT_MIN) & (sample_lats <= BBOX_LAT_MAX)
    if np.any(in_lat & (np.abs(distance_to_7th_arc_km(sample_lats, sample_lons)) <= CORRIDOR_HALF_WIDTH_KM)):
        return True
    # Also check if any 7th-arc centerline point falls inside the granule's lat/lon bbox (ray-casting)
    arc_lats = np.linspace(BBOX_LAT_MIN, BBOX_LAT_MAX, 41)
    arc_lons = seventh_arc_lon_for_lat(arc_lats)
    # Point-in-polygon ray casting for each arc point
    n = len(lats)
    for alat, alon in zip(arc_lats, arc_lons):
        inside = False
        j = n - 1
        for i in range(n):
            if ((lats[i] > alat) != (lats[j] > alat)) and (
                alon < (lons[j] - lons[i]) * (alat - lats[i]) / (lats[j] - lats[i] + 1e-12) + lons[i]
            ):
                inside = not inside
            j = i
        if inside:
            return True
    return False
