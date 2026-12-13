# GRIEF.md — Adversarial Referee Audit of Our Own Result

Written from the perspective of the harshest referee attacking every weakness, blind spot, and failure mode in our own analysis.

---

## Critique 1: "Zero open-ocean thermal detections (`0` on March 8, `0` across 20 control days) is a non-result because operational `MOD14`/`VNP14IMG` algorithms mask water AND Terra didn't pass until `03:00 UTC`!"
- **Validity:** **100% VALID AND FATAL TO ANY CLAIM THAT THERMAL ARCHIVES RULE OUT AN IMPACT.**
- **Quantitative Proof:**
  1. **Orbital Lag Counterexample:** The earliest thermal sensor to cross the 7th-arc corridor after `00:19:29 UTC` was Terra MODIS (`MOD14.A2014067.0300.061`) at **`03:00:00 UTC`** — **`160.52 minutes` (`2.68 hours`) late**. Suomi-NPP VIIRS (`VNP14IMG.A2014067.0548.002`, `lat=[-32.2,-7.3], lon=[101.3,135.9]`) did not intersect the northern corridor until **`05:48:00 UTC`** (`328.52 min` = `5.48 hours` late), and the southern corridor (`30°S–40°S`) until **`07:24:00 UTC`** (`424.5 min` = `7.08 hours` late); Aqua MODIS (`MYD14`) did not cross until **`07:20:00 UTC`** (`420.52 min` = `7.01 hours` late). Under our 2,000-trial Monte Carlo forward model (Model B), `P_det(actual lag = 160.5 min) = 0.0000`. Even an enormous burning fuel slick would extinguish hours before the first polar-orbiting thermal overpass.
  2. **Water-Masking Blind Spot:** Standard Collection 6.1 `MOD14`/`MYD14` and Collection 2 `VNP14IMG` active-fire products apply a land/water mask that suppresses low/nominal-confidence ocean thermal detections (only extreme hot spots or offshore gas flares survive). Therefore, `0` thermal detections on both March 8 and all 20 control days proves **only** that no extreme, long-lived (> 2.7 hr) marine thermal anomaly occurred — it does **NOT** constrain a transient impact flash.
  3. **Granule-Level vs Pixel-Level Trap (All `13` `MOD14` Fire Pixels Accounted For):** `results/unblind_audit_results.json` records `corridor_fire_pixels_sum = 13` across the 8 March 8 `MOD14` granules intersecting the corridor, which a naive script would misclassify as MH370 thermal hits! Polygon inspection proves all `13` pixels come from two wide (`2,330 km`) swaths overlapping Western Australia/Indonesia land: **`7`** in `MOD14.A2014067.0300.061` (`03:00 UTC`, `lat=[-28.75,-7.52], lon=[95.40,121.84]`) and **`6`** in `MOD14.A2014067.1510.061` (`15:10 UTC`, `14.8 hr` post-impact, `lat=[-34.2,-13.1], lon=[100.1,127.5]`). Our masked open-ocean GIBS raster confirmed **`0` open-ocean fire pixels**.
  4. **Pre-Registration Threshold Wording Disclosure (`FREEZE.md:36` vs `src/model_a_thermal.py:136`):** `FREEZE.md:36` wrote `p_emp < 0.005`, which is mathematically unattainable with `n_ctrl = 20` control days (`min p_emp = 1/21 = 0.0476`), whereas the frozen code (`src/model_a_thermal.py:136`) evaluates `p_poisson < 0.005` (with Jeffreys pseudo-count `0.5`, `target_count >= 2`, and `target_count > ctrl.max()`). `FREEZE.md` is intentionally left unaltered; with `0` target pixels (`p_poisson = 1.0`, `p_emp = 1.0`), both criteria yield the identical null result.

---

## Critique 2: "Cloud cover, sunglint, and 30 m–1 km pixel dilution completely defeat public optical/IR archives for aircraft debris."
- **Validity:** **100% VALID — PROVED NUMERICALLY BY MODEL B.**
- **Concrete Counterexamples:**
  1. **Cloud-Obstruction Counterexample:** Across `110` real `MOD06_L2` granules intersecting the 7th-arc corridor during March 8–23, 2014, mean IR cloud-top retrieval fraction was **`84.33%`** (median **`85.21%`**). Even in a counterfactual zero-lag VIIRS pass (`Δt = 0`), clouds alone cap thermal detection probability at **`P_det = 0.1415`**.
  2. **Landsat-8 Open-Ocean Archive Gap:** Both Element84 Earth Search STAC and Microsoft Planetary Computer STAC return only **`1` Landsat-8 scene** (`LC08_L2SR_136086_20140323_02_T2`, March 23, 2014, **`93.89%` cloud cover**, covering the St. Paul/Amsterdam Island edge) across the entire 16-day repeat cycle over `[78°E–110°E, 40°S–20°S]`. Public Landsat-8 simply did not image the open-ocean 7th arc.
  3. **Pixel-Dilution Counterexample:** A Boeing 777 flaperon (`~3.0 m²`, bright albedo `ρ = 0.65` vs ocean `ρ = 0.04`) produces:
     - `SNR = 0.136` in a `30 m` Landsat-8 pixel (needs `110.7 m²` for `SNR = 5` — **`37×` too small**).
     - `SNR = 0.0020` in a `250 m` MODIS pixel (needs `7,684 m²` — **`2,561×` too small**).
     - `SNR = 0.0009` in a `375 m` VIIRS pixel (needs `17,290 m²` — **`5,763×` too small**).
  4. **Sunglint & Whitecap Counterexample (Even at 0.5 m Pleiades Resolution):** Adding realistic specular sunglint (`glint_boost = 0.15`) raises Pleiades 1A's minimum detectable debris area **`6.1×`** (from `0.051 m²` to `0.312 m²`), and Roaring Forties breaking-wave whitecaps (`ρ ≈ 0.5–0.6`) mimic white aircraft paint at `0.5–2.0 m` scale.

---

## Critique 3: "Model C relies on published scene-level counts from Geoscience Australia Record 2017/13 rather than raw pixel-level Pleiades 1A imagery (which is restricted/commercial) or full 70-object coordinates."
- **Validity:** **VALID LIMITATION — DISCLOSED EXPLICITLY.**
- **Impact & Mitigation:** Raw Pleiades 1A imagery is commercial Airbus/CNES data, not in any free public archive. Using the official GA Record 2017/13 per-scene counts (`[11, 12, 11, 36]` total; `[1, 0, 2, 9]` Category-5 "probably man-made") already yields a decisive statistical finding:
  - Naive uniform CSR is strongly rejected (`G = 15.96`, `p_CSR = 0.0010` for Cat 5; `G = 22.45`, `p_CSR = 0.0010` for all 70).
  - **HOWEVER**, once we replace the straw-man CSR null with a realistic **exact single-layer `erf`-integrated Thomas / Neyman-Scott ocean-front clustering null (`H0b`)** (fixing an R1 double-sampling overdispersion bug that had inflated Cat-5 `p_thomas` from `0.270` to `0.402`), the significance still vanishes completely (**`p_Thomas = 0.2699`** for Cat 5; **`0.486, 0.277, 0.121`** across `σ = 4, 8, 12 km`; **`p_Thomas = 0.6582`** for all 70)!
  - Even if full within-scene `(lat, lon)` coordinates were included, natural Langmuir windrows and submesoscale ocean fronts produce strong `< 1 km` clustering as well, so **spatial clustering alone cannot prove MH370 origin without physical recovery or sub-10 cm shape resolution**.

---

## Critique 4: "Did you check geostationary meteorological satellites (MTSAT-2 / FY-2E / Meteosat-7) for an instantaneous 00:19 UTC flash?"
- **Validity:** **VALID GAP — DISCLOSED EXPLICITLY.**
- **Physical Check:** Geostationary IR imagers in 2014 (MTSAT-2 at `145°E`, FY-2E at `105°E`, Meteosat-7 at `57.5°E`) had **`4–5 km` nadir IR pixels** (`16–25 km²` per pixel, `~30–40 km²` at `35°S` viewing angle) and `30–60 min` full-disk cadence. By Model B's Planck dilution law, a `5 km` IR pixel (`2.5 × 10^7 m²`) requires a fire area `25×` larger than MODIS 1 km (`> 1,500 m²` at `1200 K` in clear sky, `> 10,000 m²` through partial cloud) to produce `ΔT_B = 15 K` — far exceeding an airliner impact flash lasting seconds. Thus omitting geostationary IR does not weaken our conclusion, though it is an explicit scope boundary.
