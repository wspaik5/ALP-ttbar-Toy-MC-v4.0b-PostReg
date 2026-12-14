# ALP-ttbar Toy MC v4.0b — Post-Registration

**FCC-ee-Motivated Material-Budget (X/X0) Scan of the Two-Stage Discriminator in a Simplified LHCb VELO Geometry — Results**

- DOI: [10.5281/zenodo.25177633](https://doi.org/10.5281/zenodo.25177633)
- Pre-registration: [10.5281/zenodo.25147235](https://doi.org/10.5281/zenodo.25147235) (code: [ALP-ttbar-Toy-MC-v4.0b-Prereg](https://github.com/wspaik5/ALP-ttbar-Toy-MC-v4.0b-Prereg))
- Date: 2026-12-14
- Author: Won Shik Paik (Independent Researcher, Auckland, New Zealand)

A toy Monte Carlo study of a displaced 17 MeV ALP → e⁺e⁻ in tt̄, not a detector simulation. v4.0b keeps the 17 MeV ALP and the v4.0 simplified LHCb VELO layout, and scales the material of all 13 bands by s = 1, 0.5, 0.25 and 0.1. Arm A changes only the conversion probability; arm B also scales the multiple-scattering term by √s.

## Verdict: PARTIAL

C1, C2 and C4 were confirmed and C3 was refuted. The secondary predictions S1–S6 were all confirmed. Of the diagnostics, D1 was refuted and D2 was confirmed. All three gates passed:

- **G0:** all 900 published v4.0 rows were reproduced with 0 mismatches.
- **G1:** passed for all seven configurations.
- **G2:** worst ceiling fraction 0.00.

The registered run started at 2026-12-13 13:18:48 UTC, after the pre-registration was published, and took 4277 s. Nothing was changed after publication.

## Results

Arm M, x = 0, held-out stage-1 threshold at the 3% budget, means over seeds 350–399.

**Cost** is the relative increase of the toy UL proxy, ρ − 1 = UL_2s/UL_full − 1, averaged per seed. It is not CPU time. f_fit and N_fit are toy proxies for the number of full vertex fits.

| Config. | N_conv | f_fit | N_fit | Cost ρ − 1 | Retention | B_full | S_full |
|---|---|---|---|---|---|---|---|
| A1 | 18,640 | 0.8293 | 15,458 | +0.50% | 96.94% | 0.63 | 686 |
| A0.5 | 9,337 | 0.8288 | 7,738 | +0.48% | 96.94% | 1.02 | 697 |
| A0.25 | 4,683 | 0.8303 | 3,888 | +0.51% | 96.94% | 1.63 | 727 |
| A0.1 | 1,873 | 0.8282 | 1,551 | +0.54% | 96.94% | 1.97 | 786 |
| B0.5 | 9,337 | 0.8246 | 7,699 | +0.46% | 96.92% | 1.09 | 696 |
| B0.25 | 4,683 | 0.8243 | 3,860 | +0.58% | 96.92% | 1.73 | 727 |
| B0.1 | 1,873 | 0.8212 | 1,538 | +0.56% | 96.93% | 2.03 | 789 |

- **Fewer candidates, same share (C1, S1, S5).** Lighter material reduces the number of conversion candidates in proportion: the yield ratio is 0.1005 against an analytic 0.1006. The fraction sent to the full fit does not change: |Δf_fit| = 0.0011 against a margin of 0.02. This follows from the tag's normalised conversion density.
- **Stable operating point (C2, S2, S6).** The 3% held-out cost is between +0.46% and +0.58% in all seven configurations.
- **Multiple scattering (C4, S4).** Arm B lowers f_fit by 0.004–0.007. The shift is resolved statistically but sits well inside the pre-set equivalence margin of 0.02. The cost changes by less than 0.1 percentage points.
- **C3 refuted.** The full-tag background rises as material falls (0.63 → 1.97). The UL proxy max(3, 2√B)/S equals 3/S while B ≤ 2.25, so the optimiser loosens the cut: the median threshold goes from 9 to 6. It gains signal (686 → 786). After re-optimising the full-tag threshold at each material scale, the mean toy UL proxy was 12.5% lower at s = 0.1 than at s = 1. This is not a comparison at fixed full-tag signal retention; the 3% held-out budget applies to stage 1.
- **D1 refuted.** At x = 400 the cost is +1.17% at s = 0.1 against +1.16% at s = 1.

**Reading.** In this toy, under uniform material scaling with the same normalised position score and the 3% budget, the material budget changes how many candidates reach the full fit (N_fit 15,458 → 1,551) but not the share of them (f_fit 82.93% → 82.82%). A modified stage-1 score is a candidate for reducing the full-fit fraction at the same retention target; that is a hypothesis for a later study, not a result of v4.0b.

## Files

- **Registered outputs:**
  - `v40b_prereg_results.json` (md5 `fe1b1c77d745ceeef391cae82ecee544`)
  - `v40b_prereg_per_seed.csv` (md5 `d2b87915978d102929e107620dbb2d14`)
  - `v40b_prereg_prediction_scorecard.csv` (md5 `faa5de0453fc655bed9203fa98c821b4`)
  - `registered_run.log`
- **This report:**
  - `generate_v40b_postreg.py`
  - the post-registration PDF
- **Pre-registration package, unchanged:**
  - `run_v40b_prereg.py` (md5 `4499a494f8142e92b10aec87c9dfab7f`), `logic_tests_v40b.py` and its output
  - `analytic_expectations_v40b.py` and its `.json`
  - `v40b_prefreeze_closure.json`, `closure_run.log`, `smoke_run.log`, `superseded/`
  - the pre-registration PDF, `README_prereg.md`
  - v4.0–v3.2 modules and reference data, `frozen/`

## Reproduce

Run in a separate, freshly unzipped copy: the registered run overwrites `v40b_prereg_results.json`, `v40b_prereg_per_seed.csv` and `v40b_prereg_prediction_scorecard.csv`.

```
python run_v40b_prereg.py           # registered run (G0, then seeds 350-449), ~70 min on 2 cores
python generate_v40b_postreg.py     # this report from the registered outputs
```

- Requires Python 3, NumPy, SciPy, Matplotlib and ReportLab. The frozen modules are MD5-verified at start-up.
- The run was made on Linux with 2 worker processes (spawn start method).
- The PDF generators load the DejaVu fonts from `/usr/share/fonts/truetype/dejavu/`. On other systems, change those paths or install the fonts.
- A rerun should reproduce every per-seed value. `v40b_prereg_results.json` also records the run time and per-seed timing, so its MD5 can differ from the archived file even when all values agree; compare values, not the file hash.

## Next

v4.1 returns to the VELO as planned in the v4.0 post-registration. It will compare the position-only tag, the full tag and the two-stage method at a fixed layout. v4.2 will then add a VELO-like detector response.

## License

Code: MIT. Text and figures: CC BY 4.0.
