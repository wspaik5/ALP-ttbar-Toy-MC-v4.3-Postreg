# ALP-ttbar Toy MC v4.3 — Post-Registration

**A Pre-Specified Background Model for Near/Far Material Categories in a Joint Dielectron Mass Fit in a Simplified LHCb VELO Geometry — Results**

- DOI: [10.5281/zenodo.25768002](https://doi.org/10.5281/zenodo.25768002)
- Pre-registration: [10.5281/zenodo.25652702](https://doi.org/10.5281/zenodo.25652702)
- Related Geant4 report: [10.5281/zenodo.25737413](https://doi.org/10.5281/zenodo.25737413)
- Date: 2027-01-01
- Author: Won Shik Paik (Independent Researcher, Auckland, New Zealand)

A toy Monte Carlo study of a displaced 17 MeV ALP → e⁺e⁻ in tt̄, not a detector simulation.

## Result

**Verdict: SUPPORTED.** All gates passed and all eight registered predictions were confirmed (seeds 1100–1199, calibration 1200–1249).

| k | R_cat, x = 0 | R_cat, x = 100 | bootstrap 95% range, x = 100 | floor-based (v4.2 method), x = 100 |
|---|---|---|---|---|
| 0.25 | 0.768 | 0.761 | [0.730, 0.790] | 0.729 |
| 0.5 | 0.737 | 0.779 | [0.756, 0.809] | 0.791 |
| 1 | 0.937 (range [0.885, 1.006]) | 0.843 | [0.807, 0.887] | 0.842 |
| 1.5 | 0.996 | 1.002 | – | 0.928 |

- Without a floor, the near/far gain survives. It is resolved at k ≤ 1 with the pile-up overlay, but not at k = 1 without it.
- At k = 1.5 the gain is gone. Here the floor-based method had produced a spurious gain of about 7%.
- Caveats:
  - The cut changes the near-category mass shape at k ≤ 0.5. S3 tests only k = 1. The M2 variant gives the same conclusion.
  - G2 passed with a largest deviation of 0.0405, against a tolerance of 0.05.

## Notation

| Symbol | Meaning |
|---|---|
| k | v4.2 resolution scale (k = 1 is the toy, σ_z ≈ 1 mm) |
| x | pile-up overlay strength (0 or 100) |
| ε_c | Jeffreys cut efficiency (n_cut,c + ½)/(n_all,c + 1) of category c |
| R_cat | UL_joint / UL_single with the model background (lower is better) |
| R′_null | the model background split in proportion to the signal; information-free reference (should be 1) |
| M2 | variant with the shape taken from the smoothed cut counts |
| q68 | Geant4 track only: 68% containment of the recoil momentum |

## Exploratory Geant4 track (not registered)

The toy treats conversion pairs as collinear. Small Geant4 jobs, run in an independent computing environment, checked this assumption (`exploratory_geant4/`):

- **G4-4:** Conversion probability and energy sharing agree with the toy. The pair mass depends on the physics list: about 3 MeV with LPM, and up to 10 MeV with the 5D model.
- **G4-4b:** The difference comes from the conversion model itself, G4BetheHeitler5DModel.
- **G4-4c:** Below 1 GeV the 5D model matches its reference paper (Bernard 2018, Fig. 6). Above 1 GeV it does not.
- **G4-4d/4e:** The difference appears in Geant4 11.2.2 and 11.5.0 and follows a one-line lower limit in `SampleSecondaries`. It is documented in a separate report, [10.5281/zenodo.25737413](https://doi.org/10.5281/zenodo.25737413), and has not been confirmed by the Geant4 Collaboration.

With unaffected model versions the pair mass is about 2–3 MeV. The toy assumption is therefore a provisionally acceptable approximation for the tested configurations, and the registered numbers are not changed by the exploratory track. A median alone does not validate the tail of the pair-mass distribution inside the 10–60 MeV window; this is left to v4.4.

## Next

v4.4: Geant4-generated conversion pairs as toy input. The pair mass will come from a conversion model that agrees with its reference.

## Files

- `ALP-ttbar_Toy-MC_v4.3_Post-Registration_..._2027-01-01.pdf` and `generate_v43_postreg.py`
- Registered outputs:
  - `v43_prereg_results.json`
  - `v43_prereg_templates.csv`
  - `v43_prereg_prediction_scorecard.csv`
  - `v43_registered_closure.json`
  - `registered_run.log`
  - `start_utc.txt`, `end_utc.txt`
- The pre-registration package, byte-identical to its archive. Its README was renamed `README_prereg.md`.
- `exploratory_geant4/`:
  - G4-4: toy reference written before the job, the unchanged Geant4 package, comparison scripts and output.
  - G4-4b: the unchanged package and analysis.
  - G4-4c: request, pre-run reference, interim package and comparison. Two wording changes were made in the archived request file, and its SHA256 list was regenerated.
  - G4-4d/4e: summary tables.

Rerun the registered study only in a separate unzipped copy, because the runner overwrites the registered outputs.

This product includes software developed by Members of the Geant4 Collaboration (http://cern.ch/geant4).

## License

Code: MIT. Text and figures: CC BY 4.0. Upstream Geant4 files inside the archived Geant4 packages are subject to the Geant4 Software License.
