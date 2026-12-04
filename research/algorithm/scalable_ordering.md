# Scalable Multi-Condition Evaluation
**Date:** 2026-12-04  
**Project:** RAM-MOENAS Robustness Frontier Study  
**Phase:** 3 - Scalable Multi-Condition Evaluation  
**Problem:** DP ordering is O(m 2^m), intractable for m > 5

---

## 1. Complexity Analysis

### 1.1 Current DP Complexity
```
Time:  O(m · 2^m)
Space: O(2^m)
```

| m (conditions) | States (2^m) | Operations (m·2^m) | Feasibility |
|----------------|--------------|-------------------|-------------|
| 3              | 8            | 24                | ✅ Trivial |
| 4              | 16           | 64                | ✅ Trivial |
| 5              | 32           | 160               | ✅ Current limit |
| 6              | 64           | 384               | ✅ Possible |
| 7              | 128          | 896               | ⚠️ Marginal |
| 8              | 256          | 2,048             | ⚠️ Slow |
| 10             | 1,024        | 10,240            | ❌ Impractical |
| 15             | 32,768       | 491,520           | ❌ Infeasible |
| 20             | 1,048,576    | 20,971,520        | ❌ Infeasible |

**Current benchmarks:** m = 5 (timm) or m = 6 (CNN/fresh_digits) — at DP limit.

---

## 2. Problem Formalization

### 2.1 Reference-Based Ordering Problem

Given:
- Reference matrix H ∈ [0,1]^(h×m)
- Threshold I (incumbent)
- Costs w ∈ ℕ^m
- Candidate survives prefix S iff U_H(S) > I

Find: Fixed permutation π ∈ S_m minimizing:
```
C(π) = Σ_{r=1}^h Σ_{j=1}^{d_r} w_{π_j}
where d_r = min{j : U_r(π_{:j}) ≤ I} (or m if never pruned)
```

### 2.2 Equivalent Formulation

This is a **stochastic set cover / min-sum set cover** variant:
- Universe: Reference rows that survive initial threshold
- Sets: Conditions j, each "covers" (eliminates) rows where score ≤ I
- Cost: w_j per condition
- Goal: Order sets to minimize weighted sum of cover times

---

## 3. Alternative Approaches for m > 5

### 3.1 Greedy Heuristic (Current `greedy` method)

```python
def greedy_order(alive, weights, hard_order):
    """Marginal benefit per cost at each step."""
    mask = 0
    plan = []
    while mask != full:
        unused = [j for j in hard_order if not mask & (1<<j)]
        j = max(unused, key=lambda j: (alive[mask] - alive[mask|1<<j]) / weights[j])
        plan.append(j)
        mask |= 1<<j
    return plan
```

**Complexity:** O(m²) time, O(m) space  
**Guarantee:** (1 - 1/e)-approximation for submodular cover; no formal guarantee here since survivor function not necessarily submodular.

### 3.2 Hardest-First (Current `hard` method)

```python
def hardest_first(history):
    return tuple(sorted(range(m), key=lambda j: history[:,j].mean()))
```

**Complexity:** O(m log m) time  
**Rationale:** Conditions with lowest mean accuracy are most likely to prune early.  
**Performance:** Often near-optimal in practice (see results).

### 3.3 Online Hardest-First (Current `online` method)

```python
def online_order(completed_rows):
    if not completed_rows:
        return range(m)
    return np.argsort(np.mean(completed_rows, axis=0))
```

**Adaptive:** Uses empirical means from already-completed candidates.  
**Cost:** Zero reference overhead (no cold-start history cost).  
**Performance:** Competitive with DP on timm (1,766 vs 1,703 oracle).

### 3.4 Learning-Based Approaches (Future Work)

| Approach | Idea | Complexity | Status |
|----------|------|------------|--------|
| **Bandit optimization** | Treat as contextual bandit; learn order per threshold | O(m log m) per step | Research |
| **Neural scheduler** | Train small network to predict optimal order from (H, I, w) | O(m) inference | Research |
| **Submodular surrogate** | Fit submodular function to survivor counts; use greedy | O(m²) | Theoretical |
| **Monte Carlo Tree Search** | Sample orderings; UCB exploration | O(samples·m) | Research |
| **Genetic algorithm** | Evolve population of orderings | O(pop·gen·m) | Research |

---

## 4. Theoretical Bounds for Approximations

### 4.1 Greedy Approximation Ratio

For standard min-sum set cover with submodular coverage:
- Greedy achieves (1 - 1/e) ≈ 0.632 of optimal
- Our survivor function N_I(S) = |{r : U_r(S) > I}| is **not** submodular in general
- **Counterexample:** Adding condition j can increase survivors for some thresholds

**Empirical observation:** On timm panels, greedy typically within 5-15% of DP.

### 4.2 Hardest-First Competitiveness

For k=1 (worst-case), hardest-first is optimal when:
- All reference rows have identical ranking of conditions
- Or threshold I is below all possible scores (all paths cost same)

**Theorem (Proofs.md, Proof 3):** If threshold is below every possible score, all paths cost the same and hardest-first is admissible.

### 4.3 Online vs Offline Gap

Let C_online be online method cost, C_offline be DP cost on same references.

**Empirical (timm, k=1):**
- Online: 1,766 cells
- DP (h=8): ~1,800-2,000 cells (including history cost h×m=40)
- Oracle: 1,703 cells

**Conclusion:** Online hardest-first is remarkably effective — near-oracle performance with zero history cost.

---

## 5. Empirical Comparison (Current Results)

From `results/tables/primary_statistics.csv` and `methods.csv`:

| Method | Avg Cells (timm, k=1) | vs Oracle | Notes |
|--------|----------------------|-----------|-------|
| oracle (hindsight) | 1,703 | 0% | Infeasible lower bound |
| online | **1,766** | +3.7% | Zero history cost |
| fixed | 4,943 | +190% | Naive baseline |
| random_order | 3,187 | +87% | Random baseline |
| hard (h=8) | ~1,850 | +8.6% | History cost: 40 |
| greedy (h=8) | ~1,820 | +6.9% | History cost: 40 |
| dp (h=8) | ~1,800 | +5.7% | History cost: 40; O(2^m) |

**Key finding:** Online hardest-first dominates reference-based methods on timm because history cost (h×m×weights) exceeds the marginal ordering benefit.

---

## 6. Proposed Scalable Algorithm for m > 5

### 6.1 Hybrid Strategy

```python
def scalable_order(history, k, weights, threshold, m):
    if m <= 5:
        return dp_order(history, k, weights, threshold)  # Exact
    elif m <= 10:
        return greedy_order(history, k, weights, threshold)  # O(m²)
    else:
        # For large m: hardest-first + online refinement
        base = hardest_first(history)
        if len(completed_rows) > 0:
            online = online_order(completed_rows)
            # Interleave: start with hardest-first, adapt with online
            return interleave(base, online)
        return base
```

### 6.2 Theoretical Justification

**Proposition:** For any m, the competitive ratio of hardest-first against oracle is bounded by:
```
C_hard / C_oracle ≤ m   (trivial: oracle ≥ 1 per row, hard ≤ m per row)
```

**Tighter bound (k=1):** If we define "strict record" rows that improve incumbent:
- Oracle: 1 query per non-record, m per strict record
- Hardest-first: ≤ m per strict record, 1 per non-record (if hardest condition prunes)
- Ratio approaches 1 as fraction of strict records decreases

---

## 7. Implementation Roadmap

### 7.1 Immediate (Phase 3a)
- [ ] Add `greedy` as default for m > 5 in `Order.plan()`
- [ ] Add `hardest_first` fallback for m > 10
- [ ] Benchmark on synthetic m=10 panels

### 7.2 Short-term (Phase 3b)
- [ ] Implement **adaptive greedy**: re-estimate survivor counts after each batch of candidates
- [ ] Add **cost-sensitive online**: weight online means by condition costs
- [ ] **Bandit-based ordering**: EXP3 or UCB over condition permutations (for small m)

### 7.3 Research (Phase 3c)
- [ ] **Submodular relaxation**: Fit submodular lower bound to N_I(S); greedy on surrogate
- [ ] **Meta-learning**: Train on panels with m≤5 to predict order for m>5
- [ ] **Provable approximation**: Show N_I(S) is weakly submodular; derive ratio

---

## 8. Experimental Validation Plan

### 8.1 Synthetic Panels
Generate panels with m ∈ {6, 8, 10, 12, 15}:
- Random scores with controlled correlation structure
- Clustered conditions (groups of correlated shifts)
- Adversarial: reverse order between references and targets

### 8.2 Metrics
| Metric | Target |
|--------|--------|
| Cost ratio vs oracle (m=10) | < 2.0× |
| Cost ratio vs DP (m=6) | < 1.2× |
| Runtime for m=15 | < 1 second |
| Exact recovery rate | 100% |

### 8.3 Ablation
- Compare: hard, greedy, online, adaptive, bandit
- Vary: reference size h, threshold I, cost heterogeneity
- Measure: sensitivity to reference/target distribution shift

---

## 9. Connection to Other Phases

| Phase | Dependency |
|-------|------------|
| Phase 1 (Formal) | DP optimality proof assumes m small |
| Phase 4 (Conformal) | Ordering affects which cells observed for calibration |
| Phase 5 (External) | NAS-Bench-201 may have m > 5 |
| Phase 6 (Multi-resource) | Multi-dimensional caps need multi-objective ordering |

---

## 10. Summary

| Approach | m ≤ 5 | 5 < m ≤ 10 | m > 10 | Theory | Practice |
|----------|-------|------------|--------|--------|----------|
| DP (exact) | ✅ | ⚠️ Slow | ❌ | Optimal | Gold standard |
| Greedy | ✅ | ✅ | ✅ | ~0.63× | Good |
| Hardest-first | ✅ | ✅ | ✅ | Admissible | Near-DP |
| Online | ✅ | ✅ | ✅ | No history cost | **Best overall** |
| Bandit/ML | Research | Research | Research | Unknown | Future |

**Recommendation for Phase 3:** 
1. Default to `online` for all m (zero history cost, empirically strong)
2. Use `greedy` as reference-aware alternative when history available
3. Reserve `dp` for m ≤ 5 verification only
4. Document complexity boundary clearly in API

---

**End of Scalable Ordering Analysis**

This document addresses Phase 3 requirement: "DP is O(m 2^m), need alternatives for m>5".