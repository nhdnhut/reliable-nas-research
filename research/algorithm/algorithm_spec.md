# Algorithm Specification
**Date:** 2026-12-04  
**Project:** RAM-MOENAS Robustness Frontier Study  
**Source:** `src/reliable_nas/search.py`, `src/reliable_nas/panel.py`, `src/reliable_nas/evaluate.py`, `research/theory/proofs.md`

---

## 1. Overview

The algorithm solves: **Given a fixed table of candidate × condition scores, find the exact parameter-size robustness frontier using as few cell queries as possible.**

### 1.1 Core Components

```
┌─────────────────────────────────────────────────────────────┐
│                    SWEEP ALGORITHM                          │
├─────────────────────────────────────────────────────────────┤
│  1. Panel Loading (panel.py)                                │
│     - Load benchmark data (timm, CNN, fresh MLP)            │
│     - Convert accuracies to integer ticks (×10⁶)            │
│     - Draw anchor/candidate splits with family separation   │
├─────────────────────────────────────────────────────────────┤
│  2. Oracle Interface (search.py:Oracle)                     │
│     - Wraps score matrix                                    │
│     - Tracks queried cells (prevents duplicate queries)     │
│     - Returns exact integer tick values                     │
├─────────────────────────────────────────────────────────────┤
│  3. Condition Ordering (search.py:Order)                    │
│     - Fixed / Random / Online hardest-first                 │
│     - Reference-based: Hardest-first, Greedy, DP-optimal    │
├─────────────────────────────────────────────────────────────┤
│  4. Sweep Execution (search.py:sweep)                       │
│     - Iterate candidates sorted by (params, stable_id)      │
│     - Query conditions in chosen order                      │
│     - Compute optimistic upper bound after each query       │
│     - Prune if bound ≤ incumbent                            │
│     - Update incumbent on full evaluation                   │
├─────────────────────────────────────────────────────────────┤
│  5. Evaluation & Scoring (evaluate.py)                      │
│     - Replay events against ground truth                    │
│     - Compute certified archive vs exhaustive frontier      │
│     - Budget regret curves, transfer analysis, conformal    │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Panel Loading (`panel.py`)

### 2.1 Data Structures

```python
@dataclass
class Panel:
    dataset: str           # 'digits', 'fashion', 'usps', 'timm', 'fresh_digits'
    split: int             # Split index
    ids: np.ndarray        # Candidate identifiers (N,)
    families: np.ndarray   # Architecture family/group (N,)
    sizes: np.ndarray      # Parameter counts (N,)
    names: list[str]       # Condition names (m,)
    scores: np.ndarray     # Integer ticks (N, m) in [0, SCALE]
    test: np.ndarray | None    # Held-out test conditions (fresh_digits)
    novel: np.ndarray | None   # Novel transform conditions (fresh_digits)
```

### 2.2 Tick Conversion

```python
SCALE = 1_000_000

def ticks(x):
    a = np.asarray(x, dtype=float)
    assert np.isfinite(a).all() and np.all((a >= 0) & (a <= 1))
    return np.rint(a * SCALE).astype(np.int64)
```

- Ensures exact integer arithmetic
- Avoids floating-point non-determinism
- 1 tick = 1 ppm (part per million) accuracy

### 2.3 Panel Sources

| Dataset | Source | Candidates | Conditions | Notes |
|---------|--------|------------|------------|-------|
| CNN (digits/fashion/usps) | `cnn.csv` | 36 per split × 4 splits | 6 | Controlled Conv-ReLU-Pool-Affine |
| timm | `timm.csv` | 1,555 | 5 | ImageNet + 4 shifts |
| fresh_digits | `fresh_fits.csv` | 48 per split × 3 splits | 6 val + 2 test | MLP on scikit-learn digits |

### 2.4 Draw Function (Anchor/Candidate Split)

```python
def draw(panel: Panel, seed: int, h: int, n: int) -> (anchors, candidates):
    # 1. Shuffle all indices
    # 2. Select unique families (one per backbone) → equal chance per backbone
    # 3. Shuffle unique families again
    # 4. First h = anchors (reference history)
    # 5. Next n = candidates, sorted by (size, id)
```

**Purpose:** Family separation prevents data leakage between history and candidates.

---

## 3. Oracle (`search.py:Oracle`)

```python
class Oracle:
    def __init__(self, matrix: np.ndarray):
        self.__data = matrix          # Hidden ground truth
        self.shape = matrix.shape
        self.used = set()             # Tracked queries
    
    def reveal(self, i: int, j: int) -> int:
        if (i, j) in self.used:
            raise ValueError('Repeated cell query')
        self.used.add((i, j))
        return int(self.__data[i, j])
```

**Contract:**
- Each cell `(i,j)` can be queried at most once
- Returns exact integer tick from pre-computed matrix
- Used set enables exact replay verification

---

## 4. Upper Bound Computation

```python
def tail_sum(values: list[int], k: int) -> int:
    return int(sum(sorted(values)[:k]))

def upper(partial: list[int], m: int, k: int) -> int:
    """Optimistic completion: fill unobserved with SCALE (100%)"""
    return tail_sum(list(partial) + [SCALE] * (m - len(partial)), k)
```

**Properties:**
- Monotone: Adding observations can only decrease upper bound
- Tight: For any partial observation, there exists a completion achieving the bound (fill rest with 1.0)
- Exact at full observation: `upper(full_row, m, k) == tail_sum(full_row, k)`

---

## 5. Condition Ordering (`search.py:Order`)

### 5.1 Hardest-First (Reference)

```python
self.hard = tuple(sorted(range(m), key=lambda j: (history[:,j].mean(), j)))
```
Sorts conditions by mean accuracy on reference rows (ascending = hardest first).

### 5.2 Greedy Approximation

```python
def plan(self, threshold, method='greedy'):
    alive = (bounds > threshold).sum(axis=1)  # survivors per prefix
    mask = 0
    while mask != full:
        unused = [j for j in self.hard if not mask & (1<<j)]
        j = max(unused, key=lambda j: (alive[mask] - alive[mask|1<<j]) / w[j])
        plan.append(j)
        mask |= 1<<j
```
Maximizes marginal survivor reduction per unit cost at each step.

### 5.3 Dynamic Programming (Optimal Fixed Order)

```python
def plan(self, threshold, method='dp'):
    cost = [0] * (full + 1)
    pick = [-1] * (full + 1)
    for mask in range(full - 1, -1, -1):
        branches = [(int(alive[mask]) * int(w[j]) + cost[mask | 1<<j], i, j)
                    for i, j in enumerate(self.hard) if not mask & (1<<j)]
        cost[mask], _, pick[mask] = min(branches)
    # Reconstruct
    mask = 0
    while mask != full:
        j = pick[mask]
        plan.append(j)
        mask |= 1<<j
```

**State:** Bitmask of tested conditions (2^m states)  
**Transition:** Choose next condition j, pay `w[j] * alive[mask]`, recurse  
**Optimality:** Backward induction proves minimum expected cost over reference population

### 5.4 Complexity

| Method | Time | Space | Max Feasible m |
|--------|------|-------|----------------|
| Fixed/Random/Hard/Online | O(m log m) | O(m) | Unlimited |
| Greedy | O(m²) | O(m) | ~1000 |
| DP | O(m 2^m) | O(2^m) | **m ≤ 5** (32 states) |

---

## 6. Sweep Execution (`search.py:sweep`)

### 6.1 Main Loop

```python
def sweep(oracle, history, k, method, seed, weights):
    n, m = oracle.shape
    rng = np.random.default_rng(seed)
    ordering = Order(history, k, weights)
    plans = {}  # Cache plans per incumbent
    incumbent = -1
    complete_history = []
    
    for i in range(n):  # Candidates sorted by (size, id)
        # Determine condition order
        if method == 'random_order':
            plan = rng.permutation(m)
        elif method in ('fixed', 'full'):
            plan = range(m)
        elif method == 'online':
            plan = np.argsort(np.mean(complete_history, axis=0)) if complete_history else range(m)
        else:  # dp, greedy, hard
            if incumbent not in plans:
                plans[incumbent] = ordering.plan(incumbent, method)
            plan = plans[incumbent]
        
        observed = {}
        for col in plan:
            j = int(col)
            observed[j] = oracle.reveal(i, j)
            complete = len(observed) == m
            bound = upper(observed.values(), m, k)
            pruned = not complete and method != 'full' and bound <= incumbent
            
            yield Event(i, j, observed[j], complete, pruned)
            
            if complete:
                incumbent = max(incumbent, bound)
                if method == 'online':
                    complete_history.append([observed[t] for t in range(m)])
            if complete or pruned:
                break
```

### 6.2 Event Stream

```python
@dataclass(frozen=True)
class Event:
    row: int          # Candidate index
    col: int          # Condition index
    value: int        # Revealed tick value
    complete: bool    # Row fully evaluated
    pruned: bool      # Row pruned by screening
```

Enables exact replay and audit.

### 6.3 Baseline Methods (`alternate`)

1. **`random_full`**: Random permutation of rows, full evaluation
2. **`area`**: Optimistic gain scheduling across caps (not used in main results)

---

## 7. Evaluation and Scoring (`evaluate.py`)

### 7.1 Winner Determination

```python
def winners(scores: np.ndarray, sizes: np.ndarray) -> np.ndarray:
    """Best feasible row at each distinct cap, or -1 if none."""
    best = -1
    out = []
    for i, s in enumerate(sizes):
        if scores[i] >= 0 and (best < 0 or scores[i] > scores[best]):
            best = i
        if i+1 == len(sizes) or sizes[i+1] != s:
            out.append(best)
    return np.array(out)
```

### 7.2 Objective

```python
def objective(matrix: np.ndarray, k: int) -> np.ndarray:
    return np.sort(matrix, axis=1)[:, :k].sum(axis=1)
```

### 7.3 Score Events (Replay Verification)

```python
def score_events(events, truth, sizes, k, weights, anchor_charge):
    archive = np.full(n, -1)
    partial = [[] for _ in range(n)]
    oracle = objective(truth, k)
    optimum = oracle[winners(oracle, sizes)]
    
    for e in events:
        cost = weights[e.col]
        # ... budget snapshots ...
        partial[e.row].append(e.value)
        if e.complete:
            archive[e.row] = tail_sum(partial[e.row], k)
    
    w = winners(archive, sizes)
    exact = np.all(w >= 0) and np.array_equal(archive[w], optimum)
    if not exact:
        raise AssertionError('Archive differs from exhaustive envelope')
    
    return dict(cold_cost=spent, online_cost=spent-anchor_charge,
                full_cost=unit, full_rows=complete, exact=exact,
                regret_10=..., regret_25=..., regret_50=..., regret_75=..., width_25=...)
```

**Key invariant:** `exact=True` for all main experiments — the sweep recovers the exact frontier.

### 7.4 Hindsight Bound

```python
def hindsight(matrix, k):
    """Best possible condition order per row (infeasible oracle)."""
    count = 0
    inc = -1
    for row in matrix:
        s = np.sort(row)
        for j in range(1, m+1):
            count += 1
            if upper(s[:j], m, k) <= inc:
                break
        inc = max(inc, int(s[:k].sum()))
    return count
```

### 7.5 Transfer Analysis

```python
def transfer(matrix, sizes, k):
    """Leave-one-condition-out: train on m-1, test on held-out."""
    for j in range(m):
        train = np.delete(matrix, j, axis=1)
        w_train = winners(objective(train, k), sizes)
        w_oracle = winners(matrix[:, j], sizes)
        yield j, float((matrix[w_oracle, j] - matrix[w_train, j]).mean() * 100 / SCALE)
```

### 7.6 Population Audit (Fresh Digits Only)

```python
def audit_population(panel, ids, k):
    """Evaluate selected candidates on held-out test/novel conditions."""
    val = objective(panel.scores[ids], k)
    w = winners(val, panel.sizes[ids])
    for label, mat in [('same', panel.test[ids]), ('novel', panel.novel[ids])]:
        q = objective(mat, k)
        result[label] = float(np.mean(q[winners(q, sizes)] - q[w]) * 100 / (k * SCALE))
    return result
```

---

## 8. Experimental Protocol (`scripts/run.py`)

### 8.1 Stages

| Stage | Seeds | Candidates | Anchors (h) | Purpose |
|-------|-------|------------|-------------|---------|
| smoke | 1 (7000) | digits: 8 | 2 | Quick sanity check |
| pilot | 3 (8000-8002) | per config | 2,4,8,max | Debug & calibrate |
| main | 40 (protocol.json) | per config | 2,4,8,max | Primary results |

### 8.2 Configuration (`benchmarks/configurations/protocol.json`)

```json
{
  "seeds": 10,
  "seed_offset": 42000,
  "candidates": {"digits": 36, "fashion": 36, "usps": 36, "timm": 1555, "fresh_digits": 48},
  "anchors": 8
}
```

### 8.3 Methods Tested

- **Primary:** `full`, `fixed`, `random_order`, `online`, `hard`, `greedy`, `dp`, `random_full`, `area`
- **Weighted (timm only):** `hard`, `greedy`, `dp`, `online`, `full` with nominal costs [20,4,20,3,12]

---

## 9. Pseudocode Summary

### Algorithm: Robustness Frontier Sweep

```
Input:  Score matrix S ∈ [0,1]^(n×m), sizes p ∈ ℕ^n, tail size k, method, weights w
Output: Frontier F(κ) for all κ ∈ unique(p), evaluation events

1. Sort candidates by (p[i], stable_id[i]) → indices σ
2. incumbent ← -∞
3. For each i in σ:
4.     If method ∈ {dp, greedy, hard}:
5.         π ← Order(history, k, w).plan(incumbent, method)
6.     Else if method == online:
7.         π ← argsort(mean(completed_rows)) or range(m)
8.     Else:
9.         π ← fixed/random permutation
10.    observed ← {}
11.    For j in π:
12.        observed[j] ← S[i, j]          // Oracle query
13.        bound ← UpperBound(observed, m, k)
14.        If bound ≤ incumbent and |observed| < m:
15.            Yield pruned event; break
16.        If |observed| == m:
17.            score ← TailSum(observed, k)
18.            incumbent ← max(incumbent, score)
19.            Yield complete event; break
20. Return recorded scores at each cap boundary
```

---

## 10. Correctness Invariants

| Invariant | Where Enforced | Test |
|-----------|----------------|------|
| Upper bound ≥ true tail score | `upper()` | `test_tight_completion` |
| Pruning only when bound ≤ incumbent | `sweep()` line 14 | `test_all_binary_panels` |
| Incumbent = max true score of completed smaller rows | `sweep()` line 18 | `test_all_binary_panels` |
| DP minimizes reference cost at threshold | `Order.plan('dp')` | `test_optimizer_vs_all_permutations` |
| No duplicate oracle queries | `Oracle.reveal()` | `test_oracle_contract` |
| Exact frontier recovery | `score_events()` assertion | All main experiments |

---

**End of Algorithm Specification**