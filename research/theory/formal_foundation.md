# Formal Mathematical Foundation
**Date:** 2026-12-04  
**Project:** RAM-MOENAS Robustness Frontier Study  
**Source:** `research/theory/problem_definition.md`, `research/theory/proofs.md`, `src/reliable_nas/`

---

## 1. Problem Definition

### 1.1 Setting

Let:
- $\mathcal{M} = \{M_1, \dots, M_n\}$ be a finite set of **candidates** (fitted models/architectures)
- $\mathcal{C} = \{C_1, \dots, C_m\}$ be a finite set of **conditions** (test distributions/shifts)
- $S: \mathcal{M} \times \mathcal{C} \to [0,1]$ be the **score matrix** where $S_{ij}$ is the empirical accuracy of candidate $M_i$ on condition $C_j$
- $p: \mathcal{M} \to \mathbb{N}_{>0}$ be the **parameter count** function
- $\mathcal{K} = \{p(M_i) : i \in [n]\}$ be the set of **distinct parameter caps**

### 1.2 Objective

For a fixed tail size $k \in \{1, \dots, m\}$, define the **tail score** of candidate $i$:
$$R_k(i) = \frac{1}{k} \sum_{j \in W_k(i)} S_{ij}$$
where $W_k(i) \subseteq [m]$ are the indices of the $k$ smallest entries in row $i$ (ties broken by stable index order).

For a parameter cap $\kappa \in \mathcal{K}$, define the **feasible set**:
$$\mathcal{F}_\kappa = \{i \in [n] : p(M_i) \le \kappa\}$$

The **robustness frontier** at cap $\kappa$ is:
$$F(\kappa) = \max_{i \in \mathcal{F}_\kappa} R_k(i)$$

The **full frontier** is the set of pairs $\{(\kappa, F(\kappa)) : \kappa \in \mathcal{K}\}$.

### 1.3 Cost Model

- Evaluating $S_{ij}$ costs $w_j > 0$ (deterministic, known)
- At cold start, each reference condition is paid once for reference rows
- Total budget $B$ may be less than full evaluation cost $\sum_i \sum_j w_j$
- Partial evaluation yields upper/lower bounds on $F(\kappa)$

### 1.4 Oracle Model

An **oracle** $\mathcal{O}$ answers queries $\mathcal{O}(i,j) = S_{ij}$.
- Each cell can be queried at most once
- Queries are sequential; algorithm adapts based on revealed values
- Oracle does not provide training; $S$ is fixed and pre-computed

---

## 2. Upper Bound and Screening

### 2.1 Partial Observation

After observing a subset $S_i \subseteq [m]$ of conditions for candidate $i$, let $v \in [0,1]^{|S_i|}$ be the observed scores. The **optimistic completion** fills unobserved entries with $1$ (maximum accuracy).

The **upper bound** on tail score:
$$U_i(S_i) = \frac{1}{k} \sum_{j \in \text{top}_k(v \cup \{1\}^{m-|S_i|})} (\text{value})_j$$

Equivalently, in integer ticks with $SCALE = 10^6$:
$$U_i(S_i) = \text{tail\_sum}(\text{observed} \cup \{SCALE\}^{m-|S_i|}, k)$$

### 2.2 Screening Criterion

Let $I_i = \max\{R_k(i') : i' < i, p(M_{i'}) \le p(M_i)\}$ be the **incumbent** — the best true tail score among strictly smaller or equal-size candidates already fully evaluated.

**Screening Rule:** If $U_i(S_i) \le I_i$, candidate $i$ can be **pruned** — it cannot strictly improve the frontier at its cap or any larger cap.

**Correctness:** Since $U_i(S_i)$ is an upper bound on the true $R_k(i)$, if even this bound cannot exceed the incumbent, the true value cannot either.

---

## 3. Sweep Algorithm

### 3.1 Algorithm

```
Input: Oracle O, scores matrix S (hidden), parameter counts p, tail size k, method
Sort candidates by (p(i), stable_id)
incumbent = -∞
for i = 1 to n:
    determine condition order π_i (depends on method)
    observed = {}
    for j in π_i:
        observed[j] = O(i, j)
        if |observed| == m:
            score = tail_sum(observed, k)
            incumbent = max(incumbent, score)
            break
        if U_i(observed) ≤ incumbent:
            break  // prune
return frontier from recorded scores
```

### 3.2 Correctness (Theorem 2)

**Claim:** The sweep recovers the exact frontier $F(\kappa)$ for all $\kappa \in \mathcal{K}$.

**Proof by induction on $i$:**

*Base case ($i=1$):* $I_1 = -\infty$. $U_1(\emptyset) = 1 > -\infty$, so first row is fully evaluated. $I_2 = R_k(1)$.

*Inductive step:* Assume after row $i-1$, $I_i = \max\{R_k(i') : i' < i, p(i') \le p(i)\}$.

For row $i$:
- If $U_i(S_i) \le I_i$ at some prefix, then $R_k(i) \le U_i(S_i) \le I_i$. Row $i$ cannot improve the frontier at its cap or any larger cap (since caps only add candidates, never remove better ones). Pruning is safe.
- If row $i$ is fully evaluated, its true $R_k(i)$ is computed and $I_{i+1} = \max(I_i, R_k(i))$.

At each distinct parameter count boundary, the recorded incumbent equals the true maximum over all feasible rows processed so far. By induction, this holds for all $i$.

At termination, every cap $\kappa$ has its exact $F(\kappa)$ recorded. ∎

---

## 4. Condition Ordering

### 4.1 Methods

1. **Fixed order** (`fixed`): $\pi_i = (1, 2, \dots, m)$ for all $i$
2. **Random order** (`random_order`): $\pi_i \sim \text{Uniform}(S_m)$ independently per row
3. **Online hardest-first** (`online`): $\pi_i = \text{argsort}(\frac{1}{i-1}\sum_{i'<i} S_{i'j})$ — sort by mean of previously completed rows
4. **Reference DP** (`dp`): Optimal fixed order for reference population at threshold $I$
5. **Reference greedy** (`greedy`): Greedy approximation of DP
6. **Reference hardest-first** (`hard`): Sort reference rows by mean score ascending
7. **Full evaluation** (`full`): $\pi_i = (1,\dots,m)$ for all $i$, no pruning

### 4.2 Reference-Based DP (Theorem 3)

Given reference matrix $H \in [0,1]^{h \times m}$, threshold $I$, costs $w \in \mathbb{N}^m$:

For a fixed condition ordering $\pi$, a reference row $r$ **survives** prefix $S \subseteq [m]$ iff $U_r(S) > I$.

The cost of ordering $\pi$ on references:
$$C(\pi) = \sum_{r=1}^h \sum_{j=1}^{d_r} w_{\pi_j}$$
where $d_r = \min\{j : U_r(\pi_{:j}) \le I\}$ (or $m$ if never pruned).

**Dynamic Programming** finds optimal $\pi^*$ minimizing $C(\pi)$:
- State: subset $S \subseteq [m]$ of conditions already tested
- $C(S) = \min_{j \notin S} [w_j \cdot N_I(S) + C(S \cup \{j\})]$
- where $N_I(S)$ = number of reference rows surviving prefix $S$
- Base: $C([m]) = 0$

**Optimality:** By backward induction on $|S|$. Any ordering starts with some $j \notin S$, incurring cost $w_j N_I(S)$ plus optimal continuation.

**Limitation:** DP is optimal for *fixed order* over *reference rows*. An adaptive policy (different order per candidate based on revealed scores) could do better. No out-of-sample cost guarantee.

### 4.3 Complexity

- DP state space: $2^m$ subsets
- Per state: $O(m)$ transitions
- Total: $O(m 2^m)$ time, $O(2^m)$ space
- **Feasible for $m \le 5$** (32 states)
- **Intractable for $m > 10$** (1024+ states)

---

## 5. Hindsight Bound (Theorem 4)

### 5.1 Oracle Ordering

For a specific row $i$ with true scores $s_i \in [0,1]^m$, let $s_{(1)} \le s_{(2)} \le \dots \le s_{(m)}$ be sorted scores.

The **optimal hindsight order** reveals conditions in increasing score order. Let $d_i$ be the minimum prefix length such that the optimistic bound on the prefix $\le$ previous incumbent.

**Hindsight cost:** $\sum_i d_i$

### 5.2 Bound

Any sweep that:
1. Requires fully measured records for incumbents, AND
2. Only prunes against the true previous-prefix maximum

must spend at least $d_i$ queries on row $i$.

**Special case $k=1, m>1$:** For strict records (rows that improve the frontier), $d_i = m$. For non-records, $d_i = 1$.

This is an **infeasible comparator** — it requires knowing true scores in advance.

---

## 6. Counterexamples and Limitations (Theorem 5)

### 6.1 No Transfer Guarantee

Two candidates with known scores $(0.90, 0.80)$ on conditions $\{A,B\}$ may have scores $(0,1)$ on new condition $C$. The ranking reverses completely. A certified optimum on $\{A,B\}$ can lose an entire unit on $C$.

### 6.2 Order Non-Transfer

Reference rows with scores $(0.1, 0.9)$ and target rows with $(0.9, 0.1)$ reverse the useful test order at threshold $0.5$.

### 6.3 Worst Case

Adversarial table: every row is a strict size-prefix record. The sweep evaluates all $nm$ cells.

### 6.4 Termination

Every step reveals one unused cell. Maximum $nm$ queries. Algorithm always terminates.

### 6.5 No Training Guarantee

This is an **evaluation/inference** framework. No claim about finding better architectures through training.

---

## 7. Conformal Prediction Extension

### 7.1 Marginal Coverage

For a new candidate $i^*$, construct a prediction interval for $R_k(i^*)$ using calibration set.

**Marginal coverage:** $\mathbb{P}[R_k(i^*) \in \hat{C}(i^*)] \ge 1 - \alpha$

**Empirical finding:** Marginal coverage $\approx 89.3\%$ at $\alpha=0.1$

### 7.2 Exact Archive Recovery

**Simultaneous coverage:** $\mathbb{P}[\forall i: R_k(i) \in \hat{C}(i)] \ge 1 - \alpha$

**Empirical finding:** Exact recovery rate $\approx 30\%$ — simultaneous guarantee fails.

### 7.3 Loss Metrics

- **Loss (pp):** Mean percentage-point gap between predicted and true frontier
- **Max loss (pp):** Worst-case gap
- **Cold cells:** Number of evaluations used

---

## 8. Multi-Resource Extension (Phase 6 Target)

### 8.1 Generalized Caps

Let $r: \mathcal{M} \to \mathbb{R}^d$ be a resource vector (parameters, FLOPs, latency, memory, energy).

**Pareto frontier:** Set of non-dominated candidates in resource-tail-score space.

### 8.2 Scalarization

For weight vector $\lambda \in \Delta^{d-1}$, scalarized cap: $\lambda^\top r(M_i) \le \kappa$.

**Challenge:** Efficient screening with multi-dimensional caps requires new upper bounds and incumbent tracking.

---

## 9. Formal Statements Summary

| # | Statement | Location | Verified |
|---|-----------|----------|----------|
| 1 | Tight table interval | proofs.md:1 | ✅ (test_tight_completion) |
| 2 | Exact envelope by sweep | proofs.md:2 | ✅ (test_all_binary_panels) |
| 3 | Optimal fixed order (DP) | proofs.md:3 | ✅ (test_optimizer_vs_all_permutations) |
| 4 | Hindsight bound | proofs.md:4 | ✅ (hindsight() matches floor) |
| 5 | Counterexamples & termination | proofs.md:5 | ✅ (test_no_transfer_guarantee) |

---

## 10. Notation Reference

| Symbol | Meaning |
|--------|---------|
| $n$ | Number of candidates |
| $m$ | Number of conditions |
| $k$ | Tail size (1 = worst, $m$ = mean) |
| $S_{ij}$ | Accuracy of candidate $i$ on condition $j$ |
| $R_k(i)$ | Mean of $k$ worst conditions for candidate $i$ |
| $p(i)$ | Parameter count of candidate $i$ |
| $\mathcal{K}$ | Set of distinct parameter caps |
| $F(\kappa)$ | Frontier value at cap $\kappa$ |
| $w_j$ | Cost of evaluating condition $j$ |
| $U_i(S)$ | Optimistic upper bound given observed set $S$ |
| $I_i$ | Incumbent at step $i$ |
| $H$ | Reference matrix ($h \times m$) |
| $N_I(S)$ | Number of references surviving prefix $S$ at threshold $I$ |
| $d_i$ | Hindsight query depth for row $i$ |

---

**End of Formal Foundation Documentation**

This document consolidates the mathematical framework from `research/theory/problem_definition.md` and `research/theory/proofs.md` with implementation details from `src/reliable_nas/`. All theorems have corresponding unit tests in `tests/test_search.py`.