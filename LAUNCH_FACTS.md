# LAUNCH_FACTS.md — MH370 Public Satellite Archive Audit (2026)

> **SOCIAL EMBARGO: no X/social until Ricardo's green light**
> Do NOT post anything to X, Instagram, TikTok, or any other social media, and do NOT contact any search operator, government agency, or family member.

## Publication & Provenance
- **Repository:** https://github.com/rpinho/mh370-satellite-archive-audit-2026
- **Zenodo Version DOI:** `10.5281/zenodo.25164010` (https://doi.org/10.5281/zenodo.25164010)
- **Zenodo Concept DOI:** `10.5281/zenodo.25164009` (https://doi.org/10.5281/zenodo.25164009)
- **Author:** Ricardo Pinho (ORCID: `0009-0006-2744-2599`)
- **AI-Assistance Disclosure:** Directed by Ricardo Pinho; analysis and independent blind CLEAN_ROOM refereeing (R1 & R2) performed by AI agents; numbers reproduced bit-for-bit from a fresh clone. Not externally peer-reviewed.
- **Independent Blind Referee Verdict:** R2 **`VERDICT: ACCEPT`** (`11/11` pytest passed, live NASA GIBS/CMR verification, bit-for-bit Model B + Model C `--replay` fresh-clone reproducibility verified — see `REFEREE_R1.md` and `REFEREE_R2.md`).
- **License:** CC-BY-4.0 (`LICENSE`).
- **Pre-Registration Commit:** `FREEZE.md` committed prior to unblinding (`2b362987cb75be743c92397b936868543be15290`, untouched through R2); R2 audited commit `a3f0983a08404937e51637b305c749b2246a02a1` (Lead #61).
- **Canonical Determinism SHA-256:**
  - `results/unblind_audit_results.json`: `b4fc1606f4f1043e96b617936ec12cd4c7b051f2a63eb50d0fa1e67dfe7f5b7e`
  - `results/calibration_pre_unblind.json`: `686d4e4e755ab64d409b1bdaaed2b827d6eae40e437cad38f52282bd8b92b82f`

## Verified R2 Headline Numbers (Bit-for-Bit Reproduced)

### 1. Study Design & Pre-Unblinding Calibration (`6,000` Trials)
- **Domain:** MH370 7th-arc corridor (`20°S–40°S`, `±100 NM`, bounding box `[78°E–110°E, 40°S–20°S]`), March 8–23, 2014 public NASA GIBS/CMR MODIS & VIIRS archives, Element84 & Microsoft Planetary Computer Landsat-8 STAC catalogs, and Geoscience Australia Record 2017/13 Pleiades 1A catalog.
- **Model A (`2,000` trials):** `FPR = 0.000`, `TPR = 1.000` (PASS)
- **Model B (`2,000` trials):** `FPR_thermal = 0.000`, `TPR_thermal = 1.000`, `FPR_optical = 0.000`, `TPR_optical = 1.000` (PASS)
- **Model C (`2,000` trials):** `FPR_csr = 0.007` (`<= 0.01`), `TPR_localized_field = 1.000` (PASS)

### 2. Model A — Open-Ocean Thermal & Overpass Timing Audit (NASA GIBS WMS + NASA CMR L2)
- **Open-ocean thermal pixels (March 8, 2014 vs 20 control days `2014-02-26` to `2014-03-18` excl. Mar 8):** **`0`** on March 8 vs **`0`** across all 20 control days for Terra MODIS (`MODIS_Terra_Thermal_Anomalies_All`), Aqua MODIS (`MODIS_Aqua_Thermal_Anomalies_All`), and Suomi-NPP VIIRS (`VIIRS_SNPP_Thermal_Anomalies_375m_All`) (`p_poisson = 1.0`, `p_emp = 1.0`).
- **Overpass timing (`00:00–03:00 UTC`):** **`0`** polar-orbiting `MOD14`, `MYD14`, `VNP14IMG`, or `VNP02DNB` granules intersected the 7th-arc corridor during `00:00–03:00 UTC`.
  - Earliest post-impact corridor pass: Terra `MOD14.A2014067.0300.061` at **`03:00:00 UTC`** (**`Δt = 160.52 min` = `2.68 hr`** after `00:19:29 UTC`).
  - Suomi-NPP VIIRS `VNP14IMG.A2014067.0548.002`: **`05:48:00 UTC`** (`328.52 min` = `5.48 hr`, northern corridor) and **`07:24:00 UTC`** (`424.5 min` = `7.08 hr`, southern corridor `30°S–40°S`).
  - Aqua `MYD14`: **`07:20:00 UTC`** (`420.52 min` = `7.01 hr`).
- **Land-overlap accounting:** All `13` granule-level `MOD14` fire pixels (`7` at `03:00 UTC` + `6` at `15:10 UTC`) are Western Australia/Indonesia land fires; open-ocean GIBS mask confirms **`0`** ocean fire pixels.

### 3. Model B — Swath, STAC & Cloud Coverage + Physical Detection Forward Model (Mar 8–23, 2014)
- **Public Landsat-8 STAC coverage (`2014-03-08` to `2014-03-23`):** Both Element84 Earth Search and Microsoft Planetary Computer return only **`1`** scene (`LC08_L2SR_136086_20140323_02_T2`, Mar 23, island edge, **`93.89%`** cloud cover) — effectively **`~0%`** open-ocean 7th-arc coverage.
- **MODIS IR cloud cover (`110` `MOD06_L2` corridor granules):** Mean **`84.33%`** (median **`85.21%`**).
- **Physical detection thresholds:** Thermal (`ΔT_B >= 15 K` at `1200 K`, clear sky): `5.31 m²` (VIIRS 375 m), `60.63 m²` (MODIS 1 km). Optical (`SNR >= 5`, `ρ_d = 0.65`, `ρ_w = 0.04`): `0.051 m²` clean / `0.312 m²` sunglint (Pleiades 0.5 m); `110.7 m²` (Landsat-8 30 m); `7,684 m²` (MODIS 250 m); `17,290 m²` (VIIRS 375 m). B777 flaperon (`3 m²`) single-pixel SNR: **`0.136`** (Landsat-8), **`0.0020`** (MODIS 250 m), **`24.4`** (Pleiades 0.5 m).
- **2,000-trial Monte Carlo thermal visibility:** Actual Mar 8 lag (`160.5 min`, `f_cloud = 0.843`): **`P_det = 0.0000`** (counterfactual zero-lag VIIRS pass: `P_det = 0.1415`).

### 4. Model C — Geoscience Australia Record 2017/13 Pleiades 1A (March 23, 2014) Audit
- **Catalog:** `70` total objects (`[11, 12, 11, 36]`) across `4` scenes (`2,000 km²`, `0.5 m` panchromatic), including `12` Category-5 "probably man-made" (`[1, 0, 2, 9]`). Density `0.035 / km²` (all 70) and `0.006 / km²` (Cat-5), within pelagic macro-debris background (`0.001–0.05 / km²`).
- **Clustering tests (`2,000` CSR + `2,000` exact single-layer `erf`-integrated Thomas ocean-front null trials):**
  - Cat-5 (`[1, 0, 2, 9]`): `G = 15.96`, **`p_CSR = 0.0010`**, **`p_Thomas = 0.2699`** (sensitivity `σ = 4, 8, 12 km`: `0.486, 0.277, 0.121`; `reject_both_nulls = False`).
  - All-70 (`[11, 12, 11, 36]`): `G = 22.45`, **`p_CSR = 0.0010`**, **`p_Thomas = 0.6582`** (`reject_both_nulls = False`).
- **Overall Verdict:** **CLEAN NEGATIVE / NULL AUDIT** — zero open-ocean anomalies in public March 8–23, 2014 archives, physical unobservability proved from first principles, and GA 2017 Pleiades 1A clustering fails to reject a realistic ocean-front convergence null.
