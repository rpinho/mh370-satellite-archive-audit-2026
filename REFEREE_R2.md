# REFEREE_R2.md — Blind CLEAN_ROOM R2 Verification of Lead #61 (`mh370_satellite_archive_check`)

**Audited Commit (`HEAD`):** `a3f0983a08404937e51637b305c749b2246a02a1`  
**Pre-Registration Commit:** `2b362987cb75be743c92397b936868543be15290`  
**Audit Date (UTC):** 2026-12-13T18:54:00Z  
**Referee Mode:** Strict adversarial blind `CLEAN_ROOM` under `SWARM_IT_RULES.md`  
**Social Embargo:** GitHub + Zenodo archival release only; NO X/social posts.

---

## VERDICT: ACCEPT

All three R1 revision items (`R1`, `R2`, `R3`) have been cleanly, accurately, and verifiably resolved in commit `a3f0983a` with `FREEZE.md` untouched since pre-registration (`2b362987`).

---

## R2 Verification Checklist

1. **Pre-registration immutability (`FREEZE.md`) — PASS**
   - `git diff 2b362987..a3f0983a -- FREEZE.md` is empty (`0` bytes changed).
   - Commit order verified: `2b362987` (FREEZE) → `040a8aa6` (UNBLIND) → `a3f0983a` (R1 REVISION).
2. **R1 Fix (Exact single-layer `erf`-integrated Thomas null) — PASS**
   - `src/model_c_pleiades.py:57-129` (`thomas_scene_probabilities` + `evaluate_pleiades_clustering`) replaces finite-sample double-sampling with exact analytical 2D Gaussian `scipy.special.erf` integration over the 4 scene rectangles followed by a single `rng.multinomial(n_total, probs)` draw.
   - Updated `results/unblind_audit_results.json:307-338`, `STATUS.md`, and `GRIEF.md` match independent referee calculation: Cat-5 `p_thomas = 0.2699` (sensitivity `σ = 4, 8, 12 km`: `0.486, 0.277, 0.121`), All-70 `p_thomas = 0.6582`, `reject_both_nulls = False`.
   - Permanent regression test `test_regression_thomas_no_double_sampling_overdispersion` (`tests/test_models.py:143-157`) verifies `mean_g` converges to `χ²(3)` mean (`~3.0`, not `~6.0`) in the homogeneous `σ → ∞` limit.
3. **R2 Fix (Factual prose accuracy) — PASS**
   - `GRIEF.md:10` and `STATUS.md` accurately report `VNP14IMG.A2014067.0548.002` at `05:48:00 UTC` (`328.52 min` = `5.48 hr`, northern corridor) and `07:24:00 UTC` (`424.5 min` = `7.08 hr`, southern corridor), plus Terra `03:00:00 UTC` (`160.52 min` = `2.68 hr`) and Aqua `07:20:00 UTC` (`420.52 min` = `7.01 hr`).
   - All `13` `MOD14` corridor-granule fire pixels are explicitly accounted for (`7` in `03:00 UTC` + `6` in `15:10 UTC`, both Western Australia/Indonesia land overlap; `0` open-ocean fire pixels in GIBS).
4. **R3 Fix (Threshold disclosure, bbox comments, Model B+C `--replay`) — PASS**
   - `FREEZE.md:36` (`p_emp < 0.005`) vs `src/model_a_thermal.py:136` (`p_poisson < 0.005`) transparently disclosed in `GRIEF.md:13` without altering `FREEZE.md`.
   - Stale `[84, 108]E` / `24×20` comments updated in `src/geometry.py:66` and `tests/test_models.py:59`.
   - `src/run_unblind_audit.py --replay` and `test_regression_unblind_snapshot_replay_and_invariants` (`tests/test_models.py:160-182`) now verify BOTH Model B (`physical_thresholds` + `mc_visibility_2000_trials`) and Model C bit-for-bit against `results/unblind_audit_results.json`.
5. **Fresh-clone reproducibility & resource budget — PASS**
   - Clean clone at `a3f0983a08404937e51637b305c749b2246a02a1`:
     - `pytest -v`: **`11/11 PASSED`** in `1.10s`, max RSS **`127.6 MB`** (`0.122 GB` < `0.4 GB`, peak memory footprint `98.5 MB`).
     - `python -m src.run_unblind_audit --replay`: **`REPLAY OK`** in `0.64s`, max RSS **`109.4 MB`** (`0.104 GB` < `0.4 GB`, peak memory footprint `80.5 MB`).

---

**Final Decision:** **`VERDICT: ACCEPT`** — cleared for private/archival GitHub + Zenodo DOI publication under the MH370 **SOCIAL EMBARGO** (NO X/social posts).
