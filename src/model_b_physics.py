"""Model B: Physical Radiative-Transfer, Cloud & Pixel-Dilution Visibility Forward Model."""
from __future__ import annotations
import numpy as np
import requests

from .geometry import BBOX_LAT_MIN, BBOX_LAT_MAX, BBOX_LON_MIN, BBOX_LON_MAX

# Physical constants (SI)
H_PLANCK = 6.62607015e-34
C_LIGHT = 2.99792458e8
K_BOLTZ = 1.380649e-23

ELEMENT84_STAC_URL = "https://earth-search.aws.element84.com/v1/search"
PLANETARY_COMPUTER_STAC_URL = "https://planetarycomputer.microsoft.com/api/stac/v1/search"

# Frozen sensor specifications
SENSORS = {
    "VIIRS_I4_375m": {"gsd_m": 375.0, "lambda_um": 3.74, "dt_thresh_k": 15.0},
    "MODIS_B21_1000m": {"gsd_m": 1000.0, "lambda_um": 3.96, "dt_thresh_k": 15.0},
    "Landsat8_OLI_30m": {"gsd_m": 30.0, "lambda_um": 0.65, "sigma_ocean": 0.015},
    "MODIS_Optical_250m": {"gsd_m": 250.0, "lambda_um": 0.65, "sigma_ocean": 0.015},
    "Pleiades1A_Pan_0.5m": {"gsd_m": 0.5, "lambda_um": 0.65, "sigma_ocean": 0.025},
}


def planck_radiance(lambda_um: float, temp_k: np.ndarray | float) -> np.ndarray:
    """Spectral radiance B_lambda(T) in W m^-2 sr^-1 m^-1."""
    lam = lambda_um * 1e-6
    t = np.asarray(temp_k, dtype=float)
    c1 = 2.0 * H_PLANCK * C_LIGHT**2 / (lam**5)
    c2 = H_PLANCK * C_LIGHT / (lam * K_BOLTZ * t)
    return c1 / np.expm1(c2)


def inverse_planck_temp(lambda_um: float, radiance: np.ndarray | float) -> np.ndarray:
    """Brightness temperature T_B (K) inverted exactly from spectral radiance."""
    lam = lambda_um * 1e-6
    r = np.asarray(radiance, dtype=float)
    c1 = 2.0 * H_PLANCK * C_LIGHT**2 / (lam**5)
    return (H_PLANCK * C_LIGHT) / (lam * K_BOLTZ * np.log1p(c1 / r))


def subpixel_fire_delta_tb(
    fire_area_m2: np.ndarray | float,
    fire_temp_k: np.ndarray | float,
    pixel_gsd_m: float,
    lambda_um: float,
    bg_temp_k: float = 290.0,
) -> np.ndarray:
    """Brightness temperature excess Delta_T_B (K) for a sub-pixel fire in a square GSD pixel."""
    area_px = pixel_gsd_m**2
    f = np.clip(np.asarray(fire_area_m2, dtype=float) / area_px, 0.0, 1.0)
    l_fire = planck_radiance(lambda_um, fire_temp_k)
    l_bg = planck_radiance(lambda_um, bg_temp_k)
    l_mix = f * l_fire + (1.0 - f) * l_bg
    tb = inverse_planck_temp(lambda_um, l_mix)
    return tb - bg_temp_k


def min_detectable_fire_area_m2(
    fire_temp_k: float,
    pixel_gsd_m: float,
    lambda_um: float,
    dt_thresh_k: float = 15.0,
    bg_temp_k: float = 290.0,
) -> float:
    """Analytical minimum fire area (m^2) needed to trigger Delta_T_B >= dt_thresh_k."""
    l_thresh = planck_radiance(lambda_um, bg_temp_k + dt_thresh_k)
    l_bg = planck_radiance(lambda_um, bg_temp_k)
    l_fire = planck_radiance(lambda_um, fire_temp_k)
    f_min = float((l_thresh - l_bg) / (l_fire - l_bg))
    return f_min * (pixel_gsd_m**2)


def optical_debris_snr(
    debris_area_m2: np.ndarray | float,
    pixel_gsd_m: float,
    rho_debris: float = 0.65,
    rho_ocean: float = 0.04,
    sigma_ocean: float = 0.015,
    glint_boost: float = 0.0,
) -> np.ndarray:
    """Contrast SNR of floating debris diluted into a single optical pixel.

    glint_boost adds extra ocean reflectance variance from sunglint/whitecaps.
    """
    area_px = pixel_gsd_m**2
    f = np.clip(np.asarray(debris_area_m2, dtype=float) / area_px, 0.0, 1.0)
    delta_rho = f * (rho_debris - rho_ocean)
    sigma_eff = np.sqrt(sigma_ocean**2 + glint_boost**2)
    return delta_rho / sigma_eff


def min_detectable_debris_area_m2(
    pixel_gsd_m: float,
    snr_thresh: float = 5.0,
    rho_debris: float = 0.65,
    rho_ocean: float = 0.04,
    sigma_ocean: float = 0.015,
    glint_boost: float = 0.0,
) -> float:
    """Minimum floating debris area (m^2) for single-pixel SNR >= snr_thresh."""
    sigma_eff = float(np.sqrt(sigma_ocean**2 + glint_boost**2))
    f_min = (snr_thresh * sigma_eff) / (rho_debris - rho_ocean)
    return f_min * (pixel_gsd_m**2)


def query_stac_coverage(
    endpoint: str,
    collection: str,
    start_iso: str,
    end_iso: str,
    limit: int = 100,
    timeout: int = 25,
) -> dict:
    """Query public STAC API (Element84 or Planetary Computer) over the 7th-arc bbox."""
    params = {
        "collections": collection,
        "bbox": f"{BBOX_LON_MIN},{BBOX_LAT_MIN},{BBOX_LON_MAX},{BBOX_LAT_MAX}",
        "datetime": f"{start_iso}/{end_iso}",
        "limit": limit,
    }
    r = requests.get(endpoint, params=params, timeout=timeout)
    r.raise_for_status()
    j = r.json()
    feats = j.get("features", [])
    clouds = [
        f.get("properties", {}).get("eo:cloud_cover")
        for f in feats
        if f.get("properties", {}).get("eo:cloud_cover") is not None
    ]
    return {
        "n_returned": len(feats),
        "number_matched": j.get("numberMatched", j.get("context", {}).get("matched", len(feats))),
        "mean_cloud_cover": float(np.mean(clouds)) if clouds else None,
        "sample_ids": [f.get("id") for f in feats[:5]],
    }


def calibrate_model_b(n_null: int = 1000, n_inj: int = 1000, seed: int = 20140309) -> dict:
    """Run >=2,000 Monte Carlo null & planted-injection trials for Model B physics detector.

    Null: ocean background with Gaussian reflectance/thermal noise (no fire/debris).
    Injection: clear-sky fire above theoretical area threshold at overpass (for thermal) and
               clear-sky 2 m^2 debris in 0.5 m Pleiades pixel (for optical).
    """
    rng = np.random.default_rng(seed)
    # Null thermal/optical false positives under Gaussian sensor noise (sigma_T = 1.5 K, thresh = 15 K; SNR >= 5)
    noise_dt = rng.normal(0.0, 1.5, size=n_null)
    noise_snr = rng.normal(0.0, 1.0, size=n_null)
    null_fp_thermal = int(np.sum(noise_dt >= 15.0))
    null_fp_optical = int(np.sum(noise_snr >= 5.0))

    # Planted detectable injections:
    # 1) Thermal: VIIRS I4 clear-sky fire A_fire in [150, 500] m^2, T_fire in [1100, 1400] K
    a_fire = rng.uniform(150.0, 500.0, size=n_inj)
    t_fire = rng.uniform(1100.0, 1400.0, size=n_inj)
    dt_inj = subpixel_fire_delta_tb(a_fire, t_fire, 375.0, 3.74) + rng.normal(0.0, 1.5, size=n_inj)
    inj_tp_thermal = int(np.sum(dt_inj >= 15.0))

    # 2) Optical: Pleiades 0.5 m pixel, debris area [0.5, 4.0] m^2 (fills >= 1 pixel)
    a_deb = rng.uniform(0.5, 4.0, size=n_inj)
    snr_inj = optical_debris_snr(a_deb, 0.5, sigma_ocean=0.025) + rng.normal(0.0, 1.0, size=n_inj)
    inj_tp_optical = int(np.sum(snr_inj >= 5.0))

    return {
        "n_null": n_null,
        "n_inj": n_inj,
        "fpr_thermal": null_fp_thermal / n_null,
        "fpr_optical": null_fp_optical / n_null,
        "tpr_thermal": inj_tp_thermal / n_inj,
        "tpr_optical": inj_tp_optical / n_inj,
    }
