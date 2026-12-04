# Experiment log
Staged replay on CPU. Each row below counts a method/configuration run, not an independent dataset. Smoke and pilot seeds are distinct from main seeds.

| stage | rows | exact | wall_s | peak_MiB | exit |
|---|---|---|---|---|---|
| smoke | 54 | 54 | 0.58 | 56.70 | 0 |
| pilot | 702 | 702 | 1.32 | 58.63 | 0 |
| main | 16000 | 16000 | 19.07 | 106.14 | 0 |
* Fresh MLP fitting: 288 fits, summed fit time 30.17 seconds. Val/test predictions and bookkeeping were additional. Seeds and per-fit counts are in benchmarks/data/fresh_fits.csv. Checkpoints were recorded after each completed fit.
* NASWOT: 81 independent kernel reconstructions on optical Digits, maximum absolute discrepancy from prior recorded log determinants 5.68e-14. Covers 3 splits × 3 kernels × 3 widths × 3 initialization seeds at fixed example pool size. The code counts identical binary gates directly.
* Supplementary logs: 520 calibration panel rows; 2880 search checkpoints; 104 full catalogue/grid replay rows; 36 real CPU timings. Public model weights were not run locally.
* The 40 primary draw seeds were reused across methods and size conditions. Variation over fixed splits is aggregated before testing. The hardware record is in results/raw/environment.json.
* Early recoverable failures: a strict data join exposed one unmatched preprocessing key; corrected the expected count without inspecting performance. The machine lacked /usr/bin/time; used Python resource accounting instead. Two LaTeX environment/build issues were resolved before rendering. The remote Jung benchmark archive could not be downloaded.
* Reproduction evidence: results/raw/audit.log, results/raw/tests.log and the SHA-256 manifest. Performance tables come directly from CSV outputs and manuscript macros.
