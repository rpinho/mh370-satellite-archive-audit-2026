"""Model C: Pleiades 1A (March 23, 2014) Spatial-Clustering, Size-Spectrum & Drift Likelihood Test."""
from __future__ import annotations
import numpy as np
from scipy import special, stats


def multinomial_g_stat(counts: np.ndarray, probs: np.ndarray | None = None) -> float:
    """Log-likelihood ratio G-statistic (2 * sum O_i * ln(O_i / E_i)) for inter-scene counts."""
    obs = np.asarray(counts, dtype=float)
    n = obs.sum()
    if n <= 0:
        return 0.0
    if probs is None:
        probs = np.ones_like(obs) / len(obs)
    exp = n * np.asarray(probs, dtype=float)
    nz = obs > 0
    return float(2.0 * np.sum(obs[nz] * np.log(obs[nz] / exp[nz])))


def simulate_thomas_scene_counts(
    rng: np.random.Generator,
    n_scenes: int = 4,
    scene_w_km: float = 25.0,
    scene_h_km: float = 20.0,
    mean_total: float = 40.0,
    n_parents: float = 3.0,
    sigma_km: float = 8.0,
) -> np.ndarray:
    """Simulate natural ocean-front / Langmuir-convergence clustered counts across n_scenes.

    Models a 2D Thomas (Neyman-Scott) cluster process over a 2x2 mosaic (50 km x 40 km),
    then integrates points falling into each of the 4 scenes (25 km x 20 km each).
    """
    domain_w = 2.0 * scene_w_km
    domain_h = 2.0 * scene_h_km
    k_parents = max(1, int(rng.poisson(n_parents)))
    px = rng.uniform(0.0, domain_w, size=k_parents)
    py = rng.uniform(0.0, domain_h, size=k_parents)
    children_per_parent = rng.poisson(mean_total / k_parents, size=k_parents)
    counts = np.zeros(n_scenes, dtype=int)
    for x0, y0, n_c in zip(px, py, children_per_parent):
        if n_c <= 0:
            continue
        xs = rng.normal(x0, sigma_km, size=n_c)
        ys = rng.normal(y0, sigma_km, size=n_c)
        in_dom = (xs >= 0.0) & (xs < domain_w) & (ys >= 0.0) & (ys < domain_h)
        xs = xs[in_dom]
        ys = ys[in_dom]
        col = (xs >= scene_w_km).astype(int)
        row = (ys >= scene_h_km).astype(int)
        scene_idx = row * 2 + col
        for s in range(n_scenes):
            counts[s] += int(np.sum(scene_idx == s))
    return counts


def thomas_scene_probabilities(
    rng: np.random.Generator,
    scene_w_km: float = 25.0,
    scene_h_km: float = 20.0,
    n_parents: float = 3.0,
    sigma_km: float = 8.0,
) -> np.ndarray:
    """Exact analytical scene probabilities for a 2D Thomas (Neyman-Scott) cluster process.

    Draws k_parents ~ max(1, Poisson(n_parents)) uniformly over the 2x2 mosaic
    [0, 2*scene_w_km] x [0, 2*scene_h_km] and integrates the isotropic 2D Gaussian
    mixture analytically over each of the 4 scene rectangles via scipy.special.erf.
    Conditional on points falling inside the mosaic, returns exact normalized scene
    probabilities (sum == 1.0) for a SINGLE multinomial draw (avoiding double-sampling
    overdispersion).
    """
    domain_w = 2.0 * scene_w_km
    domain_h = 2.0 * scene_h_km
    k_parents = max(1, int(rng.poisson(n_parents)))
    px = rng.uniform(0.0, domain_w, size=k_parents)
    py = rng.uniform(0.0, domain_h, size=k_parents)

    inv_denom = 1.0 / (np.sqrt(2.0) * sigma_km)
    # x-intervals: col 0 = [0, W], col 1 = [W, 2W]
    ix0 = 0.5 * (special.erf((scene_w_km - px) * inv_denom) - special.erf((0.0 - px) * inv_denom))
    ix1 = 0.5 * (special.erf((domain_w - px) * inv_denom) - special.erf((scene_w_km - px) * inv_denom))
    # y-intervals: row 0 = [0, H], row 1 = [H, 2H]
    iy0 = 0.5 * (special.erf((scene_h_km - py) * inv_denom) - special.erf((0.0 - py) * inv_denom))
    iy1 = 0.5 * (special.erf((domain_h - py) * inv_denom) - special.erf((scene_h_km - py) * inv_denom))

    weights = np.array([
        float(np.sum(ix0 * iy0)),
        float(np.sum(ix1 * iy0)),
        float(np.sum(ix0 * iy1)),
        float(np.sum(ix1 * iy1)),
    ], dtype=float)
    total_w = float(weights.sum())
    if total_w <= 0.0:
        return np.full(4, 0.25, dtype=float)
    return weights / total_w


def evaluate_pleiades_clustering(
    scene_counts: np.ndarray,
    n_mc: int = 2000,
    seed: int = 20140323,
    thomas_n_parents: float = 3.0,
    thomas_sigma_km: float = 8.0,
) -> dict:
    """Test observed inter-scene counts against BOTH H0a (CSR) and H0b (Thomas ocean-front clustering)."""
    obs = np.asarray(scene_counts, dtype=int)
    n_total = int(obs.sum())
    n_scenes = len(obs)
    if n_scenes != 4:
        raise ValueError(f"Expected 4 Pleiades scenes, got {n_scenes}")
    g_obs = multinomial_g_stat(obs)

    rng = np.random.default_rng(seed)
    # H0a: Complete Spatial Randomness (Multinomial uniform)
    g_csr = np.empty(n_mc, dtype=float)
    for i in range(n_mc):
        sim = rng.multinomial(n_total, np.ones(n_scenes) / n_scenes)
        g_csr[i] = multinomial_g_stat(sim)
    p_csr = float((np.sum(g_csr >= g_obs) + 1) / (n_mc + 1))

    # H0b: Exact single-layer conditional Thomas / Neyman-Scott ocean-front clustering
    g_thomas = np.empty(n_mc, dtype=float)
    for i in range(n_mc):
        probs = thomas_scene_probabilities(
            rng, n_parents=thomas_n_parents, sigma_km=thomas_sigma_km
        )
        sim_cond = rng.multinomial(n_total, probs)
        g_thomas[i] = multinomial_g_stat(sim_cond)
    p_thomas = float((np.sum(g_thomas >= g_obs) + 1) / (n_mc + 1))

    # Pre-registered decision: reject null ONLY IF p < 0.005 under BOTH H0a and H0b
    reject_both = bool((p_csr < 0.005) and (p_thomas < 0.005))
    return {
        "scene_counts": obs.tolist(),
        "n_total": n_total,
        "g_obs": g_obs,
        "p_csr": p_csr,
        "p_thomas": p_thomas,
        "reject_both_nulls": reject_both,
    }


def eddy_diffusion_and_drift_consistency(
    displacement_km: float,
    days_elapsed: float = 15.0,
    kh_range_m2s: tuple[float, float] = (50.0, 500.0),
    drift_speed_ms: tuple[float, float] = (0.15, 0.50),
) -> dict:
    """Compute physical 15-day Okubo/Fickian dispersion scale and drift-displacement consistency."""
    t_sec = days_elapsed * 86400.0
    sigma_min_km = float(np.sqrt(2.0 * kh_range_m2s[0] * t_sec) / 1000.0)
    sigma_max_km = float(np.sqrt(2.0 * kh_range_m2s[1] * t_sec) / 1000.0)
    drift_min_km = float(drift_speed_ms[0] * t_sec / 1000.0)
    drift_max_km = float(drift_speed_ms[1] * t_sec / 1000.0)
    implied_speed_ms = float((displacement_km * 1000.0) / t_sec)
    consistent = bool(drift_min_km <= displacement_km <= drift_max_km)
    return {
        "days_elapsed": days_elapsed,
        "sigma_eddy_min_km": sigma_min_km,
        "sigma_eddy_max_km": sigma_max_km,
        "drift_min_km": drift_min_km,
        "drift_max_km": drift_max_km,
        "displacement_km": displacement_km,
        "implied_speed_ms": implied_speed_ms,
        "drift_consistent": consistent,
    }


def calibrate_model_c(n_null: int = 1000, n_inj: int = 1000, seed: int = 20140310) -> dict:
    """Run >=2,000 synthetic null (CSR) and planted-injection trials for Model C G-statistic."""
    rng = np.random.default_rng(seed)
    n_total = 40
    # Analytical chi2(df=3) threshold at alpha=0.005 for fast calibration check
    g_crit = float(stats.chi2.ppf(1.0 - 0.005, df=3))

    null_fp = 0
    for _ in range(n_null):
        sim = rng.multinomial(n_total, [0.25, 0.25, 0.25, 0.25])
        if multinomial_g_stat(sim) >= g_crit:
            null_fp += 1

    # Planted injection: localized aircraft debris field concentrating 75% of objects into 1 of 4 scenes
    inj_tp = 0
    for _ in range(n_inj):
        sim = rng.multinomial(n_total, [0.75, 0.0833, 0.0833, 0.0834])
        if multinomial_g_stat(sim) >= g_crit:
            inj_tp += 1

    return {
        "n_null": n_null,
        "n_inj": n_inj,
        "g_crit_alpha_005": g_crit,
        "fpr_csr": null_fp / n_null,
        "tpr_localized_field": inj_tp / n_inj,
    }
