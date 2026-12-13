# REFEREE_R1.md — Blind CLEAN_ROOM Audit of Lead #61 (`mh370_satellite_archive_check`)

**Audited Commit (`HEAD`):** `040a8aa6e6e48c0a56ceaf316a7b4c5649d8014e`  
**Pre-Registration Commit:** `2b362987cb75be743c92397b936868543be15290`  
**Audit Date (UTC):** 2026-12-13T18:50:00Z  
**Referee Mode:** Strict adversarial blind `CLEAN_ROOM` under `SWARM_IT_RULES.md`  
**Social Embargo:** Strictly private (GitHub + Zenodo only after `VERDICT: ACCEPT`; NO X/social).

---

## VERDICT: MINOR REVISION

The core scientific conclusion — a clean negative/null audit showing zero open-ocean thermal anomalies in public March 8, 2014 MODIS/VIIRS archives, physical unobservability due to orbital lag (`2.68 hr`), `84.33%` cloud cover, `0%` open-ocean Landsat-8 acquisition, and `30 m–1 km` pixel dilution, plus non-rejection of a realistic ocean-front clustering null for the GA Record 2017/13 Pleiades 1A objects — is **scientifically sound and survives adversarial live-archive verification**.

However, I found **one concrete statistical implementation bug** (a double-sampling overdispersion error in Model C's Thomas null that inflates Cat-5 `p_thomas` by +50%, from `0.268` exact to `0.402`), **two factual prose discrepancies** against the repo's own `results/unblind_audit_results.json`, and **three minor code/doc/replay gaps** that must be corrected before Zenodo/GitHub release.

---

## 1. Verification Summary (Passes)

### 1.1 Pre-Registration & Git Ordering — **PASS (with 1 benign transport edit noted)**
- `2b362987` (`2026-12-13 17:57:04 UTC`) committed `FREEZE.md`, `ASSUMPTIONS.md`, `src/geometry.py`, `src/model_{a,b,c}_*.py`, `src/run_calibration.py`, `tests/test_models.py`, and `results/calibration_pre_unblind.json` (`6,000` trials, all gates passed) **9 minutes 21 seconds prior** to unblinding commit `040a8aa6` (`2026-12-13 18:06:25 UTC`).
- Post-freeze diff on frozen model files (`git diff 2b362987..040a8aa6 -- src/model_a_thermal.py`) is strictly a 4-line HTTP transport change (`src/model_a_thermal.py:42,50,64`) adding an optional `session: requests.Session | None = None` parameter for connection pooling; no statistical logic, geometry, or threshold was altered.

### 1.2 Fresh-Clone `pytest` & `--replay` Verification — **PASS**
Executed in a clean `git clone` (`HEAD = 040a8aa6`):
- `pytest -v`: **`10/10 PASSED`** in `1.98s`, max RSS **`129.2 MB`** (`0.126 GB`, peak footprint `99.7 MB` — well under `< 0.4 GB` M5 limit).
- `python -m src.run_unblind_audit --replay`: **`REPLAY OK`** in `1.43s`, max RSS **`111.7 MB`** (`0.109 GB`, peak footprint `82.8 MB`), bit-for-bit match on Model C (`p_csr=0.00100`, `p_thomas=0.40230`).

### 1.3 Independent Live-Archive & Physics Checks — **PASS**
- **NASA GIBS WMS liveness on `2014-03-08`:** Independently queried Western Australia (`[-35, 115, -20, 130]`) on `2014-03-08`; returned `78` (`MODIS_Terra_Thermal_Anomalies_All`), `133` (`MODIS_Aqua_Thermal_Anomalies_All`), and `455` (`VIIRS_SNPP_Thermal_Anomalies_375m_All`) nonzero pixels. Confirms the `0` open-ocean corridor counts are genuine and not an empty/broken WMS layer.
- **NASA CMR pagination completeness (Mar 8–23, 2014):** Independently verified total CMR `hits` for `[78°E–110°E, 40°S–20°S]` are `172` (`MOD14`), `175` (`MYD14`), and `172` (`MOD06_L2`) — all `< 200`, confirming `page_size=200` (`src/run_unblind_audit.py:138-140`) did **not** truncate the 16-day query.
- **NASA `MOD06_L2` `SuccessCloudTopPropRtrPct_IR` denominator verification:** Because `MOD06_L2` reported `84.33%` while `MOD14` `CloudCover` reported `31.15%`, I tested `MOD06_L2` over the clear Sahara Desert (`[5°E–25°E, 18°N–28°N]`, `2014-07-01`). It returned `1.27%–27.4%`, proving the denominator is **all granule pixels** (not just cloudy pixels). Thus `84.33%` is a physically valid IR cloud-fraction metric over the Southern Indian Ocean (and `MOD14`'s `31.15%` is lower because `MOD14` only flags optically thick opaque clouds).
- **Model B Planck & optical dilution equations (`src/model_b_physics.py:26-106`):** Exact SI Planck radiance/inverse-Planck roundtrip and contrast SNR dilution verified (`5.31 m²` VIIRS 375 m, `60.63 m²` MODIS 1 km, `110.66 m²` Landsat-8 30 m, flaperon SNR `0.136` / `0.0020` / `24.4`).

---

## 2. Required Fixes (Minor Revision)

### R1. Fix Double-Sampling Overdispersion Bug in Model C's Thomas Null (Required)
- **Location:** `src/model_c_pleiades.py:78-92`
- **Bug:** `evaluate_pleiades_clustering` first draws a finite-sample realization `sim = simulate_thomas_scene_counts(..., mean_total=max(n_total, 1))` (which already contains Poisson/multinomial sampling noise at `N=12`), and then converts those noisy realized counts into multinomial weights `probs = (sim + 0.05) / (sim.sum() + 0.05 * n_scenes)` and draws a **second** `rng.multinomial(n_total, probs)`.
- **Quantitative Impact:** This adds a second layer of multinomial sampling variance (`Var_Thomas + 2·Var_Multinomial` instead of `Var_Thomas + 1·Var_Multinomial`), artificially inflating `g_thomas` and biasing `p_thomas` upward:
  - **Cat-5 (`[1, 0, 2, 9]`, `n_parents=3, σ=8 km`):** Reported `p_thomas = 0.4023` vs exact single-layer conditional Thomas (integrating the continuous 2D Gaussian mixture over the 4 scenes via `scipy.special.erf`, then drawing one `multinomial(12, probs)`): **`p_thomas = 0.2675`** (a **+50% upward bias**).
  - **Sensitivity sweep (exact, `n_parents=3`, `σ = 4, 8, 12 km`):** `p_thomas = 0.466, 0.268, 0.122` (vs reported `0.569, 0.417, 0.315`). Even at `n_parents=10, σ=12 km`, exact `p_thomas = 0.0077 > 0.005`.
  - **All-70 (`[11, 12, 11, 36]`):** Reported `0.7041` vs exact **`0.6809`**.
- **Required Action:** Replace the double-sampling block in `src/model_c_pleiades.py:78-92` with exact `erf` integration of the Thomas Gaussian mixture over the 4 scene rectangles followed by a **single** `rng.multinomial(n_total, probs)` draw, add a permanent pytest regression test in `tests/test_models.py`, and regenerate `results/unblind_audit_results.json`, `STATUS.md`, and `GRIEF.md` with the exact `p_thomas` values.

### R2. Correct Two Factual Prose Discrepancies vs `results/unblind_audit_results.json` (Required)
1. **VIIRS `VNP14IMG` earliest corridor overpass time:**
   - **Locations:** `STATUS.md:27` (`VIIRS VNP14IMG crossed at ~07:30 UTC`) and `GRIEF.md:10` (`Aqua (MYD14) and Suomi-NPP (VNP14IMG) did not cross until 07:20–07:30 UTC (> 7 hours late)`).
   - **Actual Data (`results/unblind_audit_results.json:161-171`, verified live via CMR):** `VNP14IMG.A2014067.0548.002` (`lat=[-32.2,-7.3], lon=[101.3,135.9]`) intersected the northern 7th-arc corridor at **`05:48:00 UTC`** (**`328.52 min` = `5.48 hours`** after `00:19:29 UTC`), whereas `07:24 UTC` (`424.5 min`) was the first southern-corridor (`30°S–40°S`) pass. Update `STATUS.md:27` and `GRIEF.md:10` to report `05:48 UTC` (`5.48 hr`, northern corridor) and `07:24 UTC` (`7.08 hr`, southern corridor).
2. **Unaccounted `6` `MOD14` fire pixels in prose:**
   - **Locations:** `results/unblind_audit_results.json:86` (`corridor_fire_pixels_sum: 13`) vs `STATUS.md:28` and `GRIEF.md:12` (which only explain the `7` fire pixels in `MOD14.A2014067.0300.061`).
   - **Actual Data (verified live via CMR):** The remaining `6` fire pixels are in `MOD14.A2014067.1510.061` (`15:10 UTC`, `14.8 hr` post-impact, `lat=[-34.2,-13.1], lon=[100.1,127.5]`, overlapping Western Australia/Indonesia land). Disclose both granules (`7` at `03:00 UTC` + `6` at `15:10 UTC` = `13` land-overlap pixels; `0` open-ocean pixels in GIBS) in `STATUS.md` and `GRIEF.md`.

### R3. Minor Code / Documentation / Replay Cleanup (Recommended & Quick)
1. **Disclose `FREEZE.md:36` vs `src/model_a_thermal.py:134-136` threshold wording:** `FREEZE.md:36` wrote `p_emp < 0.005`, which is mathematically unattainable with `n_ctrl = 20` (`min p_emp = 1/21 = 0.0476`), whereas the frozen code (`src/model_a_thermal.py:136`) uses `p_poisson < 0.005` (with Jeffreys pseudo-count `0.5`). Do **not** alter `FREEZE.md`; add a one-line disclosure in `GRIEF.md` / `STATUS.md`.
2. **Fix stale bbox comments:** Update stale `[84, 108]E` / `24x20 deg bbox` comments in `src/geometry.py:66` and `tests/test_models.py:58` to match the actual frozen `BBOX_LON_MIN=78.0, BBOX_LON_MAX=110.0` (`32° × 20°`, `480×400` grid = `0.0667° × 0.05°/px`).
3. **Complete `--replay` verification for Model B (`src/run_unblind_audit.py:258,262-270`):** `--replay` currently only recomputes Model C, despite its help text claiming Model B/C verification. Recompute Model B's deterministic `physical_thresholds` and `mc_visibility_2000_trials` from the saved `actual_min_lag_min` and `cloud_fraction_used` and assert bit-for-bit equality.

---

## 3. Path to `VERDICT: ACCEPT`
Apply R1, R2, and R3 in a clean revision commit, re-run `pytest` and `--replay` in a fresh clone, and resubmit for a rapid R2 check. No changes to `FREEZE.md` are needed or permitted.
