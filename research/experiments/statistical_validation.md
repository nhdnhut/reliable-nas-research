# Experimental Design and Statistical Validation
**Date:** 2026-12-04  
**Project:** RAM-MOENAS Robustness Frontier Study  
**Phase:** 7 - Experimental Design and Statistical Validation

---

## 1. Current Experimental Design

### 1.1 Design Overview

| Factor | Levels | Type |
|--------|--------|------|
| Dataset | digits, fashion, usps, timm, fresh_digits | Between-panel |
| Split | 0 (timm), 1-4 (CNN), 81-83 (fresh) | Between-panel |
| Tail size k | 1, 2 | Within-panel |
| Method | full, fixed, random_order, online, hard, greedy, dp, random_full, area | Within-panel |
| Anchors h | 2, 4, 8, max | Within-panel |
| Weighted | False, True (timm only) | Within-panel |
| Seed | 10 per dataset (main) | Random effect |

**Total main runs:** 5 datasets × 10 seeds × 2 k × 9 methods × 4 h ≈ 3,600 (plus weighted) = ~4,000 per stage × 4 stages = 16,000 rows

### 1.2 Protocol (`benchmarks/configurations/protocol.json`)

```json
{
  "seeds": 10,
  "seed_offset": 42000,
  "candidates": {"digits": 36, "fashion": 36, "usps": 36, "timm": 1555, "fresh_digits": 48},
  "anchors": 8
}
```

### 1.3 Stages

| Stage | Seeds | Purpose |
|-------|-------|---------|
| smoke | 1 (7000) | Sanity check, digits only |
| pilot | 3 (8000-8002) | Debug, calibrate, all panels |
| main | 40 (42000-42039) | Primary results, 10 seeds × 4 datasets |
| supplement | — | Conformal, evolutionary, nested anchors, timing |

---

## 2. Statistical Analysis (Current)

### 2.1 Primary Comparison: DP vs Hard (Reference-Based Ordering)

From `scripts/analyze.py`:

```python
# Paired differences across 40 seeds
delta = cost_dp - cost_hard  # Per seed, per dataset

# Bootstrap CI (10,000 resamples)
boot = rng.choice(delta, size=(10000, len(delta)), replace=True).mean(axis=1)
lo, hi = np.quantile(boot, [.025, .975])

# Sign test
pos = sum(delta > 1e-9)
neg = sum(delta < -1e-9)
pv = binomtest(pos, pos+neg).pvalue

# Holm adjustment on 4 datasets (digits, fashion, usps, timm)
ci = sorted_by_pvalue[:4]
p_holm = min(1, max.accumulate(p_sign * (4, 3, 2, 1)))
```

### 2.2 Results Summary (`primary_statistics.csv`)

| Dataset | Mean Δ | 95% CI | Wins (hard better) | Ties | Losses (dp better) | p_sign | p_holm |
|---------|--------|--------|--------------------|------|-------------------|--------|--------|
| digits | -0.03 | [-0.26, 0.18] | 12 | 17 | 11 | 1.000 | 1.000 |
| fashion | -0.32 | [-0.57, -0.04] | 17 | 21 | 2 | 0.0007 | **0.0022** |
| usps | -0.08 | [-0.17, -0.02] | 4 | 36 | 0 | 0.125 | 0.250 |
| timm | -4.10 | [-5.88, -2.55] | 29 | 10 | 1 | <1e-7 | **<1e-6** |
| fresh_digits | +0.27 | [-0.04, 0.59] | 3 | 21 | 16 | 0.0044 | — |

**Interpretation:** Hard (hardest-first reference) generally matches or beats DP (optimal reference ordering), especially on timm where DP's history cost exceeds benefit.

### 2.3 Multiple Testing Correction

- **4 primary datasets** (digits, fashion, usps, timm) → Holm-Bonferroni
- **fresh_digits** treated separately (different experimental structure)
- **Conditional sign tests** only on original 4 (per INDEPENDENT_REVIEW.md)

---

## 3. Required Statistical Enhancements

### 3.1 Effect Sizes and Practical Significance

| Metric | Current | Needed |
|--------|---------|--------|
| Mean difference | ✅ | — |
| CI | ✅ | — |
| **Standardized effect (Cohen's d)** | ❌ | Add |
| **Practical significance threshold** | ❌ | Define (e.g., 5% cell reduction) |
| **Equivalence testing** | ❌ | For "no difference" claims |

### 3.2 Mixed-Effects Models

Current: Paired t-test / sign test per dataset  
**Better:** Linear mixed model:
```
cost ~ method + k + (1|seed) + (1|dataset)
```
Accounts for:
- Seed-level correlation
- Dataset heterogeneity
- Unbalanced designs (if any)

### 3.3 Power Analysis

```python
# Post-hoc power for observed effects
# For timm: effect = -4.1 cells, sd = 5.43, n = 40
# Power ≈ 0.99 at α=0.05 (large effect)
# For digits: effect = -0.03, sd = 0.72, n = 40
# Power ≈ 0.06 (negligible effect)
```

**Needed:** A priori power analysis for future experiments.

### 3.4 Reproducibility Metrics

| Metric | Current | Target |
|--------|---------|--------|
| Deterministic columns match | ✅ | 100% |
| Non-deterministic variance | Policy time only | < 5% CV |
| Cross-machine replication | ❌ | Required |

---

## 4. Experimental Design Improvements

### 4.1 Factorial Design

Current: Not fully crossed (weighted only on timm, h varies by stage)  
**Proposed:** Full factorial for core comparison:
- Methods: {online, hard, dp, fixed, random_order} ×
- Datasets: {digits, fashion, usps, timm} ×
- k: {1, 2} ×
- h: {0, 2, 4, 8, max} ×
- Seeds: 30+ (for adequate power)

### 4.2 Nested Factors

- **Anchor selection** nested within seed (draw function)
- **Candidate selection** nested within anchor set
- **Condition ordering** nested within method

### 4.3 Randomization

- Seeds randomized across runs
- Anchor/candidate draws use independent RNG streams
- Method order randomized within seed (not currently done)

---

## 5. Validation Experiments

### 5.1 Independent Replication

**Required for publication:**
- [ ] Different machine (CI/CD)
- [ ] Different Python version (3.11, 3.12)
- [ ] Different BLAS (OpenBLAS, MKL, BLIS)
- [ ] Different OS (Linux, macOS)

### 5.2 Sensitivity Analysis

From `scripts/anchor_sensitivity.py` and `results/tables/sensitivity.csv`:
- Vary h ∈ {2, 4, 8, 16, max}
- Vary k ∈ {1, 2}
- Vary weighted ∈ {False, True}

**Results:** Online stable across h; reference methods improve with h but pay history cost.

### 5.3 Ablation Studies

| Ablation | Purpose | Status |
|----------|---------|--------|
| No screening (full) | Upper bound | ✅ |
| Fixed order | Baseline ordering | ✅ |
| Random order | Random baseline | ✅ |
| Online vs reference | History value | ✅ |
| Hard vs greedy vs dp | Reference ordering quality | ✅ |
| Weighted costs | Realistic costs | ✅ (timm) |
| Conformal | Probabilistic pruning | ✅ |
| Evolutionary | Baseline search | ✅ |
| Nested anchors | History stability | ✅ |

---

## 6. Reporting Standards

### 6.1 Per EXPERIMENTS Checklist

- [x] Random seeds documented
- [x] Number of repetitions stated
- [x] Hardware specified (CPU only)
- [x] Software versions pinned
- [x] Data splits documented
- [x] Preprocessing documented
- [ ] **Compute time reported** (wall-clock)
- [ ] **Carbon footprint estimated** (optional)

### 6.2 Statistical Reporting

Per result table:
- [x] Point estimate
- [x] 95% CI
- [x] p-value (adjusted)
- [x] Effect direction
- [ ] **Effect size (standardized)**
- [ ] **Sample size per group**

---

## 7. Phase 7 Action Items

### 7.1 Immediate (Documentation)
- [x] Document current design in this file
- [ ] Add effect sizes to `analyze.py` output
- [ ] Add mixed-effects model option
- [ ] Add power analysis to protocol

### 7.2 Short-term (Code)
- [ ] Implement `statsmodels` mixed-effects for primary comparison
- [ ] Add cross-validation for conformal calibration
- [ ] Implement equivalence testing for "no difference" claims

### 7.3 Experimental (If Resources Allow)
- [ ] Run 30 seeds instead of 10
- [ ] Add second independent replication (different machine)
- [ ] Test on held-out model families (not just conditions)

---

## 8. Connection to Other Phases

| Phase | Statistical Dependency |
|-------|------------------------|
| Phase 1 | Formal definitions of estimands |
| Phase 3 | Scalable methods need same validation |
| Phase 4 | Conformal coverage is statistical claim |
| Phase 5 | External validation needs same rigor |
| Phase 6 | Multi-resource needs multi-objective stats |
| Phase 8 | CI must run statistical tests |
| Phase 9 | Paper tables must match analysis output |

---

## 9. Summary

| Component | Status | Gap |
|-----------|--------|-----|
| Design documentation | ✅ | — |
| Randomization | ✅ | Method order not randomized |
| Replication (seeds) | ✅ 10 per dataset | 30 recommended |
| Independent replication | ❌ | Required for publication |
| Primary analysis | ✅ Paired + bootstrap + Holm | Mixed-effects needed |
| Effect sizes | ❌ | Add Cohen's d |
| Power analysis | ❌ | Add post-hoc + a priori |
| Sensitivity | ✅ | Comprehensive |
| Ablations | ✅ | Comprehensive |
| Reporting | ✅ Tables + macros | Effect sizes missing |

---

**End of Statistical Validation Documentation**

This document addresses Phase 7 requirement: "Experimental design and statistical validation".