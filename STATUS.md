# STATUS.md — Lead #61 (`mh370_satellite_archive_check`)

**Last Updated (UTC):** 2026-12-13T18:55:00Z  
**Status:** COMPLETE (R1 Minor Revision Applied) — Pre-registered freeze committed before unblinding; real public March 8–23, 2014 archives audited; R1/R2/R3 referee fixes applied; pytest & fresh-clone replay verified.  
**Social Embargo:** Strictly private (no external posts or outreach).

---

## 1. Pre-Unblinding Freeze & Calibration Gate
- **Pre-Unblinding Freeze Commit:** `2b362987cb75be743c92397b936868543be15290` (`FREEZE.md`, `ASSUMPTIONS.md`, 3 independent models, `tests/`).
- **Pre-Unblinding Synthetic Calibration (`6,000` trials total, `results/calibration_pre_unblind.json`):**
  - **Model A (`2,000` trials):** `FPR = 0.000`, `TPR = 1.000` (PASS)
  - **Model B (`2,000` trials):** `FPR_thermal = 0.000`, `TPR_thermal = 1.000`, `FPR_optical = 0.000`, `TPR_optical = 1.000` (PASS)
  - **Model C (`2,000` trials):** `FPR_csr = 0.007` (`<= 0.01`), `TPR_localized_field = 1.000` (PASS)

---

## 2. Real Public March 8–23, 2014 Archive Findings (`results/unblind_audit_results.json`)

### Model A — Thermal & Radiance Spatial-Excess Audit (NASA GIBS WMS + NASA CMR L2)
- **GIBS WMS Open-Ocean 7th-Arc Corridor (`20°S–40°S, ±100 NM`), March 8, 2014 vs 20 Control Days (`2014-02-26` to `2014-03-18` excl. Mar 8):**
  - `MODIS_Terra_Thermal_Anomalies_All`: **`0`** pixels on Mar 8 vs **`0`** across all 20 control days (`p_poisson = 1.0`, `p_emp = 1.0`).
  - `MODIS_Aqua_Thermal_Anomalies_All`: **`0`** pixels on Mar 8 vs **`0`** across all 20 control days (`p_poisson = 1.0`, `p_emp = 1.0`).
  - `VIIRS_SNPP_Thermal_Anomalies_375m_All`: **`0`** pixels on Mar 8 vs **`0`** across all 20 control days (`p_poisson = 1.0`, `p_emp = 1.0`).
- **NASA CMR Level-2 Overpass Timing (`2014-03-08 00:00–03:00 UTC`):**
  - **`0`** `MOD14`, `MYD14`, `VNP14IMG`, or `VNP02DNB` granules intersected the 7th-arc corridor during `00:00–03:00 UTC`.
  - Earliest post-impact corridor overpass: Terra `MOD14.A2014067.0300.061` at **`03:00:00 UTC`** (**`Δt = 160.52 min`** = `2.68 hr` after `00:19:29 UTC`). Suomi-NPP VIIRS `VNP14IMG.A2014067.0548.002` crossed the northern corridor (`lat=[-32.2,-7.3], lon=[101.3,135.9]`) at **`05:48:00 UTC`** (**`328.52 min`** = `5.48 hr`) and the southern corridor (`30°S–40°S`) at **`07:24:00 UTC`** (`424.5 min` = `7.08 hr`); Aqua `MYD14` crossed at **`07:20:00 UTC`** (`420.52 min` = `7.01 hr`).
  - **Land-overlap trap resolved (all `13` `MOD14` fire pixels accounted for):** `corridor_fire_pixels_sum = 13` comes from **`7`** pixels in `MOD14.A2014067.0300.061` (`03:00 UTC`, `lon [95.40°, 121.84°]`, `lat [-28.75°, -7.52°]`) plus **`6`** pixels in `MOD14.A2014067.1510.061` (`15:10 UTC`, `14.8 hr` post-impact, `lon [100.1°, 127.5°]`, `lat [-34.2°, -13.1°]`), both overlapping Western Australia/Indonesia land fires; the open-ocean GIBS mask confirmed **`0`** ocean thermal pixels, and `MOD14.A2014067.0305.061` (southern 7th arc) had `FIREPIXELS = 0`.
  - **Threshold wording disclosure:** `FREEZE.md:36` wrote `p_emp < 0.005` (unattainable for `n_ctrl = 20`, where `min p_emp = 1/21 = 0.0476`), whereas the frozen code (`src/model_a_thermal.py:136`) evaluates `p_poisson < 0.005` (Jeffreys pseudo-count `0.5`). `FREEZE.md` is unaltered; both give the identical null (`p = 1.0`).
- **Verdict (Model A):** **NULL** (`any_thermal_anomaly_detected = False`).

### Model B — Swath, STAC & Cloud Coverage + Physical Detection Forward Model (Mar 8–23, 2014)
- **Public Landsat-8 STAC Coverage (`2014-03-08` to `2014-03-23`, `[78°E–110°E, 40°S–20°S]`):**
  - **Element84 Earth Search STAC (`landsat-c2-l2`):** **`1`** scene (`LC08_L2SR_136086_20140323_02_T2`, Mar 23, island edge, **`93.89%` cloud cover**).
  - **Microsoft Planetary Computer STAC (`landsat-c2-l2`):** Identical **`1`** scene (`93.89%` cloud cover). Open-ocean 7th-arc Landsat-8 coverage is effectively **`0%`**.
  - **Planetary Computer (`modis-14A1-061`):** `36` tiles returned.
- **NASA CMR MODIS Cloud Cover (`110` `MOD06_L2` corridor granules, Mar 8–23, 2014):**
  - Mean IR cloud retrieval fraction: **`84.33%`** (median **`85.21%`**).
- **Physical Detection Limits (First-Principles Planck & Optical Dilution):**
  - Thermal (`ΔT_B >= 15 K` at `1200 K`, clear sky): `5.31 m²` (VIIRS 375 m), `60.63 m²` (MODIS 1 km).
  - Optical (`SNR >= 5`, `ρ_d = 0.65`, `ρ_w = 0.04`): `0.051 m²` clean / `0.312 m²` sunglint (Pleiades 0.5 m); `110.7 m²` (Landsat-8 30 m); `7,684 m²` (MODIS 250 m); `17,290 m²` (VIIRS 375 m).
  - B777 flaperon (`3 m²`) single-pixel SNR: **`0.136`** (Landsat-8 30 m), **`0.0020`** (MODIS 250 m), **`24.4`** (Pleiades 0.5 m, bright dot but ambiguous with whitecaps if `< 2 m`).
- **End-to-End 2,000-Trial Monte Carlo Thermal Visibility:**
  - Actual Mar 8 lag (`160.5 min`, `f_cloud = 0.843`): **`P_det = 0.0000`**.
  - Counterfactual zero-lag VIIRS pass (`Δt = 0`, `f_cloud = 0.843`): **`P_det = 0.1415`**.
- **Verdict (Model B):** **PHYSICALLY UNOBSERVABLE** in public optical/IR archives (Landsat-8/MODIS/VIIRS).

### Model C — Geoscience Australia Record 2017/13 Pleiades 1A (March 23, 2014) Audit
- **Primary-Source Audit Correction:** Official GA Record 2017/13 re-analysis of the 4 scenes (`PHR_1`–`PHR_4`, `2,000 km²` total, `0.5 m` panchromatic) cataloged **`70`** total objects (`[11, 12, 11, 36]`), with **`12`** Category-5 "probably man-made" (`[1, 0, 2, 9]`) and **`28`** Category-4 "possibly man-made" (the `122` figure was from the earlier March 2014 CNES/Airbus quick-look).
- **Density:** `0.035 objects/km²` (all 70), `0.006 objects/km²` (Cat 5) — within pelagic macro-debris background (`0.001–0.05 / km²`).
- **Clustering Likelihood Tests (`2,000` CSR + `2,000` exact single-layer `erf`-integrated Thomas ocean-front null trials):**
  - All 70 `[11, 12, 11, 36]`: `G = 22.45`, `p_CSR = 0.0010`, **`p_Thomas = 0.6582`** (`reject_both_nulls = False`).
  - Cat-5 12 `[1, 0, 2, 9]`: `G = 15.96`, `p_CSR = 0.0010`, **`p_Thomas = 0.2699`** (sensitivity `σ = 4, 8, 12 km`: **`p_Thomas = 0.486, 0.277, 0.121`**; `reject_both_nulls = False`).
- **Drift & Eddy-Diffusion Consistency:** `~280 km` CSIRO back-drift path implies `0.216 m/s` (consistent with `0.15–0.50 m/s` SIO drift) and `~25–50 km` spread matches 15-day Okubo eddy diffusion (`11.4–36.0 km`), **but** clustering fails to beat natural ocean-front convergence (`p_Thomas >= 0.121`) and `0.5 m` GSD cannot resolve geometric shape for objects `< 2.0 m`.
- **Verdict (Model C):** **INCONCLUSIVE / FAILS REALISTIC OCEAN-FRONT NULL** (`reject_both_nulls = False`).

---

## 3. Overall Verdict
**CLEAN NEGATIVE / NULL AUDIT:** Public March 8–23, 2014 satellite archives (NASA GIBS, NASA CMR MODIS/VIIRS, Element84 & Planetary Computer Landsat-8/MODIS STAC) contain **zero** statistically significant MH370 thermal or optical anomalies over the 7th-arc corridor — and first-principles radiative transfer, orbital overpass lag (`160.5 min`), `84.3%` cloud cover, `0%` open-ocean Landsat-8 acquisition, and `30 m–1 km` pixel dilution prove why public archives could not have detected the impact or floating debris. The commercial Pleiades 1A March 23, 2014 objects (GA Record 2017/13) reject naive uniform CSR (`p = 0.001`) and are kinematically drift-consistent, but fail to reject a realistic exact single-layer natural ocean-front clustering null (`p_Thomas = 0.2699`).
