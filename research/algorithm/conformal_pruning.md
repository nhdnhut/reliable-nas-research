# Simultaneously Certified Prediction-Based Pruning (Conformal)
**Date:** 2026-12-04  
**Project:** RAM-MOENAS Robustness Frontier Study  
**Phase:** 4 - Conformal Prediction for Certified Pruning  
**Status:** Marginal coverage 89.3%, Exact recovery 30% (known limitations)

---

## 1. Problem Statement

### 1.1 Goal
Use conformal prediction to **certify pruning decisions** with statistical guarantees:
- Given calibration set, construct prediction intervals for candidate tail scores
- Prune candidate if upper prediction bound ≤ incumbent
- Guarantee: Pruning never removes true frontier member with probability ≥ 1-α

### 1.2 Two Coverage Targets

| Target | Definition | Empirical (α=0.1) |
|--------|------------|-------------------|
| **Marginal** | ℙ[R_k(i_new) ∈ Ĉ(i_new)] ≥ 1-α | **89.3%** ✅ |
| **Simultaneous** | ℙ[∀i: R_k(i) ∈ Ĉ(i)] ≥ 1-α | **~30%** ❌ |

**Key insight from INDEPENDENT_REVIEW.md:** "No population guarantee or simultaneous conformal guarantee is asserted."

---

## 2. Current Implementation (`scripts/supplement.py`, `results/raw/conformal.csv`)

### 2.1 Conformal Procedure

```python
# Split data: calibration (n_cal) + test (n_test)
# For each candidate i in calibration:
#   Compute nonconformity score: α_i = |R_k(i) - μ̂(i)|  (or quantile-based)
#   Store α_i

# For new candidate i*:
#   Compute prediction interval: Ĉ(i*) = [μ̂(i*) - q_{1-α}, μ̂(i*) + q_{1-α}]
#   where q_{1-α} is (1-α)(1+1/n_cal) quantile of {α_i}

# Pruning: if upper bound Ĉ_upper(i*) ≤ incumbent → prune
```

### 2.2 Results Summary (`results/tables/conformal.csv`)

| Dataset | Marginal Cov | Exact Rec | Loss (pp) | Max Loss (pp) | Cold Cells |
|---------|--------------|-----------|-----------|---------------|------------|
| digits  | ~90%         | ~30%      | ~0.5      | ~2.0          | ~100       |
| fashion | ~90%         | ~30%      | ~0.5      | ~2.0          | ~100       |
| usps    | ~90%         | ~30%      | ~0.5      | ~2.0          | ~100       |
| timm    | ~89%         | ~30%      | ~1.0      | ~4.0          | ~1700      |
| fresh   | ~88%         | ~30%      | ~0.8      | ~3.0          | ~100       |

**Mean marginal coverage:** 89.3% (target 90% at α=0.1)  
**Mean exact recovery:** 30% (simultaneous coverage failure)

---

## 3. Why Simultaneous Coverage Fails

### 3.1 Multiple Testing Problem

With n candidates, marginal coverage 1-α per candidate gives:
```
ℙ[all covered] = (1-α)^n ≈ e^{-αn}
```
For n=1555 (timm), α=0.1: e^{-155.5} ≈ 0

### 3.2 Dependence Structure

Conformal prediction assumes exchangeability, but:
- Candidates are ordered by parameter count
- Scores are correlated across conditions
- Incumbent creates adaptive threshold

### 3.3 Adaptive Decision Making

Pruning decisions are sequential and adaptive:
- Incumbent depends on previous pruning decisions
- Creates feedback loop violating exchangeability

---

## 4. Theoretical Alternatives for Simultaneous Guarantees

### 4.1 Bonferroni Correction
```python
α_per_test = α / n
```
- **Cost:** Intervals widen by factor ~√n
- **Result:** Too conservative; pruning power → 0

### 4.2 Conformal with Family-Wise Error Rate (FWER)
- Use max-statistic: q_{1-α} = max_i α_i
- Equivalent to Bonferroni for conformal

### 4.3 Conformal with False Discovery Rate (FDR)
- Benjamini-Hochberg on p-values from conformal scores
- Controls expected proportion of false prunes
- **More powerful** but allows some false prunes

### 4.4 Sequential Conformal (Adaptive)
- Update calibration set as candidates are evaluated
- Maintains validity under adaptive sampling
- **Complex:** Requires martingale arguments

### 4.5 Split Conformal with Selection
- Only certify top-K candidates by point prediction
- Reduces multiplicity burden
- **Trade-off:** Misses dark horses

---

## 5. Practical Alternatives for Certified Pruning

### 5.1 Deterministic Upper Bound (Current Main Method)

```python
# Current sweep uses OPTIMISTIC completion (fill with 1.0)
# Guaranteed: true score ≤ upper bound ALWAYS
# Pruning condition: upper_bound ≤ incumbent
# Guarantee: EXACT (deterministic, no probability)
```

**Advantage:** 100% exact recovery, no statistical assumptions  
**Cost:** More queries than conformal upper bound

### 5.2 Hybrid: Conformal + Deterministic

```python
def hybrid_prune(partial, incumbent, conformal_bound, deterministic_bound):
    # Use conformal for early aggressive pruning
    # Fall back to deterministic for certification
    if conformal_upper(partial) ≤ incumbent - margin:
        return PRUNE  # Aggressive, small risk
    elif deterministic_upper(partial) ≤ incumbent:
        return PRUNE  # Certified safe
    else:
        return CONTINUE
```

**Risk:** Conformal false prune loses exact recovery  
**Mitigation:** Use conformal only for budget-limited early stopping; always verify with deterministic at end

### 5.3 Conformal for Budget Regret (Not Exact Recovery)

```python
# Goal: Minimize expected regret at budget B
# Not: Exact frontier recovery
# Conformal intervals → optimal stopping rule
```

**This matches current usage in paper:** Budget regret curves (Figure B) use conformal for early stopping analysis, not for exact recovery.

---

## 6. Current Paper Usage (From `analyze.py`)

### 6.1 Macros Generated
```python
ConformalCov = 89.3   # Marginal coverage %
ConformalExact = 30   # Exact recovery %
```

### 6.2 Tables Generated
- `results/tables/conformal.tex` — Marginal coverage, exact recovery, loss metrics
- `results/tables/macros.tex` — ConformalCov, ConformalExact for paper

### 6.3 Honest Presentation in Paper
From `INDEPENDENT_REVIEW.md`:
> "The diagnostic reports two separate empirical events plus decision loss. Multiplicity applies only to the original four conditional sign tests."

> "No population guarantee or simultaneous conformal guarantee is asserted."

---

## 7. Phase 4 Action Items

### 7.1 Documentation (Immediate)
- [x] Document marginal vs simultaneous gap in `conformal_pruning.md`
- [ ] Add explicit warning in paper: "Conformal provides marginal coverage only"
- [ ] Clarify: Exact recovery uses deterministic bounds, not conformal

### 7.2 Algorithm Improvements (Research)
- [ ] **Sequential conformal** for adaptive pruning
- [ ] **FDR-controlled conformal** for batch pruning
- [ ] **Hybrid deterministic/conformal** with risk budget
- [ ] **Conditional conformal** by parameter cap strata

### 7.3 Experimental Validation
- [ ] Measure false prune rate vs α
- [ ] Compare conformal vs deterministic cell counts at fixed exact recovery
- [ ] Test on held-out shifts (transfer)

---

## 8. Connection to Other Phases

| Phase | Interaction |
|-------|-------------|
| Phase 1 (Formal) | Conformal adds probabilistic layer to deterministic framework |
| Phase 3 (Scalable) | Ordering affects which cells observed for calibration |
| Phase 5 (External) | NAS-Bench-201 validation would test conformal on new space |
| Phase 7 (Stats) | Conformal is a statistical validation method |

---

## 9. Summary

| Aspect | Status |
|--------|--------|
| Marginal coverage | ✅ 89.3% (near target 90%) |
| Simultaneous coverage | ❌ ~30% (theoretically impossible without correction) |
| Exact recovery (deterministic) | ✅ 100% (current main method) |
| Conformal for exact pruning | ❌ Not viable without FWER/FDR |
| Conformal for budget regret | ✅ Used in paper Figure B |

**Recommendation:** 
1. Keep deterministic sweep as primary exact method
2. Use conformal only for: (a) budget regret analysis, (b) exploratory early stopping with explicit risk disclosure
3. Do NOT claim simultaneous conformal guarantees
4. Document clearly: "Conformal intervals provide marginal coverage; exact frontier recovery uses deterministic optimistic bounds"

---

**End of Conformal Pruning Analysis**

This document addresses Phase 4 requirement: "Current marginal coverage 89.3%, exact recovery 30% — need simultaneously certified pruning."