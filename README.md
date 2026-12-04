# How many robustness evaluations does a model-size frontier need?
A reproducible finite-panel study in RAM-MOENAS. Given a set of fitted models, known parameter counts and several labelled test environments, the evaluator returns the best feasible worst-condition accuracy for every device size cap. It can also optimize the mean of the two weakest conditions.

**Result.** Across all 1,555 pinned timm configurations, an online hardest-first rule used 1,766 of 7,775 candidate–condition evaluations and recovered the exhaustive worst-condition envelope. A row-specific oracle for that same size sweep uses 1,703. Historical-reference optimization helps on some panels but costs more from a cold start than using completed rows. The comparison is about validation inference after fitting. The package includes 288 freshly trained MLP instances on optical digits, an external published model-zoo panel, existing CNN measurements, and independent-image/shift transfer tests.

## Open the results
* `paper/main.pdf` is the nine-page English manuscript, including supplementary results, proofs and references. `paper/pi_review.pdf` is a Vietnamese PI brief.
* `results/tables/primary_statistics.csv` contains paired differences, interval endpoints, variation and adjusted p-values. `results/raw/whole.csv` contains the full-catalogue comparison.
* `results/raw/conformal.csv` and `main_diagnostics.csv.gz` separate marginal calibration, exact archive recovery and held-out performance.
* See `benchmarks/DATA.md` for row identity, sample design, hashes and upstream conditions. `PROJECT_STATUS.md` and `research/INDEPENDENT_REVIEW.md` record outstanding claims.

## Install and reproduce
Python 3.12 was used on CPU. The ordinary replay uses only included measurements. No GPU, paid service, API key or network dataset request is required once dependencies are installed.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
make test
make reproduce
make paper
```

`make reproduce` reruns the primary and supplementary panels, NASWOT reconstruction, live inference timings and independent audit. `make paper` requires a normal XeLaTeX installation with fontspec, amsmath, booktabs, graphicx, fancyhdr, hyperref and Latin Modern. To regenerate the MLP observations from the bundled scikit-learn dataset, run `make train` before the replay. Fresh fit timings and controller/wall times vary. Scientific count columns are deterministic in the pinned environment. To check distribution integrity run `sha256sum -c SHA256SUMS` before modifying outputs. To rebuild only the manuscript tables and plot, run `make analyze`.

## How the evaluator works
Sort rows by parameter count. Within a row, complete each unmeasured score with 100% and calculate the mean of the lowest k scores. If even this upper bound cannot improve the smaller-model incumbent, stop. Otherwise query the next condition. Historical DP chooses a fixed order that is optimal for its reference rows at that threshold. The online comparator sorts conditions by the mean from previously completed candidates and pays for zero external reference rows. Full proofs, counterexamples and costs appear in `research/theory/`. See `src/reliable_nas/search.py` for the implementation.

## Repository map
|Location|Contents|
|---|---|
|`src/reliable_nas/`|Panel loaders, query oracle, evaluation policies, metric computation|
|`scripts/`|Panel preparation, training, statistical analysis, baseline reproduction and independent audit|
|`benchmarks/`|Configurations, derived measurements, source and license information|
|`results/raw/`|Seed-level observations, example cell traces, inference timings, training evidence and logs|
|`results/tables/`, `results/figures/`|Generated publication material|
|`research/literature/`|27 verified references, BibTeX, comparison, gaps, search limitations and novelty assessment|
|`research/algorithm/`, `research/theory/`|Method specification, tests, mathematical assumptions and proofs|
|`research/experiments/`|Frozen protocol and quantitative ablation report|
|`paper/`|Editable manuscripts and PDFs|
|`tests/`|Numerical invariants, enumeration and integration checks|

## Scope and publication
timm evaluates model configurations that differ in recipe or resolution. The controlled tests use shallower networks. Training cost, latency, arbitrary distribution shifts and a competitive deep-cell NAS result are outside the demonstrated claim. Dataset and reuse information are in LICENSE and benchmarks/DATA.md.

If no remote exists, from the extracted project root (after authenticating your own GitHub CLI), create a new private repository using the following commands. Select a public release license separately before making it public.
```sh
git init -b main
git add .
git -c user.name="RAM-MOENAS research project" -c user.email="research@local.invalid" commit -m "Release reproducible robustness frontier study"
gh repo create reliable-nas-research --private --source=. --remote=origin --push
```
