"""Unblinding runner: Executes Models A, B, and C on REAL public March 8-23, 2014 satellite archives."""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import json
from pathlib import Path
import numpy as np
import requests

from .geometry import (
    distance_to_7th_arc_km,
    seventh_arc_lon_for_lat,
)
from .model_a_thermal import (
    GIBS_THERMAL_LAYERS,
    control_dates_for_target,
    fetch_cmr_granules,
    fetch_gibs_thermal_counts,
    score_thermal_excess,
)
from .model_b_physics import (
    ELEMENT84_STAC_URL,
    PLANETARY_COMPUTER_STAC_URL,
    min_detectable_debris_area_m2,
    min_detectable_fire_area_m2,
    optical_debris_snr,
    query_stac_coverage,
    subpixel_fire_delta_tb,
)
from .model_c_pleiades import (
    eddy_diffusion_and_drift_consistency,
    evaluate_pleiades_clustering,
)

IMPACT_UTC = dt.datetime(2014, 3, 8, 0, 19, 29, tzinfo=dt.timezone.utc)


def _parse_iso(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def run_audit_a() -> dict:
    """Model A: Real GIBS WMS thermal counts (target + 20 control days) & CMR L2 overpass audit."""
    ctrl_dates = control_dates_for_target("2014-03-08", half_window_days=10)
    all_dates = ctrl_dates + ["2014-03-08"]
    print(f"[Model A] Fetching GIBS WMS thermal rasters for {len(all_dates)} dates...", flush=True)

    def _fetch_one(d: str) -> tuple[str, dict]:
        with requests.Session() as sess:
            return d, fetch_gibs_thermal_counts(d, session=sess)

    all_gibs: dict[str, dict[str, dict[str, int]]] = {}
    with ThreadPoolExecutor(max_workers=3) as ex:
        for d, res in ex.map(_fetch_one, all_dates):
            all_gibs[d] = res
    ctrl_gibs = {d: all_gibs[d] for d in ctrl_dates}
    target_gibs = all_gibs["2014-03-08"]
    print("[Model A] GIBS WMS fetch complete. Fetching CMR L2 granules for 2014-03-08...", flush=True)

    scores = {}
    for layer in GIBS_THERMAL_LAYERS:
        ctrl_corr = np.array([ctrl_gibs[d][layer]["corridor_pixels"] for d in ctrl_dates], dtype=int)
        ctrl_bbox = np.array([ctrl_gibs[d][layer]["bbox_pixels"] for d in ctrl_dates], dtype=int)
        t_corr = target_gibs[layer]["corridor_pixels"]
        t_bbox = target_gibs[layer]["bbox_pixels"]
        scores[layer] = {
            "corridor": score_thermal_excess(t_corr, ctrl_corr),
            "bbox": score_thermal_excess(t_bbox, ctrl_bbox),
            "ctrl_corridor_sum": int(ctrl_corr.sum()),
            "ctrl_bbox_sum": int(ctrl_bbox.sum()),
        }

    # NASA CMR Level-2 granules on 2014-03-08 (full day + 00:00-03:00 UTC window)
    cmr_products = ["MOD14", "MYD14", "VNP14IMG", "VNP02DNB"]
    cmr_summary = {}
    min_lag_minutes_any = None
    for prod in cmr_products:
        grans = fetch_cmr_granules(prod, "2014-03-08T00:00:00Z", "2014-03-08T23:59:59Z", page_size=100)
        corr_grans = [g for g in grans if g["intersects_corridor"]]
        win_00_03 = [
            g for g in corr_grans
            if g["start"] and _parse_iso(g["start"]) < dt.datetime(2014, 3, 8, 3, 0, 0, tzinfo=dt.timezone.utc)
        ]
        # Minimum overpass lag after 00:19:29 UTC
        post_impact = [
            (_parse_iso(g["start"]) - IMPACT_UTC).total_seconds() / 60.0
            for g in corr_grans
            if g["start"] and _parse_iso(g["start"]) >= IMPACT_UTC
        ]
        min_lag = float(min(post_impact)) if post_impact else None
        if min_lag is not None and (min_lag_minutes_any is None or min_lag < min_lag_minutes_any):
            min_lag_minutes_any = min_lag
        fire_sum_corr = sum(g["fire_pixels"] for g in corr_grans if g["fire_pixels"] is not None)
        clouds_corr = [g["cloud_cover"] for g in corr_grans if g["cloud_cover"] is not None]
        cmr_summary[prod] = {
            "n_bbox_granules": len(grans),
            "n_corridor_granules": len(corr_grans),
            "n_corridor_00_03_utc": len(win_00_03),
            "min_lag_after_0019_min": min_lag,
            "corridor_fire_pixels_sum": int(fire_sum_corr),
            "corridor_mean_cloud_pct": float(np.mean(clouds_corr)) if clouds_corr else None,
            "earliest_corridor_granules": [
                {"ur": g["granule_ur"], "start": g["start"], "end": g["end"],
                 "fire_pixels": g["fire_pixels"], "cloud_cover": g["cloud_cover"]}
                for g in sorted(corr_grans, key=lambda x: x["start"] or "")[:4]
            ],
        }

    return {
        "target_date": "2014-03-08",
        "n_control_days": len(ctrl_dates),
        "gibs_scores": scores,
        "cmr_march8": cmr_summary,
        "min_overpass_lag_after_0019_min": min_lag_minutes_any,
        "any_thermal_anomaly_detected": any(
            scores[l]["corridor"]["detected"] for l in GIBS_THERMAL_LAYERS
        ),
    }


def compute_model_b_deterministic(
    min_lag_minutes: float | None,
    mean_cloud_frac_mod06: float,
) -> tuple[dict, dict]:
    """Compute deterministic Model B physical thresholds and 2,000-trial MC visibility block."""
    thresholds = {
        "viirs_375m_min_fire_area_m2_at_1200K": min_detectable_fire_area_m2(1200.0, 375.0, 3.74, 15.0),
        "modis_1000m_min_fire_area_m2_at_1200K": min_detectable_fire_area_m2(1200.0, 1000.0, 3.96, 15.0),
        "pleiades_0.5m_min_debris_area_m2_clean": min_detectable_debris_area_m2(0.5, 5.0, sigma_ocean=0.025),
        "pleiades_0.5m_min_debris_area_m2_glint": min_detectable_debris_area_m2(0.5, 5.0, sigma_ocean=0.025, glint_boost=0.15),
        "landsat8_30m_min_debris_area_m2_clean": min_detectable_debris_area_m2(30.0, 5.0, sigma_ocean=0.015),
        "modis_250m_min_debris_area_m2_clean": min_detectable_debris_area_m2(250.0, 5.0, sigma_ocean=0.015),
        "viirs_375m_min_debris_area_m2_clean": min_detectable_debris_area_m2(375.0, 5.0, sigma_ocean=0.015),
        "b777_flaperon_3m2_snr_landsat8_30m": float(optical_debris_snr(3.0, 30.0)),
        "b777_flaperon_3m2_snr_modis_250m": float(optical_debris_snr(3.0, 250.0)),
        "b777_flaperon_3m2_snr_pleiades_0.5m": float(optical_debris_snr(3.0, 0.5, sigma_ocean=0.025)),
    }

    # End-to-end Monte Carlo visibility (2,000 trials) using actual measured lag & cloud fraction
    rng = np.random.default_rng(20140308)
    n_mc = 2000
    lag_min = min_lag_minutes if min_lag_minutes is not None else 180.0
    # Fuel-exhaustion impact burn duration: log-normal centered at 3 min (99% < 30 min)
    tau_burn_min = rng.lognormal(mean=np.log(3.0), sigma=0.9, size=n_mc)
    fire_area = rng.uniform(50.0, 1500.0, size=n_mc)
    fire_temp = rng.uniform(1000.0, 1350.0, size=n_mc)
    clear_sky = rng.random(size=n_mc) > mean_cloud_frac_mod06
    dt_modis = subpixel_fire_delta_tb(fire_area, fire_temp, 1000.0, 3.96)
    p_det_thermal_e2e = float(np.mean((tau_burn_min > lag_min) & clear_sky & (dt_modis >= 15.0)))

    # Counterfactual: what if an instantaneous geostationary/coincident VIIRS pass occurred (lag=0)?
    dt_viirs = subpixel_fire_delta_tb(fire_area, fire_temp, 375.0, 3.74)
    p_det_viirs_coincident = float(np.mean(clear_sky & (dt_viirs >= 15.0)))

    mc_block = {
        "actual_min_lag_min": lag_min,
        "cloud_fraction_used": mean_cloud_frac_mod06,
        "p_det_thermal_end_to_end_actual_lag": p_det_thermal_e2e,
        "p_det_thermal_counterfactual_zero_lag_viirs": p_det_viirs_coincident,
    }
    return thresholds, mc_block


def run_audit_b(min_lag_minutes: float | None) -> dict:
    """Model B: Real STAC + CMR Mar 8-23 coverage/cloud audit & physical visibility forward model."""
    print("[Model B] Querying Element84 L8 STAC...", flush=True)
    stac_e84_l8 = query_stac_coverage(
        ELEMENT84_STAC_URL, "landsat-c2-l2", "2014-03-08T00:00:00Z", "2014-03-23T23:59:59Z", limit=50
    )
    print("[Model B] Querying Planetary Computer L8 & MODIS-14A1 STAC...", flush=True)
    stac_pc_l8 = query_stac_coverage(
        PLANETARY_COMPUTER_STAC_URL, "landsat-c2-l2", "2014-03-08T00:00:00Z", "2014-03-23T23:59:59Z", limit=50
    )
    stac_pc_modis14 = query_stac_coverage(
        PLANETARY_COMPUTER_STAC_URL, "modis-14A1-061", "2014-03-08T00:00:00Z", "2014-03-23T23:59:59Z", limit=50
    )

    # Query CMR MOD14, MYD14, MOD06_L2 across March 8-23 (page_size=200 keeps payload fast & clean)
    print("[Model B] Querying CMR MOD14/MYD14/MOD06_L2 Mar 8-23...", flush=True)
    mod14_grans = fetch_cmr_granules("MOD14", "2014-03-08T00:00:00Z", "2014-03-23T23:59:59Z", page_size=200, timeout=30)
    myd14_grans = fetch_cmr_granules("MYD14", "2014-03-08T00:00:00Z", "2014-03-23T23:59:59Z", page_size=200, timeout=30)
    mod06_grans = fetch_cmr_granules("MOD06_L2", "2014-03-08T00:00:00Z", "2014-03-23T23:59:59Z", page_size=200, timeout=30)
    print(f"[Model B] Fetched CMR granules: MOD14={len(mod14_grans)}, MYD14={len(myd14_grans)}, MOD06={len(mod06_grans)}", flush=True)

    corr_mod14 = [g for g in mod14_grans if g["intersects_corridor"]]
    corr_myd14 = [g for g in myd14_grans if g["intersects_corridor"]]
    corr_mod06 = [g for g in mod06_grans if g["intersects_corridor"]]

    mod14_clouds = [g["cloud_cover"] for g in corr_mod14 if g["cloud_cover"] is not None]
    myd14_clouds = [g["cloud_cover"] for g in corr_myd14 if g["cloud_cover"] is not None]
    mod06_ir_clouds = [g["ir_cloud_pct"] for g in corr_mod06 if g["ir_cloud_pct"] is not None]

    mean_cloud_frac_mod06 = float(np.mean(mod06_ir_clouds) / 100.0) if mod06_ir_clouds else 0.7
    thresholds, mc_block = compute_model_b_deterministic(min_lag_minutes, mean_cloud_frac_mod06)

    return {
        "stac_element84_landsat8_mar8_23": stac_e84_l8,
        "stac_planetary_computer_landsat8_mar8_23": stac_pc_l8,
        "stac_planetary_computer_modis14A1_mar8_23": stac_pc_modis14,
        "cmr_mar8_23_coverage": {
            "mod14_corridor_granules": len(corr_mod14),
            "myd14_corridor_granules": len(corr_myd14),
            "mod06_corridor_granules": len(corr_mod06),
            "mod14_mean_cloud_pct": float(np.mean(mod14_clouds)) if mod14_clouds else None,
            "myd14_mean_cloud_pct": float(np.mean(myd14_clouds)) if myd14_clouds else None,
            "mod06_ir_cloud_pct_mean": float(np.mean(mod06_ir_clouds)) if mod06_ir_clouds else None,
            "mod06_ir_cloud_pct_median": float(np.median(mod06_ir_clouds)) if mod06_ir_clouds else None,
        },
        "physical_thresholds": thresholds,
        "mc_visibility_2000_trials": mc_block,
    }


def run_audit_c() -> dict:
    """Model C: Geoscience Australia Record 2017/13 Pleiades 1A (March 23, 2014) statistical audit."""
    print("[Model C] Running 2,000-trial CSR & Thomas ocean-front clustering + drift tests...", flush=True)
    # Official GA Record 2017/13 counts across 4 equal-area 25 km x 20 km scenes (PHR_1..PHR_4):
    # Total cataloged objects = 70: [11, 12, 11, 36]
    # Category 5 ("probably man-made") = 12: [1, 0, 2, 9]
    # Category 4 ("possibly man-made") = 28 (scene-level combined total Cat4+5 = 40)
    res_all70 = evaluate_pleiades_clustering(
        np.array([11, 12, 11, 36]), n_mc=2000, seed=20140323, thomas_n_parents=3.0, thomas_sigma_km=8.0
    )
    res_cat5_12 = evaluate_pleiades_clustering(
        np.array([1, 0, 2, 9]), n_mc=2000, seed=20140324, thomas_n_parents=3.0, thomas_sigma_km=8.0
    )

    # Sensitivity sweep over Thomas ocean-front cluster scale sigma_km in [4, 8, 12] km
    thomas_sensitivity = {}
    for sig in [4.0, 8.0, 12.0]:
        r = evaluate_pleiades_clustering(
            np.array([1, 0, 2, 9]), n_mc=2000, seed=20140325 + int(sig), thomas_n_parents=3.0, thomas_sigma_km=sig
        )
        thomas_sensitivity[f"sigma_{int(sig)}km"] = {"p_csr": r["p_csr"], "p_thomas": r["p_thomas"]}

    # Drift consistency from 7th arc to Pleiades mosaic center (~35.0S, 91.0E)
    dist_arc_km = float(abs(distance_to_7th_arc_km(-35.0, 91.0)))
    drift_direct = eddy_diffusion_and_drift_consistency(dist_arc_km, days_elapsed=15.0)
    # Typical CSIRO back-drift path length (~280 km from 34S-35S arc segment)
    drift_csiro_path = eddy_diffusion_and_drift_consistency(280.0, days_elapsed=15.0)

    # Background pelagic macro-debris density check over 2,000 km^2 (4 scenes x 500 km^2)
    area_km2 = 4.0 * 25.0 * 20.0
    density_all70_per_km2 = 70.0 / area_km2
    density_cat5_per_km2 = 12.0 / area_km2

    return {
        "source_citation": "Geoscience Australia Record 2017/13 (Minchin et al., 2017), Airbus Pleiades 1A (2014-03-23)",
        "primary_source_note": "Official GA 2017/13 re-analysis cataloged 70 objects across 4 scenes (PHR_1..PHR_4): 12 Cat-5 'probably man-made' [1,0,2,9] and 28 Cat-4 'possibly man-made'; the earlier 122-object count was from the March 2014 CNES/Airbus quick-look.",
        "scene_area_total_km2": area_km2,
        "density_all70_per_km2": density_all70_per_km2,
        "density_cat5_per_km2": density_cat5_per_km2,
        "clustering_all70": res_all70,
        "clustering_cat5_12": res_cat5_12,
        "thomas_null_sensitivity_cat5": thomas_sensitivity,
        "drift_direct_orthogonal_to_7th_arc": drift_direct,
        "drift_csiro_280km_path": drift_csiro_path,
        "optical_gsd_m": 0.5,
        "min_shape_identifiable_length_m": 2.0,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--replay", action="store_true", help="Verify deterministic Model B/C computations from saved snapshot without network calls.")
    args = parser.parse_args()

    out_path = Path(__file__).resolve().parent.parent / "results" / "unblind_audit_results.json"
    if args.replay:
        saved = json.loads(out_path.read_text())
        mc_saved = saved["model_b"]["mc_visibility_2000_trials"]
        re_b_thresh, re_b_mc = compute_model_b_deterministic(
            mc_saved["actual_min_lag_min"], mc_saved["cloud_fraction_used"]
        )
        assert re_b_thresh == saved["model_b"]["physical_thresholds"], "Model B physical_thresholds replay mismatch!"
        assert re_b_mc == mc_saved, "Model B mc_visibility_2000_trials replay mismatch!"
        re_c = run_audit_c()
        assert re_c == saved["model_c"], "Model C replay mismatch!"
        print("REPLAY OK: Model B (thresholds + 2,000-trial MC) and Model C deterministic outputs match saved snapshot bit-for-bit.")
        print(f"Model A thermal anomaly detected: {saved['model_a']['any_thermal_anomaly_detected']}")
        print(f"Model B L8 scenes (E84/PC): {saved['model_b']['stac_element84_landsat8_mar8_23']['n_returned']}/{saved['model_b']['stac_planetary_computer_landsat8_mar8_23']['n_returned']}, P_det(actual/0-lag)={re_b_mc['p_det_thermal_end_to_end_actual_lag']:.4f}/{re_b_mc['p_det_thermal_counterfactual_zero_lag_viirs']:.4f}")
        print(f"Model C Cat-5 p_csr={re_c['clustering_cat5_12']['p_csr']:.5f}, p_thomas={re_c['clustering_cat5_12']['p_thomas']:.5f}")
        return

    res_a = run_audit_a()
    res_b = run_audit_b(res_a["min_overpass_lag_after_0019_min"])
    res_c = run_audit_c()
    full = {
        "run_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "model_a": res_a,
        "model_b": res_b,
        "model_c": res_c,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(full, indent=2) + "\n")
    print(json.dumps(full, indent=2))


if __name__ == "__main__":
    main()
