"""Model A: Thermal & Radiance Spatial-Excess Detector (Control-Day Calibrated)."""
from __future__ import annotations
import io
import datetime as dt
import numpy as np
import requests
from PIL import Image
from scipy import stats

from .geometry import (
    BBOX_LAT_MIN, BBOX_LAT_MAX, BBOX_LON_MIN, BBOX_LON_MAX,
    corridor_mask_grid, polygon_intersects_corridor,
)

GIBS_WMS_URL = "https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi"
CMR_UMM_URL = "https://cmr.earthdata.nasa.gov/search/granules.umm_json"

GIBS_THERMAL_LAYERS = [
    "MODIS_Terra_Thermal_Anomalies_All",
    "MODIS_Aqua_Thermal_Anomalies_All",
    "VIIRS_SNPP_Thermal_Anomalies_375m_All",
]


def control_dates_for_target(target_date: str = "2014-03-08", half_window_days: int = 10) -> list[str]:
    """Return the 2*half_window_days control dates excluding target_date."""
    t0 = dt.date.fromisoformat(target_date)
    dates = []
    for delta in range(-half_window_days, half_window_days + 1):
        if delta == 0:
            continue
        dates.append((t0 + dt.timedelta(days=delta)).isoformat())
    return dates


def fetch_gibs_thermal_counts(
    date_str: str,
    layers: list[str] | None = None,
    height: int = 400,
    width: int = 480,
    timeout: int = 25,
    session: requests.Session | None = None,
) -> dict[str, dict[str, int]]:
    """Fetch GIBS WMS thermal anomaly PNGs for a date and count nonzero pixels inside bbox & 7th-arc corridor."""
    if layers is None:
        layers = GIBS_THERMAL_LAYERS
    _, _, mask = corridor_mask_grid(height=height, width=width)
    results: dict[str, dict[str, int]] = {}
    bbox_str = f"{BBOX_LAT_MIN},{BBOX_LON_MIN},{BBOX_LAT_MAX},{BBOX_LON_MAX}"
    client = session if session is not None else requests
    for layer in layers:
        params = {
            "SERVICE": "WMS",
            "REQUEST": "GetMap",
            "VERSION": "1.3.0",
            "LAYERS": layer,
            "CRS": "EPSG:4326",
            "BBOX": bbox_str,
            "WIDTH": str(width),
            "HEIGHT": str(height),
            "FORMAT": "image/png",
            "TIME": date_str,
        }
        r = client.get(GIBS_WMS_URL, params=params, timeout=timeout)
        r.raise_for_status()
        arr = np.array(Image.open(io.BytesIO(r.content)).convert("RGBA"))
        active = arr[..., 3] > 0
        results[layer] = {
            "bbox_pixels": int(np.count_nonzero(active)),
            "corridor_pixels": int(np.count_nonzero(active & mask)),
        }
    return results


def fetch_cmr_granules(
    short_name: str,
    start_iso: str,
    end_iso: str,
    page_size: int = 100,
    timeout: int = 25,
) -> list[dict]:
    """Fetch NASA CMR UMM-JSON granule metadata intersecting the 7th-arc bounding box."""
    bbox = f"{BBOX_LON_MIN},{BBOX_LAT_MIN},{BBOX_LON_MAX},{BBOX_LAT_MAX}"
    params = {
        "short_name": short_name,
        "bounding_box": bbox,
        "temporal": f"{start_iso},{end_iso}",
        "page_size": page_size,
    }
    r = requests.get(CMR_UMM_URL, params=params, timeout=timeout)
    r.raise_for_status()
    items = r.json().get("items", [])
    parsed = []
    for it in items:
        umm = it.get("umm", {})
        tr = umm.get("TemporalExtent", {}).get("RangeDateTime", {})
        add = {a.get("Name"): a.get("Values", []) for a in umm.get("AdditionalAttributes", [])}
        # Extract polygon vertices
        polys = []
        gpolys = (
            umm.get("SpatialExtent", {})
            .get("HorizontalSpatialDomain", {})
            .get("Geometry", {})
            .get("GPolygons", [])
        )
        for gp in gpolys:
            pts = gp.get("Boundary", {}).get("Points", [])
            polys.extend([(float(p["Latitude"]), float(p["Longitude"])) for p in pts])
        intersects = polygon_intersects_corridor(polys)
        parsed.append({
            "granule_ur": umm.get("GranuleUR"),
            "start": tr.get("BeginningDateTime"),
            "end": tr.get("EndingDateTime"),
            "cloud_cover": umm.get("CloudCover"),
            "fire_pixels": int(add["FIREPIXELS"][0]) if "FIREPIXELS" in add and add["FIREPIXELS"] else None,
            "qa_cloud_pct": float(add["QAPERCENTNOTPRODUCEDCLOUD"][0]) if "QAPERCENTNOTPRODUCEDCLOUD" in add and add["QAPERCENTNOTPRODUCEDCLOUD"] else None,
            "ir_cloud_pct": float(add["SuccessCloudTopPropRtrPct_IR"][0]) if "SuccessCloudTopPropRtrPct_IR" in add and add["SuccessCloudTopPropRtrPct_IR"] else None,
            "intersects_corridor": intersects,
        })
    return parsed


def score_thermal_excess(target_count: int, control_counts: np.ndarray, min_pixels: int = 2) -> dict:
    """Pre-registered Model A statistical test: exact Poisson + empirical permutation p-value.

    Returns dict with p_poisson, p_emp, mean_ctrl, detected (bool at alpha=0.005 & target>=min_pixels).
    """
    ctrl = np.asarray(control_counts, dtype=float)
    n_ctrl = len(ctrl)
    # Conservative Jeffreys/Laplace pseudo-count for Poisson rate when all controls are 0
    lam_hat = (ctrl.sum() + 0.5) / max(n_ctrl, 1)
    p_poisson = float(stats.poisson.sf(target_count - 1, lam_hat)) if target_count > 0 else 1.0
    # Empirical one-sided permutation p-value with +1 continuity
    p_emp = float((np.sum(ctrl >= target_count) + 1) / (n_ctrl + 1))
    # Detection requires statistical excess AND >= min_pixels
    detected = bool((p_poisson < 0.005) and (target_count >= min_pixels) and (target_count > ctrl.max()))
    return {
        "target_count": int(target_count),
        "n_ctrl": int(n_ctrl),
        "ctrl_mean": float(ctrl.mean()) if n_ctrl > 0 else 0.0,
        "ctrl_max": int(ctrl.max()) if n_ctrl > 0 else 0,
        "lam_hat": float(lam_hat),
        "p_poisson": p_poisson,
        "p_emp": p_emp,
        "detected": detected,
    }


def calibrate_model_a(n_null: int = 1000, n_inj: int = 1000, seed: int = 20140308) -> dict:
    """Run >=2,000 synthetic null and planted-injection trials for Model A before unblinding."""
    rng = np.random.default_rng(seed)
    n_ctrl_days = 20
    # Realistic open-ocean background false-alarm rate: lambda_bg in [0.005, 0.05] px/day
    null_fp = 0
    for _ in range(n_null):
        lam_bg = rng.uniform(0.005, 0.05)
        ctrl = rng.poisson(lam_bg, size=n_ctrl_days)
        target = int(rng.poisson(lam_bg))
        if score_thermal_excess(target, ctrl)["detected"]:
            null_fp += 1

    # Planted injections: 3 to 12 thermal anomaly pixels (detectable burning slick / hot cluster)
    inj_tp = 0
    for _ in range(n_inj):
        lam_bg = rng.uniform(0.005, 0.05)
        ctrl = rng.poisson(lam_bg, size=n_ctrl_days)
        injected = int(rng.integers(3, 13))
        target = int(rng.poisson(lam_bg)) + injected
        if score_thermal_excess(target, ctrl)["detected"]:
            inj_tp += 1

    return {
        "n_null": n_null,
        "n_inj": n_inj,
        "fpr": null_fp / n_null,
        "tpr": inj_tp / n_inj,
        "null_fp": null_fp,
        "inj_tp": inj_tp,
    }
