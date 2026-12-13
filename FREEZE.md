# FREEZE.md — Pre-Registered Blind Audit Protocol (Lead #61: `mh370_satellite_archive_check`)

**Timestamp (UTC):** 2026-12-13T17:55:00Z  
**Status:** FROZEN BEFORE ANY TARGET DATA (March 8–23, 2014) IS FETCHED OR SCORED.  
**Social Embargo:** Strictly private. No social posts, no external outreach.

---

## 1. Scientific Question
Can **real, publicly accessible March 8–23, 2014 satellite archives** (NASA CMR/MODIS/VIIRS thermal & cloud products, NASA GIBS WMS thermal/reflectance rasters, Element84 & Planetary Computer Landsat-8/MODIS STAC catalogs, and the official Geoscience Australia Record 2017/13 Pleiades 1A object metadata) detect any statistically significant anomaly associated with MH370 along the 7th-arc Southern Indian Ocean corridor (`20°S–40°S`, `±100 NM`), once calibrated against control days, cloud cover, orbital overpass geometry, and marine-debris/whitecap nulls?

---

## 2. Frozen Target Geometry & Time Windows
- **Inmarsat-3 F1 Sub-Satellite Point (2014-03-08 00:19:29 UTC):** `lat = 1.64°N`, `lon = 64.53°E`, orbital radius `R_sat = 42,164 km`, `R_E = 6,371.0 km`.
- **7th-Arc Locus:** Geocentric central angle `ψ = 45.32°` (surface great-circle radius `5,039.4 km` from sub-satellite point; elevation angle `≈ 38.0°`), evaluated across `lat ∈ [-40°, -20°]` (east branch: `lon ≈ 84.1°E` at `40°S`, `93.0°E` at `35°S`, `105.2°E` at `20°S`).
- **Corridor Width:** `±100 NM` (`±185.2 km` orthogonal to the 7th arc).
- **Open-Ocean Bounding Box (for bulk catalog queries):** `lon ∈ [78.0°E, 110.0°E]`, `lat ∈ [-40.0°S, -20.0°S]`, strictly masked to exclude mainland Australia (`lon > 112°E`), Indonesia (`lat > -12°S`), and Christmas/Cocos Islands (`±0.5°` buffers around `(-10.49°, 105.63°)` and `(-12.19°, 96.83°)`).
- **Target Windows:**
  - **Thermal/Impact Window:** `2014-03-08 00:00:00Z` to `2014-03-08 03:00:00Z` (primary) and full day `2014-03-08 00:00:00Z` to `23:59:59Z` (secondary).
  - **Control Window (±10 days):** 20 control days: `2014-02-26` through `2014-03-07` and `2014-03-09` through `2014-03-18` over the exact same corridor.
  - **Optical / Cloud / Swath Window:** `2014-03-08` through `2014-03-23` (16 days).
  - **Pleiades 1A Scene Date:** `2014-03-23` (Geoscience Australia Record 2017/13, 4 scenes `PHR_1`–`PHR_4`, `0.5 m` panchromatic).

---

## 3. Pre-Registered Independent Models (Swarm of 3)

### Model A: Thermal & Radiance Spatial-Excess Detector (Control-Day Calibrated)
- **Public Data Sources:**
  - NASA CMR Granules (`MOD14` Collection 6.1, `MYD14` Collection 6.1, `VNP14IMG` Collection 2, `VNP02DNB` Collection 2) — exact overpass timestamps, swath polygons, `FIREPIXELS`, and `CloudCover`.
  - NASA GIBS WMS (`MODIS_Terra_Thermal_Anomalies_All`, `MODIS_Aqua_Thermal_Anomalies_All`, `VIIRS_SNPP_Thermal_Anomalies_375m_All`) at `0.05°/px` (`500×400` grid over `lon [84,108]`, `lat [-40,-20]`), masked to the exact `±100 NM` 7th-arc open-ocean corridor.
- **Test Statistic:**
  1. `T_A1`: Open-ocean in-corridor thermal anomaly pixel count on `2014-03-08` vs empirical null distribution across the 20 control days (`±10` days).
  2. `T_A2`: Exact orbital overpass coverage check during `2014-03-08 00:00–03:00 UTC` (minimum lag `Δt_min` between `00:19:29 UTC` and first MODIS/VIIRS swath intersecting the 7th arc).
- **Pre-Registered Detection Threshold:** `p_emp < 0.005` (and at least `N_target >= 2` spatially coincident open-ocean thermal pixels within `±100 NM` of the 7th arc).

### Model B: Physical Radiative-Transfer, Cloud & Pixel-Dilution Visibility Forward Model
- **Public Data Sources:**
  - Element84 Earth Search STAC (`landsat-c2-l2`) & Microsoft Planetary Computer STAC (`landsat-c2-l2`, `modis-14A1-061`) over `2014-03-08` to `2014-03-23`.
  - NASA CMR (`MOD06_L2`, `MYD06_L2`, `MOD14`, `MYD14`) IR cloud-cover retrievals over `2014-03-08` to `2014-03-23`.
- **Physics Equations (Frozen):**
  - Sub-pixel fire/impact flash brightness temperature at `λ = 3.74 µm` (VIIRS I4, `375 m` pixel `A_px = 1.406e5 m²`) and `λ = 3.96 µm` (MODIS B21/22, `1000 m` pixel `A_px = 1.0e6 m²`):
    `L_mix = f * B_λ(T_fire) + (1 - f) * B_λ(T_bg)`, where `f = A_fire / A_px`, `T_bg = 290 K`, `T_fire ∈ [900, 1400] K`, `T_B = B_λ^{-1}(L_mix)`.
    Detection requires `ΔT_B = T_B - T_bg >= ΔT_thresh` (`15 K` nominal VIIRS/MODIS active-fire threshold over ocean) AND clear sky (`1 - f_cloud`) AND active fire at overpass time (`τ_fire > Δt_overpass`).
  - Optical debris contrast SNR for object area `A_obj`, albedo `ρ_obj = 0.65`, ocean `ρ_w = 0.04`, pixel area `A_px`, ocean reflectance noise `σ_ocean` (base `0.015` + whitecap/sunglint term):
    `Δρ = (A_obj / A_px) * (ρ_obj - ρ_w)`, `SNR = Δρ / σ_ocean`, detectable iff `SNR >= 5.0` and clear sky.
- **Output:** Exact swath coverage, cloud-free fraction, minimum detectable fire area & debris size per sensor, and Monte Carlo end-to-end `P_det` across `2,000` synthetic impact realizations.

### Model C: Pleiades 1A (March 23, 2014) Spatial-Clustering, Size-Spectrum & Drift Likelihood Test
- **Public Data Source:** Official Geoscience Australia Record 2017/13 (*Summary of imagery analyses for non-natural objects in support of the search for Flight MH370*, 2017) metadata for the four `25 km × 20 km` Pleiades 1A scenes (`PHR_1`–`PHR_4`, `0.5 m` panchromatic).
- **Test Statistics:**
  1. `T_C1` (Inter-scene concentration): Multinomial likelihood-ratio / chi-squared statistic `G` testing uniform distribution of "probably man-made" (Cat 5) and "possibly man-made" (Cat 4) objects across the 4 equal-area scenes (`H0a`: CSR).
  2. `T_C2` (Natural ocean-front clustering null `H0b`): Thomas / Neyman-Scott cluster process with natural Southern Indian Ocean eddy/front cluster scale `σ_front ∈ [2, 15] km` and background pelagic macro-debris rate `λ_bg ∈ [0.005, 0.05] km^{-2}`.
  3. `T_C3` (Eddy-diffusion & drift consistency): Compares observed 15-day dispersion scale (`~10–50 km`) and drift displacement from the 7th arc against Okubo/Fickian eddy diffusion (`K_h ∈ [50, 500] m²/s`) and SIO surface drift (`0.15–0.50 m/s`).
  4. `T_C4` (Optical resolution / shape identifiability): Fraction of flagged objects exceeding the `>= 4×4` pixel (`>= 2.0 m`) shape-discrimination threshold at `0.5 m` GSD.
- **Pre-Registered Rejection Criterion:** Reject natural marine-debris/whitecap null ONLY IF `p < 0.005` under BOTH `H0a` (CSR) and `H0b` (Thomas ocean-front clustering) AND size/shape exceeds optical ambiguity threshold.

---

## 4. Pre-Unblinding Calibration Gate (Mandatory)
Before any March 8–23, 2014 target data is fetched or scored:
1. Run `>= 4,000` synthetic null & planted-injection trials across Models A, B, and C (`2,000` Model A/B + `2,000` Model C).
2. Verify empirical `FPR <= 0.01` at nominal `α = 0.005` under nulls and `TPR >= 0.90` on physically detectable planted injections.
3. Pass all `pytest` unit and regression tests.
4. Commit `FREEZE.md`, model code, and calibration suite to git.
