# Multi-Resource Robustness Frontier
**Date:** 2026-12-04  
**Project:** RAM-MOENAS Robustness Frontier Study  
**Phase:** 6 - Multi-Resource Frontier (Parameters, FLOPs, Latency, Memory, Energy)

---

## 1. Motivation

Current framework optimizes for **single resource**: parameter count.
Real deployment requires **Pareto frontier** across multiple resources:

| Resource | Symbol | Unit | Typical Constraint |
|----------|--------|------|-------------------|
| Parameters | P | Millions | Model size / storage |
| FLOPs | F | GMACs | Compute budget |
| Latency | L | ms | Real-time deadline |
| Memory | M | MB | Device RAM / VRAM |
| Energy | E | mJ | Battery / thermal |

---

## 2. Problem Formalization

### 2.1 Multi-Resource Cap

Candidate i has resource vector:
```
r(i) = [P_i, F_i, L_i, M_i, E_i] ∈ ℝ^5_{≥0}
```

**Scalarized cap:** For weight vector λ ∈ Δ⁴ (simplex):
```
λ^⊤ r(i) ≤ κ
```

**Pareto cap:** Candidate i feasible iff ∄ j: r(j) ≤ r(i) elementwise with strict inequality.

### 2.2 Multi-Resource Frontier

For tail size k, the **Pareto frontier** is the set of non-dominated (r, R_k) pairs:
```
Pareto = {(r(i), R_k(i)) : ¬∃j s.t. r(j) ≤ r(i) ∧ R_k(j) ≥ R_k(i) with strict}
```

**Visualization:** 5D resource space + 1D robustness → 6D Pareto surface.

---

## 3. Screening with Multi-Resource Caps

### 3.1 Scalarized Screening (Easy Extension)

For fixed λ, reduce to 1D:
```
κ_i = λ^⊤ r(i)
```
Sort by κ_i, run existing sweep. **Exact for that λ.**

**Limitation:** Must re-run for each λ. No single run gives full Pareto.

### 3.2 Pareto Screening (Hard)

**Challenge:** Incumbent is now a **set** of non-dominated points.

**Upper bound for candidate i:**
```
U_i(S) = max_{completion} R_k(completion)
```
But completion must also consider resource constraints.

**Pareto incumbent maintenance:**
```python
class ParetoIncumbent:
    def __init__(self):
        self.frontier = []  # List of (r, score) non-dominated
    
    def update(self, r_new, score_new):
        # Remove dominated points
        self.frontier = [(r, s) for r, s in self.frontier 
                         if not (r <= r_new and s >= score_new)]
        # Add if not dominated
        if not any(r <= r_new and s >= score_new for r, s in self.frontier):
            self.frontier.append((r_new, score_new))
    
    def can_prune(self, r_partial, upper_score):
        # Can this candidate improve frontier?
        return not any(r <= r_partial and s >= upper_score 
                       for r, s in self.frontier)
```

### 3.3 Resource-Aware Upper Bound

Current upper bound ignores resources. New bound:
```
U_i^resource(S) = max_{completion} R_k(completion)
                 s.t. r(completion) ≤ r_cap
```
But resources are fixed per candidate (not per condition). So:
- If r(i) > r_cap: candidate infeasible → prune immediately
- If r(i) ≤ r_cap: standard upper bound applies

**Key insight:** Resource check is **independent of condition queries**. Can filter candidates BEFORE any evaluation.

---

## 4. Algorithmic Extensions

### 4.1 Pre-Filtering by Resources

```python
def multi_resource_sweep(oracle, resources, caps, k, method):
    # resources: (n, d) matrix
    # caps: list of cap vectors or scalarization weights
    
    # Pre-filter: remove candidates exceeding ALL caps
    feasible_mask = np.any(resources <= caps[None, :], axis=1)
    candidates = np.where(feasible_mask)[0]
    
    # Sort by scalarized resource (or Pareto order)
    # ... rest same as sweep ...
```

### 4.2 Pareto Sweep

```python
def pareto_sweep(oracle, resources, k, method):
    # Sort by one resource (e.g., params) as primary
    order = np.lexsort((stable_ids, resources[:, 0]))
    
    pareto = ParetoIncumbent()
    
    for i in order:
        # Check if candidate could improve Pareto frontier
        r_i = resources[i]
        if pareto.dominated_by(r_i, upper_bound=-1):  # Always dominated
            continue  # Skip entirely
        
        # Standard sweep with Pareto pruning
        for j in condition_order:
            val = oracle.reveal(i, j)
            # ... update bounds ...
            
            # Check against Pareto frontier
            if pareto.can_prune(r_i, current_upper):
                break
        
        if fully_evaluated:
            pareto.update(r_i, true_score)
    
    return pareto.frontier
```

### 4.3 Condition Ordering with Resources

Resources affect **which candidates are evaluated**, not condition ordering directly. But:

**Cost-aware ordering:** If conditions have different costs w_j AND candidates have different resource profiles, could prioritize conditions that prune expensive candidates first.

```python
# Weight conditions by "candidate cost they protect"
# If candidate i has high resource cost, prioritize its pruning conditions
```

---

## 5. Data Requirements

### 5.1 Current Data (Single Resource)

| Panel | Parameters Available | FLOPs | Latency | Memory | Energy |
|-------|---------------------|-------|---------|--------|--------|
| CNN | ✅ | ❌ | ❌ | ❌ | ❌ |
| timm | ✅ (params only) | ❌ | ❌ | ❌ | ❌ |
| Fresh MLP | ✅ | ❌ | ❌ | ❌ | ❌ |

### 5.2 Required for Multi-Resource

| Resource | Source | Effort |
|----------|--------|--------|
| Parameters | Already have | — |
| FLOPs | `fvcore` / `thop` / manual | Low (static analysis) |
| Latency | `time_inference.py` on target hardware | Medium (hardware-dependent) |
| Memory | Profiler (peak VRAM/RAM) | Medium |
| Energy | Power meter / RAPL / estimated | High |

### 5.3 timm-Specific
timm models have reported FLOPs in some configs. Could extract:
```python
# From timm model cards or compute via fvcore
from fvcore.nn import FlopCountAnalysis
flops = FlopCountAnalysis(model, dummy_input).total()
```

---

## 6. Complexity Analysis

### 6.1 Scalarized (Per λ)
- Same as single-resource: O(n m) queries
- Need R runs for R λ values
- Total: O(R n m)

### 6.2 Pareto (Single Run)
- Maintain Pareto set of size P
- Pruning check: O(P) per query
- P typically small (10-100 for 5D)
- Total: O(n m P) ≈ O(n m) with small constant

### 6.3 Condition Ordering
- DP: O(m 2^m) unchanged
- Greedy/Online: O(m²) unchanged

---

## 7. Visualization

### 7.1 2D Slices
Fix 3 resources, plot 2D Pareto:
```
Latency vs Robustness (fixed Params, FLOPs, Memory)
```

### 7.2 Parallel Coordinates
5D resources + 1D robustness → parallel coordinates plot

### 7.3 Interactive (Future)
Web-based Pareto explorer with resource sliders.

---

## 8. Implementation Roadmap

### 8.1 Phase 6a: Data Collection
- [ ] Add FLOPs to timm panel (via fvcore)
- [ ] Add latency measurements (extend `time_inference.py`)
- [ ] Add memory profiling
- [ ] Create multi-resource Panel class

### 8.2 Phase 6b: Scalarized Sweep
- [ ] Add `weights` parameter to sweep for λ
- [ ] Support multiple λ in single run
- [ ] Generate scalarized frontier plots

### 8.3 Phase 6c: Pareto Sweep
- [ ] Implement `ParetoIncumbent` class
- [ ] Add Pareto pruning to sweep
- [ ] Test on timm with (Params, FLOPs) 2D

### 8.4 Phase 6d: Visualization & Analysis
- [ ] Pareto frontier plotting
- [ ] Budget allocation across resources
- [ ] Paper figures for multi-resource

---

## 9. Connection to Other Phases

| Phase | Interaction |
|-------|-------------|
| Phase 1 (Formal) | Extend definitions to vector resources |
| Phase 3 (Scalable) | Pareto check O(P) per query; still fine for m>5 |
| Phase 4 (Conformal) | Conformal intervals on multi-resource predictions |
| Phase 5 (External) | NAS-Bench-201 has latency/FLOPs data |
| Phase 7 (Stats) | Multi-objective statistical tests |
| Phase 8 (Software) | CLI for multi-resource queries |

---

## 10. Summary

| Aspect | Single-Resource (Current) | Multi-Resource (Phase 6) |
|--------|---------------------------|-------------------------|
| Cap | Scalar κ | Vector κ or Pareto |
| Incumbent | Scalar | Set (Pareto frontier) |
| Pruning | U_i ≤ I | ∃ frontier point dominating (r_i, U_i) |
| Complexity | O(n m) | O(n m P) |
| Output | Curve F(κ) | Surface F(r) |
| Data | params only | params, FLOPs, latency, memory, energy |

**Key insight:** Pre-filtering by resources can **reduce** n significantly before sweep. Pareto incumbent adds small overhead. Main work is **data collection**.

---

**End of Multi-Resource Analysis**

This document addresses Phase 6 requirement: "Multi-resource frontier (parameters, FLOPs, latency, memory, energy)".