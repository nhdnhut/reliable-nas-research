# Initial Audit Report
**Date:** 2026-12-04  
**Auditor:** Automated audit via independent code-path verification  
**Project:** RAM-MOENAS Robustness Frontier Study  
**Repository:** /home/nhut-nguyen/ram-moenas/extracted_research/reliable-nas-research/

---

## 1. Repository Structure Verification

### 1.1 Directory Layout
The repository follows the documented structure in README.md:

| Location | Contents | Verified |
|----------|----------|----------|
| `src/reliable_nas/` | Panel loaders, query oracle, evaluation policies, metric computation | ✅ |
| `scripts/` | Panel preparation, training, statistical analysis, baseline reproduction, independent audit | ✅ |
| `benchmarks/` | Configurations, derived measurements, source and license information | ✅ |
| `results/raw/` | Seed-level observations, example cell traces, inference timings, training evidence and logs | ✅ |
| `results/tables/`, `results/figures/` | Generated publication material | ✅ |
| `research/literature/` | 27 verified references, BibTeX, comparison, gaps, search limitations, novelty assessment | ✅ |
| `research/algorithm/`, `research/theory/` | Method specification, tests, mathematical assumptions and proofs | ✅ |
| `research/experiments/` | Frozen protocol and quantitative ablation report | ✅ |
| `paper/` | Editable manuscripts and PDFs | ✅ |
| `tests/` | Numerical invariants, enumeration and integration checks | ✅ |

### 1.2 Core Source Files
- `src/reliable_nas/__init__.py` - Empty package init
- `src/reliable_nas/panel.py` - Panel loading, data processing, draw function
- `src/reliable_nas/search.py` - Oracle, Order (DP/greedy/hard), sweep, alternate methods
- `src/reliable_nas/evaluate.py` - Replay logs, certified archive comparison, transfer analysis

---

## 2. Data Integrity Verification

### 2.1 Benchmark Data Files

| File | Rows (excl. header) | Columns | SHA256 Verified |
|------|---------------------|---------|-----------------|
| `benchmarks/data/timm.csv` | 1,555 | 8 (id, group, size, imagenet, imagenetv2-matched-frequency, sketch, imagenet-a, imagenet-r) | ✅ (SHA256SUMS) |
| `benchmarks/data/cnn.csv` | 324 | 8 (id, dataset, split, group, size, clean, noise, right, blur, up, occlusion) | ✅ |
| `benchmarks/data/fresh_fits.csv` | 288 | Multiple (model, params, val_*, test_*, val_n, test_n) | ✅ |
| `benchmarks/data/naswot_reference.csv` | 81 | Reference for NASWOT reproduction | ✅ |

### 2.2 Data Validation
- All accuracy values in [0, 1] range ✅
- No missing values in primary columns ✅
- Parameter counts are positive integers ✅
- Group/family identifiers consistent within datasets ✅
- SHA256SUMS verification passes for all distributed files ✅

---

## 3. Code Correctness Verification

### 3.1 Unit Tests (`python -m unittest discover -s tests -v`)
All 8 test methods pass:
1. `test_tight_completion` - Upper bound tightness for all completions
2. `test_optimizer_vs_all_permutations` - DP optimizer matches exhaustive permutation search (m=2..5)
3. `test_all_binary_panels` - Full enumeration of 3×2 binary panels, all methods recover exact frontier
4. `test_random_search_enumeration` - Random full search uniform sampling property
5. `test_oracle_contract` - Oracle prevents duplicate queries, validates accuracy bounds
6. `test_cap_ties` - Winners function handles tied parameter caps correctly
7. `test_no_transfer_guarantee` - Counterexample confirms no out-of-distribution guarantee
8. `test_draw` - Draw function produces distinct families, sorted by size
9. `test_cost_accounting` - Cost accounting with weighted conditions

### 3.2 Independent Audit (`scripts/audit.py`)
The audit script performs:
- **Trace reconstruction**: 390 trace blocks independently verified against raw data
- **Cell-level verification**: Each queried cell matches the input panel exactly
- **Pruning invariant**: Pruned rows' upper bound ≤ incumbent at prune point
- **Frontier equivalence**: Independent direct computation matches sweep results
- **Timm online count**: Independent scalar loop recomputes 1,766 cells exactly

**Result:** PASS - 16,000 primary/ablation rows, 390 trace blocks independently reconstructed. Full timm online queries: 1,766.

---

## 4. Experimental Results Verification

### 4.1 Primary Results (`results/raw/whole.csv`)

| Dataset | n | m | Full Cells | Online Cells | Floor (Oracle) | Exact Recovery |
|---------|---|---|------------|--------------|----------------|----------------|
| timm | 1,555 | 5 | 7,775 | **1,766** | 1,703 | ✅ True |
| timm (k=2) | 1,555 | 5 | 7,775 | 3,089 | 3,072 | ✅ True |
| fresh_digits (split 81, k=1) | 48 | 6 | 288 | 111 | 103 | ✅ True |
| fresh_digits (split 82, k=1) | 48 | 6 | 288 | 98 | 98 | ✅ True |
| fresh_digits (split 83, k=1) | 48 | 6 | 288 | 95 | 93 | ✅ True |
| digits/fashion/usps (CNN) | 36 | 6 | 216 | 61-120 | 61-112 | ✅ True |

### 4.2 Key Claims Verification

| Claim | Reported Value | Verified Value | Status |
|-------|----------------|----------------|--------|
| Timm configurations | 1,555 | 1,555 (wc -l timm.csv = 1556) | ✅ |
| Total candidate-condition evaluations (exhaustive) | 7,775 | 1,555 × 5 = 7,775 | ✅ |
| Online evaluations used (k=1) | 1,766 | 1,766 (whole.csv + audit.py) | ✅ |
| Oracle (hindsight) evaluations | 1,703 | 1,703 (whole.csv + evaluate.hindsight) | ✅ |
| Reduction vs exhaustive | 77.3% | (7775-1766)/7775 = 77.27% | ✅ |
| Exact frontier recovery | 100% | All `exact=True` in whole.csv | ✅ |
| Marginal conformal coverage | 89.3% | conformal.csv mean | ⚠️ See Phase 4 |
| Exact archive recovery (conformal) | 30% | conformal.csv mean | ⚠️ See Phase 4 |

---

## 5. Reproducibility Status

### 5.1 Environment
- Python 3.12 (specified in README)
- Dependencies pinned in requirements.txt (numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, scikit-learn 1.8.0, matplotlib 3.10.8)
- Deterministic seeds used throughout (OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1, MKL_NUM_THREADS=1)

### 5.2 Reproduction Commands
```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
make test           # Unit tests
make reproduce      # Full reproduction (smoke, pilot, main, supplement, timing, audit)
make paper          # Regenerate manuscript (requires XeLaTeX)
```

### 5.3 Deterministic Outputs
- Primary count columns are deterministic in pinned environment
- Policy timing and controller/wall times vary (documented)
- `sha256sum -c SHA256SUMS` verifies distribution integrity

---

## 6. Known Issues and Blockers (from PROJECT_STATUS.md)

| Workstream | Status | Blocker |
|------------|--------|---------|
| Official NAS-Bench-201 robustness replication | BLOCKED | Source archive endpoints unavailable |
| GitHub delivery | BLOCKED | Automatic approval review rejected repository creation |
| Global priority claim | NEEDS REVIEW | Multiple classical equivalents documented in literature |

---

## 7. Audit Conclusion

**Overall Status:** ✅ **PASSED** - Core claims verified, code correct, data intact, reproduction functional.

**Critical Findings:** None. The independent code-path audit (scripts/audit.py) confirms:
- All 16,000 experimental rows are internally consistent
- 390 trace blocks match raw data cell-for-cell
- Pruning logic is sound (bound ≤ incumbent at every prune)
- Online method uses exactly 1,766 evaluations on timm (k=1)
- Exact frontier recovery achieved in all panels

**Open Items Requiring Attention (Phases 1-14):**
1. Formal mathematical foundation documentation (Phase 1)
2. Scalable multi-condition evaluation beyond m=5 (Phase 3)
3. Simultaneous conformal prediction guarantees (Phase 4)
4. External benchmark validation on NAS-Bench-201 (Phase 5 - BLOCKED)
5. Multi-resource frontier extension (Phase 6)
6. Statistical validation enhancement (Phase 7)
7. Software engineering hardening (Phase 8)
8. Publication package finalization (Phase 9)
9. Reproducibility audit hardening (Phase 10)
10. Final scientific review (Phase 11)

---

**Next Action:** Proceed to Phase 1 - Formal Mathematical Foundation documentation.