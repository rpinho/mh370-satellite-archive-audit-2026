# ASSUMPTIONS.md — Explicit Audit of Every Implicit Assumption

Every assumption in Models A, B, and C is listed below with either a mathematical/numerical proof or a concrete counterexample showing where it fails.

---

## Assumption 1: Spherical-Earth 7th-Arc Geometry vs WGS-84 Ellipsoid & Satellite Inclination
- **Statement:** Approximating the Inmarsat-3 F1 7th arc as a constant central-angle circle (`ψ = 45.32°`) around `(1.64°N, 64.53°E)` on a sphere of radius `R_E = 6,371.0 km` accurately centers the `±100 NM` (`±185.2 km`) corridor.
- **Numerical Verification:** WGS-84 oblateness (`f = 1/298.257`) shifts sub-satellite slant-range loci at `20°S–40°S` by `< 12 km` (`< 6.5%` of the `185.2 km` half-width). Satellite altitude and BTO calibration uncertainty (`±25 µs` → `±4–7 km`) are likewise `< 5%` of the `±100 NM` corridor.
- **Status:** **Verified** for corridor-level archive auditing (`< 15 km` error inside a `370.4 km` wide corridor). Not sufficient for pinpointing a `< 10 km` seafloor search box (which requires full ATSB/Inmarsat ephemeris + BFO dynamics).

## Assumption 2: NASA GIBS WMS `Thermal_Anomalies_All` faithfully reflects Level-2 `MOD14`/`MYD14`/`VNP14IMG` active-fire detections
- **Statement:** Rasterizing `MODIS_Terra_Thermal_Anomalies_All`, `MODIS_Aqua_Thermal_Anomalies_All`, and `VIIRS_SNPP_Thermal_Anomalies_375m_All` at `0.05°/px` (`~5.5 km/px`) preserves any active-fire detection in the open-ocean corridor.
- **Numerical Verification:** Tested on Western Australia calibration box (`[-35, 115, -20, 130]`) on `2014-02-01` (non-target): GIBS WMS rendered `132` nonzero MODIS Terra thermal pixels and `235` nonzero VIIRS 375 m thermal pixels.
- **Concrete Counterexample / Caveat:** GIBS WMS renders vector/point fire markers with a finite symbol footprint, so a single L2 fire pixel can render as `>= 2` raster pixels at `0.05°` zoom, AND standard MODIS/VIIRS operational fire-mask algorithms (`MOD14`/`VNP14IMG`) **explicitly mask out water pixels** by default in some confidence classes unless brightness temperatures exceed extreme thresholds (`T_4µm > 360 K`, saturating/extreme fire), which can suppress faint marine thermal anomalies (e.g., ships, gas flares, or small fuel slicks)! We therefore cross-check GIBS rasters against **Level-2 NASA CMR `MOD14`/`MYD14` `FIREPIXELS` granule metadata** AND compute the exact radiative-transfer threshold in Model B.

## Assumption 3: Orbital Overpass Coincidence with Impact Flash / Burning Fuel Slick
- **Statement:** A polar-orbiting thermal sensor (Terra MODIS, Aqua MODIS, Suomi-NPP VIIRS) can detect an impact flash or burning aviation-fuel slick on March 8, 2014 only if its swath intersects the impact point **while the thermal source is still above threshold**.
- **Concrete Counterexample:** A Boeing 777-200ER impact flash lasts `< 10–30 s`; an open-ocean Jet-A1 fuel slick after fuel exhaustion (by definition, tanks near empty at 00:19 UTC) either does not ignite or burns out in `< 5–15 min`. Sun-synchronous satellites cross `90°E–105°E` at fixed local solar times:
  - Terra (10:30 AM descending): `~02:30–04:00 UTC` (`Δt >= 2.2 hours` after `00:19 UTC`)
  - Aqua / Suomi-NPP (1:30 PM ascending): `~06:30–07:30 UTC` (`Δt >= 6.2 hours` after `00:19 UTC`)
  - Nighttime ascending/descending passes: `~14:30–19:30 UTC` (`Δt >= 14 hours` after `00:19 UTC`).
  Therefore, **even a 10,000 m² fireball at 00:19 UTC is physically unobservable by MODIS/VIIRS if it extinguishes before the first Terra overpass at ~02:30–04:00 UTC!**

## Assumption 4: Planck Blackbody Mixing & Clear-Sky Transmission in Model B
- **Statement:** Sub-pixel brightness temperature follows linear radiance mixing `L_mix = f B_λ(T_fire) + (1 - f) B_λ(T_bg)` with unit atmospheric transmittance `τ = 1` and unit emissivity `ε = 1`.
- **Concrete Counterexample:** Real maritime atmospheres at `3.74–3.96 µm` have `τ_atm ≈ 0.70–0.85` (water vapor + CO₂ absorption) and optically thick marine stratocumulus clouds (`τ_cloud > 5`) have `τ_trans = exp(-τ_cloud) < 0.007`, completely blocking surface IR radiation. Thus Model B's `τ = 1` clear-sky `A_min` is a **strict optimistic lower bound**; real required fire areas are `1.2×–1.5×` larger in clear skies and `∞` (undetectable) under clouds.

## Assumption 5: Optical Contrast SNR Linearity and Whitecap / Sunglint Noise
- **Statement:** Single-pixel optical contrast scales as `Δρ = (A_obj / A_px)(ρ_obj - ρ_ocean)` against stationary Gaussian ocean noise `σ_ocean`.
- **Concrete Counterexample:** In the Southern Indian Ocean ("Roaring Forties" / `30°S–40°S`), wind speeds of `10–20 m/s` produce breaking-wave whitecaps (`ρ_foam ≈ 0.5–0.6`, identical to white fuselage paint!) covering `1%–5%` of the sea surface, and specular sunglint elevates background reflectance and variance by `5×–15×`. Both are strongly **non-Gaussian heavy-tailed** false-positive sources. Thus `SNR >= 5` in a `0.5 m` Pleiades image guarantees **high false-positive rates** unless combined with multi-band spectral/shape/shadow discrimination (which requires `>= 4×4` pixels = `>= 2 m × 2 m`).

## Assumption 6: Complete Spatial Randomness (CSR) vs Natural Ocean-Front Clustering in Model C
- **Statement:** Rejecting Complete Spatial Randomness (uniform Poisson distribution across `PHR_1`–`PHR_4`) proves objects came from a single point-source crash (MH370).
- **Concrete Counterexample:** Open-ocean marine flotsam (fishing buoys, lost containers, plastics, kelp, whitecaps) is **not** CSR — mesoscale eddies, submesoscale convergence fronts, and Langmuir circulation concentrate natural debris into `5–20 km` filaments and patches. Therefore Model C explicitly tests a **Thomas / Neyman-Scott ocean-front cluster null (`H0b`)** in addition to CSR (`H0a`), and refuses to declare an aircraft-specific detection unless BOTH nulls are rejected at `p < 0.005`.
