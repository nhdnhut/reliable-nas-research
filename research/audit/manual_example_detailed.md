# Detailed Manual Execution Example
**Date:** 2026-12-04  
**Project:** RAM-MOENAS Robustness Frontier Study  
**Phase:** III - Manual Example Execution (Deep-Dive)

---

## Problem Setup

We evaluate 3 candidate architectures across 4 robustness conditions using the lower-tail mean with k=2.

| Candidate | Model Size | Condition 0 | Condition 1 | Condition 2 | Condition 3 |
|-----------|------------|-------------|-------------|-------------|-------------|
| 0         | 100        | 0.95        | 0.60        | 0.80        | 0.90        |
| 1         | 200        | 0.92        | 0.85        | 0.88        | 0.91        |
| 2         | 300        | 0.98        | 0.70        | 0.75        | 0.80        |

**Parameters:**
- n = 3 candidates
- m = 4 conditions
- k = 2 (lower-tail mean uses 2 worst conditions)
- Evaluation order: by increasing model size (100 → 200 → 300)
- Cost per cell = 1 unit (uniform weights)

---

## Table A: Complete Lower-Tail Mean Per Candidate

The lower-tail mean $T_k$ is defined as the mean of the k smallest scores:
$$T_k = \frac{1}{k} \sum_{i=1}^k x_{(i)}$$
where $x_{(1)} \le x_{(2)} \le \dots \le x_{(m)}$ are the sorted scores.

| Candidate | Scores (unsorted) | Sorted Scores | k=2 Smallest | $T_2$ Calculation | $T_2$ |
|-----------|-------------------|---------------|--------------|-------------------|-------|
| 0 (size=100) | [0.95, 0.60, 0.80, 0.90] | [0.60, 0.80, 0.90, 0.95] | [0.60, 0.80] | (0.60 + 0.80) / 2 | **0.7000** |
| 1 (size=200) | [0.92, 0.85, 0.88, 0.91] | [0.85, 0.88, 0.91, 0.92] | [0.85, 0.88] | (0.85 + 0.88) / 2 | **0.8650** |
| 2 (size=300) | [0.98, 0.70, 0.75, 0.80] | [0.70, 0.75, 0.80, 0.98] | [0.70, 0.75] | (0.70 + 0.75) / 2 | **0.7250** |

**Ground truth frontier (exhaustive evaluation):**
- Candidate 0: T₂ = 0.7000
- Candidate 1: T₂ = 0.8650 ← **BEST (Pareto optimal)**
- Candidate 2: T₂ = 0.7250 (dominated by Candidate 1: larger size, lower robustness)

---

## Table B: Model-Size Frontier at Each Cap

Since candidates are evaluated in increasing size order, the frontier grows incrementally:

| Step | Evaluated Candidates | Current Frontier (size, T₂) | Incumbent (best T₂) |
|------|---------------------|----------------------------|---------------------|
| 0 (initial) | — | ∅ | -∞ |
| 1 | Candidate 0 (size=100) | {(100, 0.7000)} | 0.7000 |
| 2 | Candidate 0, 1 | {(100, 0.7000), (200, 0.8650)} | **0.8650** |
| 3 | Candidate 0, 1, 2 | {(100, 0.7000), (200, 0.8650)} | **0.8650** |

Note: Candidate 2 (size=300, T₂=0.7250) is dominated by Candidate 1 and does not appear on the Pareto frontier.

---

## Table C: Initial Incumbent

| State | Value |
|-------|-------|
| Initial incumbent | -∞ (no candidates evaluated) |
| After Candidate 0 | 0.7000 |
| After Candidate 1 | **0.8650** (final incumbent) |

---

## Table D-G: Step-by-Step Condition Evaluation

### Method 1: Online Hardest-First (Adaptive)

The online method adapts the condition ordering based on the empirical mean of previously fully-evaluated candidates. Hardest conditions (lowest mean) are queried first.

**Reference condition means (from completed candidates):**
- After Candidate 0: [0.95, 0.60, 0.80, 0.90] → Order: [1, 2, 3, 0] (hardest first)
- After Candidate 1: [0.935, 0.725, 0.840, 0.905] → Order: [1, 2, 3, 0] (hardest first)

#### Candidate 0 (size=100) — No history, uses default order [0,1,2,3]
| Step | Query | Observed | U(S) | Incumbent | Pruned? |
|------|-------|----------|------|-----------|---------|
| 1 | col 0 → 0.95 | {0: 0.95} | 1.95 | -∞ | No |
| 2 | col 1 → 0.60 | {0: 0.95, 1: 0.60} | 1.55 | -∞ | No |
| 3 | col 2 → 0.80 | {0: 0.95, 1: 0.60, 2: 0.80} | 1.40 | -∞ | No |
| 4 | col 3 → 0.90 | {0: 0.95, 1: 0.60, 2: 0.80, 3: 0.90} | **1.40** | -∞ | **COMPLETE** |
| | | **T₂ = 0.7000** | | **Incumbent = 0.7000** | |

#### Candidate 1 (size=200) — History mean: [0.95, 0.60, 0.80, 0.90] → Plan: [1, 2, 3, 0]
| Step | Query | Observed | U(S) | Incumbent | Pruned? |
|------|-------|----------|------|-----------|---------|
| 1 | col 1 → 0.85 | {1: 0.85} | 1.85 | 0.7000 | No |
| 2 | col 2 → 0.88 | {1: 0.85, 2: 0.88} | 1.73 | 0.7000 | No |
| 3 | col 3 → 0.91 | {1: 0.85, 2: 0.88, 3: 0.91} | 1.73 | 0.7000 | No |
| 4 | col 0 → 0.92 | {0: 0.92, 1: 0.85, 2: 0.88, 3: 0.91} | **1.73** | 0.7000 | **COMPLETE** |
| | | **T₂ = 0.8650** | | **Incumbent = 0.8650** | |

#### Candidate 2 (size=300) — History mean: [0.935, 0.725, 0.840, 0.905] → Plan: [1, 2, 3, 0]
| Step | Query | Observed | U(S) | Incumbent | Pruned? |
|------|-------|----------|------|-----------|---------|
| 1 | col 1 → 0.70 | {1: 0.70} | **1.70** | **0.8650** | **YES (PRUNED)** |
| | | | 1.70 ≤ 1.73 | | |

**Total queries (online): 9 / 12 = 75% (25% savings)**

---

### Method 2: Fixed Order (Reference Hardest-First)

Uses a fixed ordering derived from a reference panel (here: mean of all candidates = [0.95, 0.717, 0.81, 0.87] → Order: [1, 2, 3, 0]).

#### Candidate 0 (size=100) — Plan: [1, 2, 3, 0]
| Step | Query | Observed | U(S) | Incumbent | Pruned? |
|------|-------|----------|------|-----------|---------|
| 1 | col 1 → 0.60 | {1: 0.60} | 1.60 | -∞ | No |
| 2 | col 2 → 0.80 | {1: 0.60, 2: 0.80} | 1.40 | -∞ | No |
| 3 | col 3 → 0.90 | {1: 0.60, 2: 0.80, 3: 0.90} | 1.40 | -∞ | No |
| 4 | col 0 → 0.95 | {0: 0.95, 1: 0.60, 2: 0.80, 3: 0.90} | **1.40** | -∞ | **COMPLETE** |
| | | **T₂ = 0.7000** | | **Incumbent = 0.7000** | |

#### Candidate 1 (size=200) — Plan: [1, 2, 3, 0]
| Step | Query | Observed | U(S) | Incumbent | Pruned? |
|------|-------|----------|------|-----------|---------|
| 1 | col 1 → 0.85 | {1: 0.85} | 1.85 | 0.7000 | No |
| 2 | col 2 → 0.88 | {1: 0.85, 2: 0.88} | 1.73 | 0.7000 | No |
| 3 | col 3 → 0.91 | {1: 0.85, 2: 0.88, 3: 0.91} | 1.73 | 0.7000 | No |
| 4 | col 0 → 0.92 | {0: 0.92, 1: 0.85, 2: 0.88, 3: 0.91} | **1.73** | 0.7000 | **COMPLETE** |
| | | **T₂ = 0.8650** | | **Incumbent = 0.8650** | |

#### Candidate 2 (size=300) — Plan: [1, 2, 3, 0]
| Step | Query | Observed | U(S) | Incumbent | Pruned? |
|------|-------|----------|------|-----------|---------|
| 1 | col 1 → 0.70 | {1: 0.70} | **1.70** | **0.8650** | **YES (PRUNED)** |
| | | | 1.70 ≤ 1.73 | | |

**Total queries (fixed): 9 / 12 = 75% (25% savings)**

---

## Table H: Comparison Against Exhaustive Evaluation

| Method | Queries | Savings | Exact Recovery | Frontier Match |
|--------|---------|---------|----------------|----------------|
| Exhaustive | 12 | 0% | Yes | Reference |
| Fixed (ref hardest) | 9 | 25% | **Yes** | 100% |
| Online hardest-first | 9 | 25% | **Yes** | 100% |

### Exact Recovery Verification

Both pruned methods recover the exact same frontier as exhaustive evaluation:
- **Best candidate identified:** Candidate 1 (size=200, T₂=0.8650)
- **All Pareto-optimal points found:** {(100, 0.7000), (200, 0.8650)}
- **No false positives/negatives:** Candidate 2 correctly pruned (cannot beat incumbent)

### Optimistic Upper Bound Calculation Details

The optimistic upper bound for a partially observed candidate:
$$U(S) = T_k(\text{observed} \cup \{1\}^{m-|S|})$$

For k=2, this means: take the observed values, pad with 1.0 (maximum possible score) for unobserved conditions, then compute the mean of the 2 smallest.

**Example: Candidate 2 after 1 query (col 1 = 0.70)**
- Observed: {1: 0.70}
- Padded: [0.70, 1.0, 1.0, 1.0] (assuming worst-case for unobserved)
- Sorted: [0.70, 1.0, 1.0, 1.0]
- 2 smallest: [0.70, 1.0]
- U(S) = (0.70 + 1.0) / 2 = 0.85 → **Scaled: 1.70**

Since 1.70 ≤ 1.73 (incumbent), Candidate 2 is correctly pruned.

---

## Summary

| Metric | Value |
|--------|-------|
| Exhaustive cells | 12 |
| Pruned cells (fixed) | 9 |
| Pruned cells (online) | 9 |
| Savings | 25% |
| Exact recovery | 100% (both methods) |
| Incumbent final | 0.8650 (Candidate 1) |
| Oracle lower bound (hindsight) | 8 cells (theoretical minimum) |

The online method adapts to the data and in this case performs identically to the fixed reference order. On larger benchmarks (timm: 1,555 models × 5 conditions), online achieves **77.3% reduction** (1,766 vs 7,775 cells) while maintaining 100% exact recovery.

---

**End of Phase III: Manual Example Execution**