# MH370 Public Satellite Archive Audit (2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25164010.svg)](https://doi.org/10.5281/zenodo.25164010)

> **Policy Notice:** This archival open-science repository is under a **social embargo** (no X/social media promotion or external outreach). See [`LAUNCH_FACTS.md`](LAUNCH_FACTS.md).

A pre-registered, three-model audit of **public March 8–23, 2014 satellite archives** (NASA GIBS WMS, NASA CMR MODIS/VIIRS Level-2, Element84 & Microsoft Planetary Computer Landsat-8 STAC) and **Geoscience Australia Record 2017/13 Pleiades 1A** floating-object counts over the MH370 7th-arc corridor (`20°S–40°S, ±100 NM`), calibrated on **6,000 pre-unblinding synthetic trials** (`2,000` per model).

---

## Authorship & AI-Assistance Disclosure

- **Author:** Ricardo Pinho ([ORCID: 0009-0006-2744-2599](https://orcid.org/0009-0006-2744-2599))
- **Disclosure:** Directed by Ricardo Pinho; analysis and independent blind CLEAN_ROOM refereeing (R1 & R2) performed by AI agents; numbers reproduced bit-for-bit from a fresh clone. Not externally peer-reviewed.
- **Independent Blind Audit:** R2 **`VERDICT: ACCEPT`** (`11/11` pytest tests passing, live NASA GIBS/CMR verification, exact `erf`-integrated Thomas null verified, bit-for-bit Model B + Model C `--replay` fresh-clone reproducibility verified — see [`REFEREE_R1.md`](REFEREE_R1.md) and [`REFEREE_R2.md`](REFEREE_R2.md)).

---

## Headline Scientific Findings (Clean Negative / Null Audit)

1. **Zero Open-Ocean Thermal Anomalies & Zero `00:00–03:00 UTC` Polar-Orbiting Overpasses (Model A):**
   Across NASA GIBS WMS open-ocean masks for Terra MODIS, Aqua MODIS, and Suomi-NPP VIIRS, March 8, 2014 contains **`0`** open-ocean thermal pixels vs **`0`** across all 20 control days (`p_poisson = 1.0`, `p_emp = 1.0`). NASA CMR Level-2 queries show **`0`** `MOD14`/`MYD14`/`VNP14IMG`/`VNP02DNB` overpasses intersecting the corridor during `00:00–03:00 UTC`. The earliest post-impact pass was Terra `MOD14.A2014067.0300.061` at **`03:00:00 UTC`** (**`Δt = 160.52 min` = `2.68 hr`** after `00:19:29 UTC`), followed by Suomi-NPP VIIRS `VNP14IMG.A2014067.0548.002` at **`05:48:00 UTC`** (`5.48 hr`, northern corridor) and **`07:24:00 UTC`** (`7.08 hr`, southern corridor `30°S–40°S`), and Aqua `MYD14` at **`07:20:00 UTC`** (`7.01 hr`). All `13` granule-level `MOD14` fire pixels (`7` at `03:00 UTC` + `6` at `15:10 UTC`) are Western Australia/Indonesia land fires.
2. **Physical Unobservability in Public Optical/IR Archives (Model B):**
   - **Landsat-8 open-ocean gap:** Both Element84 Earth Search and Microsoft Planetary Computer STAC return only **`1`** scene across March 8–23, 2014 (`LC08_L2SR_136086_20140323_02_T2`, island edge, **`93.89%`** cloud cover) — effectively **`~0%`** open-ocean 7th-arc coverage.
   - **Persistent cloud cover:** Across `110` `MOD06_L2` corridor granules (Mar 8–23), mean IR cloud retrieval fraction was **`84.33%`** (median **`85.21%`**).
   - **Planck & optical dilution:** A `3 m²` B777 flaperon yields single-pixel `SNR = 0.136` in Landsat-8 (`30 m`, needs `110.7 m²` for `SNR = 5`) and `0.0020` in MODIS (`250 m`, needs `7,684 m²`). In a 2,000-trial Monte Carlo forward model at the actual `160.5 min` lag and `84.33%` cloud fraction, thermal detection probability is **`P_det = 0.0000`** (`0.1415` even for a counterfactual zero-lag VIIRS pass).
3. **GA Record 2017/13 Pleiades 1A Clustering Fails a Realistic Ocean-Front Null (Model C):**
   The official Geoscience Australia Record 2017/13 March 23, 2014 Pleiades 1A catalog (`70` total objects `[11, 12, 11, 36]`, `12` Category-5 "probably man-made" `[1, 0, 2, 9]` across `2,000 km²` at `0.5 m` GSD) strongly rejects naive uniform Complete Spatial Randomness (**`p_CSR = 0.0010`** for both Cat-5 and All-70), **but fails to reject** an exact single-layer `erf`-integrated Thomas ocean-front clustering null (**`p_Thomas = 0.2699`** for Cat-5; sensitivity `σ = 4, 8, 12 km`: `0.486, 0.277, 0.121`; **`p_Thomas = 0.6582`** for All-70; `reject_both_nulls = False`).

---

## Summary Tables

### 1. Pre-Unblinding Synthetic Calibration (`6,000` Trials — `results/calibration_pre_unblind.json`)

| Model | Trials | Metric | Result | Gate |
|---|---|---|---|---|
| **Model A (Thermal Excess)** | `2,000` | `FPR` / `TPR` | `0.000` / `1.000` | **PASS** |
| **Model B (Physics Forward)** | `2,000` | `FPR_th` / `TPR_th` / `FPR_opt` / `TPR_opt` | `0.000` / `1.000` / `0.000` / `1.000` | **PASS** |
| **Model C (Pleiades Clustering)** | `2,000` | `FPR_csr` / `TPR_localized` | `0.007` (`<= 0.01`) / `1.000` | **PASS** |

### 2. Real Public March 8–23, 2014 Archive Audit (`results/unblind_audit_results.json`)

| Audit Component | Key Observable | Result | Verdict |
|---|---|---|---|
| **GIBS Open-Ocean Thermal** | Mar 8 vs 20 control days (Terra, Aqua, VIIRS) | `0` vs `0` (`p_poisson = 1.0`) | **NULL** |
| **CMR L2 Overpass Lag** | Earliest corridor pass post-`00:19:29 UTC` | Terra `03:00 UTC` (`2.68 hr`), VIIRS `05:48`/`07:24 UTC` | **NO `00:00–03:00 UTC` PASS** |
| **MOD06_L2 IR Cloud Cover** | `110` corridor granules (Mar 8–23) | `84.33%` mean (`85.21%` median) | **HEAVY CLOUD** |
| **Landsat-8 STAC Coverage** | Element84 + Planetary Computer (Mar 8–23) | `1` island-edge scene (`93.89%` cloud, `~0%` open ocean) | **UNOBSERVABLE** |
| **Thermal Visibility MC** | `2,000` trials (`Δt = 160.5 min`, `f_cloud = 0.843`) | `P_det = 0.0000` (`0.1415` at `Δt = 0`) | **UNOBSERVABLE** |
| **GA 2017 Pleiades Cat-5 (`12`)** | Exact `erf` Thomas null vs CSR (`2,000` trials each) | `G = 15.96`, `p_CSR = 0.0010`, `p_Thomas = 0.2699` | **FAILS THOMAS NULL** |
| **GA 2017 Pleiades All-70 (`70`)** | Exact `erf` Thomas null vs CSR (`2,000` trials each) | `G = 22.45`, `p_CSR = 0.0010`, `p_Thomas = 0.6582` | **FAILS THOMAS NULL** |

---

## Key Caveats & Limitations

See [`ASSUMPTIONS.md`](ASSUMPTIONS.md) for physical derivations and [`GRIEF.md`](GRIEF.md) for four adversarial critiques:
- **Water-masking & lag:** Operational `MOD14`/`VNP14IMG` algorithms mask water and crossed hours after `00:19:29 UTC`; zero detections prove no long-lived marine thermal anomaly existed, not the absence of a transient impact flash.
- **Commercial imagery & geostationary IR:** Raw Pleiades 1A pixels are commercial/restricted (Model C audits the official GA Record 2017/13 scene counts), and 2014 geostationary IR (`4–5 km` nadir pixels) is outside the polar-orbiting scope (requiring `> 1,500 m²` clear-sky fire area for `ΔT_B = 15 K`).
- **Pre-registration wording note:** `FREEZE.md:36` wrote `p_emp < 0.005` (unattainable for `n_ctrl = 20`, where `min p_emp = 1/21 = 0.0476`), whereas the frozen code (`src/model_a_thermal.py:136`) evaluates `p_poisson < 0.005` (Jeffreys pseudo-count `0.5`). `FREEZE.md` is unaltered; both yield the identical null (`p = 1.0`).

---

## Repository Structure

```text
.
├── ASSUMPTIONS.md                    # Physical derivations & assumption audit
├── CITATION.cff                      # Machine-readable citation metadata
├── FREEZE.md                         # Immutable pre-unblinding freeze (commit 2b362987)
├── GRIEF.md                          # Adversarial referee self-critique & counterexamples
├── LAUNCH_FACTS.md                   # Verified R2 headline receipt & social embargo notice
├── LICENSE                           # CC-BY-4.0 license
├── REFEREE_R1.md                     # Blind CLEAN_ROOM R1 audit (MINOR REVISION)
├── REFEREE_R2.md                     # Blind CLEAN_ROOM R2 audit (VERDICT: ACCEPT)
├── STATUS.md                         # Full verification summary & headline numbers
├── pyproject.toml                    # Pytest configuration
├── results/
│   ├── calibration_pre_unblind.json  # 6,000-trial pre-unblinding synthetic calibration
│   └── unblind_audit_results.json    # Real March 8–23, 2014 archive audit snapshot
├── src/
│   ├── __init__.py
│   ├── geometry.py                   # WGS-84 7th-arc corridor geometry & land/ocean mask
│   ├── model_a_thermal.py            # NASA GIBS WMS & CMR L2 thermal/overpass audit
│   ├── model_b_physics.py            # Planck radiative transfer, optical SNR & MC forward model
│   ├── model_c_pleiades.py           # Exact erf-integrated Thomas & CSR clustering tests
│   ├── run_calibration.py            # Pre-unblinding 6,000-trial calibration runner
│   └── run_unblind_audit.py          # Live audit + offline bit-for-bit --replay verifier
└── tests/
    └── test_models.py                # 11 unit, calibration & regression tests
```

---

## Reproducing From Scratch

Requires Python `>= 3.11`, `numpy`, `scipy`, `requests`, `pillow`, and `pytest`.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install numpy scipy requests pillow pytest

# 1. Run all 11 unit, calibration, and permanent regression tests
python -m pytest -v

# 2. Verify bit-for-bit Model B & Model C replay against results/unblind_audit_results.json
python -m src.run_unblind_audit --replay
```

---

## Citation

If you use this code, data, or analysis, please cite the Zenodo archival release (see also [`CITATION.cff`](CITATION.cff)):

> Pinho, R. (2026). *Pre-Registered Audit of Public March 8–23, 2014 Satellite Archives and Pleiades 1A Debris Clustering Along the MH370 7th Arc* (v1.0.0). Zenodo. https://doi.org/10.5281/zenodo.25164010 (Concept DOI: https://doi.org/10.5281/zenodo.25164009)

---

## License

Released under [CC-BY-4.0](LICENSE).
