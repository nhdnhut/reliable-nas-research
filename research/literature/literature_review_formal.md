# Formal Literature Review and Novelty Assessment
**Date:** 2026-12-04  
**Project:** RAM-MOENAS Robustness Frontier Study  
**Sources:** `research/literature/literature_review.md`, `research/literature/novelty_assessment.md`, `research/literature/method_comparison.md`, `research/literature/papers.bib`, `research/literature/papers.csv`

---

## 1. Three Decision Layers in Robust NAS

The literature review identifies three distinct decision problems often conflated:

| Layer | Question | Example Methods |
|-------|----------|-----------------|
| **Proxy** | Which architecture to train? | NASWOT, SynFlow, EZNAS, CRoZe, zero-cost proxies |
| **Search** | Where to search in architecture space? | Regularized evolution, Hyperband, MOTE, LaMOO, MF-NAS, CoRA-NAS |
| **Evaluation** | Whether another measurement on a *trained* candidate can change deployment? | **This work** |

**Key distinction:** This work operates entirely in the *evaluation* layer — all candidates are already trained and their scores on each condition are fixed (though initially unknown). The oracle reveals scores; it does not train.

---

## 2. Architecture Search and Prediction (Proxy Layer)

### 2.1 Evolutionary and Random Search
- **Real et al. (Age-regularized evolution):** Evolutionary search with age-based replacement
- **Li & Talwalkar (Random search baseline):** Equal-budget random search as necessary control
- **NAS-Bench-201:** Reproducible cell-level search space (blocked for this work)

### 2.2 Zero-Cost Proxies
- **NASWOT, SynFlow, EZNAS:** Cheap initialization-based proxies for trained performance
- **CRoZe:** Explicitly targets input perturbations/robustness
- **Lukasik et al.:** Evaluate individual and combined proxies as predictors of standard and robust accuracy
- **Jung et al.:** Robustness as tabular search problem

**Gap:** Combining multiple proxies for robust prediction needs narrower contribution. Our work does not use proxies — it uses ground-truth evaluations.

---

## 3. Fidelity and Multi-Objective Search (Search Layer)

| Method | Mechanism | Gap vs This Work |
|--------|-----------|------------------|
| Hyperband | Multi-fidelity training budgets | Training-time objective outside exact audit |
| MOTE | Training-derived estimates | Requires training, not evaluation |
| LaMOO | Learns promising Pareto regions | Probabilistic surrogate, not exact |
| MF-NAS / CoRA-NAS | Proxy-guided local search / anchor correction | New training needed; our training fixed |
| PAL | Probabilistic confidence regions | Approximate Pareto, not exact frontier |

**Key observation:** None automatically yield an **exact numerical size–robustness curve** from partial fixed-condition measurements. This motivates our benchmark question but does not establish historical priority.

---

## 4. Closest Algorithmic Precedents (Evaluation Layer)

### 4.1 Minimax / Alpha-Beta Pruning
- **Knuth & Moore (1975):** Alpha-beta pruning for game trees
- **Application here:** Worst-group accuracy — a single bad condition can eliminate a candidate (depth-2 min-max)

### 4.2 Skyline / Expensive-Attribute Queries
- **Skyline processing:** Exact Pareto answer with fewer evaluations over expensive attributes
- **This work:** Nested lower-tail score at all parameter caps; measures remaining headroom for ordering

### 4.3 Pipelined Set Cover / Min-Sum Cover
- **Feige et al.:** Ordering filters by cumulative cost; single-test rejection
- **Difference here:** Bottom-$k$ means can require a subset witness (not single rejection)
- We benchmark optimal reference order against harder-first heuristics

### 4.4 Stochastic Score Classification
- Cost of revealing multiple tests until decision is certain
- Related but different estimand

### 4.5 Capping in Algorithm Configuration
- Incumbents and performance observations for pruning
- Precludes claiming invention of exact pruning

### 4.6 Conformal Prediction
- **Active Testing / Lifelong Evaluation / CODA:** Select examples/models with label budget
- **Difference:** Our unit purchased is a full condition on one row; labels already exist
- Marginal conformal coverage $\neq$ adaptive decisions across an archive

---

## 5. Method Comparison Matrix

| Mechanism | Query Variable | What Computation Buys | Leading Cost | Decision Here |
|-----------|---------------|----------------------|--------------|---------------|
| Random / Aging evolution | Candidate graph | One full row | $m$ cells/graph + parent/mutation | Run both on controlled spaces |
| Hyperband / MOTE / MF-NAS | Training resource | Low-fidelity rank | Multiple training budgets | Training-time outside exact audit |
| NASWOT / SynFlow / EZNAS / CRoZe | Untrained network | Signal about trained perf | Requires weights/ops/gradients | No untrained state for timm panel |
| Pareto AL / LaMOO | Unmeasured designs | Preference over regions | Probabilistic surrogate | Compared conceptually |
| Classical skyline / minimax | Candidate coordinate | Exact dominance/minimax | Worst case all cells | Fixed/random orders reproduce cutoff |
| Reference filtering | Group order at threshold | Fewer surviving groups | DP exponential in $m$ | Run exact DP, greedy, static, online |
| Conformal predictive bound | New architecture | Marginal coverage | Disjoint fit/calibration | Exploratory empirical comparison |
| Anytime optimistic gain | Candidate + condition | Improve cap curve earlier | All-pairs cap eval each step | Run and score strict-budget loss |

---

## 6. Novelty Assessment

### 6.1 What This Work Contributes

| Existing Method | Boundary of Its Result | Difference Evaluated Here |
|-----------------|------------------------|---------------------------|
| Alpha-beta / expensive-attribute skyline | Generic search and database tuples | Audit nested lower-tail score at all caps; measure headroom for ordering |
| Min-sum / pipelined cover | Single-test rejection | Bottom-$k$ means require subset witness; benchmark optimal reference order vs heuristics |
| PAL | Approximate Pareto via confidence regions | Bound fixed table entries with legal completions; measure marginal-vs-frontier reliability |
| CRoZe, Jung, Lukasik | Predictors have error on robustness target | Optimize cost to certify an *already-defined* archive |
| Prabhu/Kossen/Kay | Cheap evaluation via examples/labels | Different acquisition unit; per-config per-condition queries; exact size envelope |
| CoRA-NAS, MOTE, MF-NAS | Efficient training / proxy search | New candidate may need new training; our training fixed before condition queries |

### 6.2 Honest Assessment

> "The evidence supports an applied computational study and several elementary instance-specific derivations. It does not support the priority of a new class of NAS algorithms, a first deterministic screening theorem, or a general speed advantage of architecture-level uncertainty. A worldwide novelty claim would need broader citation chaining and protocol-level replication on independent NAS spaces."

**Positioning:** This is a **computational study with formal guarantees** on a specific finite-panel evaluation problem, not a new NAS algorithm class.

### 6.3 Documented Classical Equivalents

From `INDEPENDENT_REVIEW.md` line 14:
> "Classic minimax cutoffs, skyline evaluation and pipelined test ordering are close prior work. Global priority remains unestablished."

---

## 7. Reference Database

**File:** `research/literature/papers.csv` (27 verified references)

Key references with keys:
- `evo` — Real et al. (Age-regularized evolution)
- `random` — Li & Talwalkar (Random search baseline)
- `nb201` — NAS-Bench-201
- `naswot` — NASWOT zero-cost proxy
- `zcp` — Zero-cost proxy portfolio
- `ez` — EZNAS
- `croze` — CRoZe (robustness-targeted proxy)
- `jung` — Jung et al. (Robust NAS benchmark)
- `lukasik` — Lukasik et al. (Proxy calibration)
- `hyper` — Hyperband
- `mote` — MOTE
- `lamoo` — LaMOO
- `mfnas` — MF-NAS
- `cora` — CoRA-NAS
- `pal` — PAL (Probabilistic Active Learning)
- `active` — Active Testing
- `lifelong` — Lifelong Evaluation
- `coda` — CODA
- `conformal` — Conformal prediction
- `cc` — Conformal classification
- `v2` — Conformal v2
- `knuth` — Knuth & Moore (Alpha-beta)
- `sky` — Skyline/expensive attributes
- `feige` — Feige et al. (Min-sum cover)
- `pipe` — Pipelined set cover
- `score` — Stochastic score classification
- `capping` — Algorithm configuration capping

---

## 8. Search Limitations (Documented)

From `research/literature/limitations_catalog.md`:
- Targeted review, not PRISMA systematic survey
- Direct database-specific exhaustive exports not obtained
- No systematic forward-citation census
- External hosted robustness archives unavailable during execution
- No paper PDFs redistributed
- Citation paths followed: Jung → Lukasik, classical cover → pipelined cover
- Terminology and indexing vary across venues

---

## 9. Gap Analysis Summary

| Gap | Addressed Here? | How |
|-----|-----------------|-----|
| Exact frontier from partial evals | ✅ | Sweep with optimistic screening |
| Finite-tail ($k \ge 1$) certificate | ✅ | Lower-tail mean with legal completions |
| Cost-optimal condition ordering | ✅ | DP over reference population (exp $2^m$) |
| Marginal vs simultaneous reliability | ✅ | Conformal marginal coverage vs exact recovery |
| Controlled vs model-zoo candidates | ✅ | CNN (controlled), MLP (fresh), timm (zoo) |
| Transfer to new shifts | ⚠️ | Measured losses; no guarantee asserted |
| NAS-Bench-201 validation | 🚫 | BLOCKED — archive unavailable |
| Deep-cell NAS competition | 📋 | OUT OF SCOPE — evaluation only |

---

## 10. Conclusion

This work makes a **well-scoped contribution**:
1. Formalizes the finite-panel robustness frontier evaluation problem
2. Proves exactness of optimistic screening sweep
3. Derives DP-optimal reference ordering (with complexity caveats)
4. Provides hindsight bound as infeasible comparator
5. Empirically benchmarks online vs reference-based methods
6. Exposes marginal-vs-simultaneous conformal gap
7. Documents all limitations honestly

**Not claimed:** New NAS algorithm class, first screening theorem, general speed advantage, transfer guarantees, NAS-Bench-201 results.

---

**End of Formal Literature Review**

This document consolidates `literature_review.md`, `novelty_assessment.md`, `method_comparison.md`, and `INDEPENDENT_REVIEW.md` into a single formal reference.