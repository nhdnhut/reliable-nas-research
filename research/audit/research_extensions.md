# Research Extensions with Dimension Table
**Date:** 2026-12-04  
**Project:** RAM-MOENAS Robustness Frontier Study  
**Phase:** VIII - Research Extensions (Deep-Dive)

---

## Overview

This document catalogs research extensions across multiple dimensions, organized as a dimension table for systematic exploration. Each extension is evaluated on impact, feasibility, and connection to existing work.

---

## Dimension Table: Research Extensions

| # | Dimension | Extension | Description | Impact | Feasibility | Timeline | Dependencies |
|---|-----------|-----------|-------------|--------|-------------|----------|--------------|
| **A** | **Theoretical** | | | | | | |
| A1 | Competitive Analysis | Online vs Oracle ratio | Prove competitive ratio for online hardest-first against hindsight oracle | High | Medium | 3-6 months | Phase 1, 4 |
| A2 | Competitive Analysis | Greedy approximation ratio | Analyze submodularity of survivor function N_I(S); derive greedy ratio | High | Medium | 3-6 months | Phase 3 |
| A3 | Competitive Analysis | Hardest-first worst-case | Tight bound on hardest-first vs optimal for k=1, general k | Medium | High | 1-2 months | Phase 1 |
| A4 | Lower Bounds | Information-theoretic | Minimum queries for exact recovery in worst case | High | Medium | 6-12 months | Phase 4 |
| A5 | Lower Bounds | Adaptive vs non-adaptive | Gap between adaptive decision trees and fixed ordering | High | Medium | 6-12 months | Phase 3 |
| A6 | Conformal Theory | Sequential conformal | Valid conformal under adaptive incumbent-based sampling | High | Low | 12+ months | Phase 4 |
| A7 | Conformal Theory | FDR-controlled pruning | Benjamini-Hochberg on conformal scores for batch pruning | Medium | Medium | 6-9 months | Phase 4 |
| A8 | Multi-Objective | Pareto screening theory | Exact recovery guarantees for multi-resource Pareto frontier | High | Medium | 6-12 months | Phase 6 |
| **B** | **Algorithmic** | | | | | | |
| B1 | Scalable Ordering | Bandit-based ordering | EXP3/UCB over condition permutations; learn per-threshold | High | Medium | 6-9 months | Phase 3 |
| B2 | Scalable Ordering | Neural scheduler | Train small net to predict optimal order from (H, I, w) | High | Low | 12+ months | Phase 3 |
| B3 | Scalable Ordering | Adaptive greedy | Re-estimate survivor counts after each batch | Medium | High | 3-6 months | Phase 3 |
| B4 | Scalable Ordering | Submodular surrogate | Fit submodular lower bound to N_I(S); greedy on surrogate | Medium | Medium | 6-9 months | Phase 3, A2 |
| B5 | Hybrid Pruning | Deterministic + Conformal | Conformal for early aggressive pruning; deterministic for certification | High | High | 3-6 months | Phase 4 |
| B6 | Hybrid Pruning | Budget-aware stopping | Optimal stopping rule using conformal intervals at budget B | Medium | Medium | 6-9 months | Phase 4, 7 |
| B7 | Multi-Resource | ParetoIncumbent class | Maintain non-dominated frontier set for vector resources | High | High | 3-6 months | Phase 6 |
| B8 | Multi-Resource | Scalarized multi-λ | Single run with multiple weight vectors λ | Medium | High | 1-2 months | Phase 6 |
| B9 | Early Stopping | Anytime algorithm | Output best-known frontier at any budget; improve with time | High | High | 1-3 months | Phase 1 |
| B10 | Caching | Query memoization | Cache oracle queries across seeds/runs for same panel | Medium | High | 1-2 months | Phase 8 |
| **C** | **Empirical** | | | | | | |
| C1 | NAS-Bench-201 | Robustness replication | Full replication if archive becomes available | High | Blocker | Unknown | Phase 5 |
| C2 | Larger Model Zoos | timm 10K+ models | Scale to full timm model zoo (currently 1,555) | Medium | High | 1-3 months | Phase 8 |
| C3 | Larger Model Zoos | HuggingFace Hub | Evaluate all vision models on HF Hub | Medium | Medium | 6-9 months | Data access |
| C4 | New Conditions | ImageNet-C / CIFAR-10-C | Standard corruption benchmarks as conditions | High | Medium | 3-6 months | Compute |
| C5 | New Conditions | Out-of-distribution | Domain shift (sketch, stylized, adversarial) | High | Medium | 3-6 months | Data |
| C6 | New Conditions | Semantic shifts | Class imbalance, label noise, subpopulation shifts | Medium | Medium | 6-9 months | Data |
| C7 | Training from Scratch | NAS search integration | Use frontier evaluation inside actual NAS search loop | High | Low | 12+ months | Phase 8, B9 |
| C8 | Hardware-Aware | Latency/FLOPs/Memory | Multi-resource frontier on real hardware | High | Medium | 6-9 months | Phase 6, B7 |
| C9 | Energy Profiling | Energy per condition | Measure energy cost of each condition evaluation | Medium | Medium | 6-9 months | Hardware |
| C10 | Transfer Learning | Pre-trained on new tasks | Evaluate robustness transfer to downstream tasks | Medium | Medium | 6-9 months | Phase 5 |
| **D** | **Statistical** | | | | | | |
| D1 | Conditional Coverage | Conformal by cap strata | Conditional conformal prediction per parameter cap | High | Medium | 6-9 months | Phase 4 |
| D2 | Conditional Coverage | Conformal by model family | Conditional conformal per architecture family | Medium | Medium | 6-9 months | Phase 4 |
| D3 | Uncertainty Quant. | Bayesian upper bound | Posterior over scores → probabilistic upper bound | Medium | Low | 12+ months | Phase 4 |
| D4 | Uncertainty Quant. | Bootstrap confidence | Bootstrap intervals for T_k estimates | Low | High | 1-2 months | Phase 7 |
| D5 | Power Analysis | Sample size for transfer | How many reference conditions for transfer guarantee? | Medium | Medium | 3-6 months | Phase 5 |
| D6 | Sensitivity | Weight heterogeneity | Systematic study of cost weight effects on ordering | Low | High | 1-2 months | Phase 3 |
| D7 | Sensitivity | k sensitivity | Optimal k selection for given budget/conditions | Medium | High | 3-6 months | Phase 3, 7 |
| D8 | Sensitivity | h sensitivity | Optimal anchor count for reference-based methods | Low | High | 1-2 months | Phase 3 |
| **E** | **Systems/Engineering** | | | | | | |
| E1 | CLI Package | `pip install reliable-nas` | Full modular package with CLI | High | High | 1-2 months | Phase 8 |
| E2 | CI/CD | GitHub Actions matrix | Test on Python 3.11-3.13, Linux/macOS/Windows | High | High | 1 month | Phase 8 |
| E3 | Parallelization | Ray/Dask integration | Distribute seeds/datasets across cluster | Medium | Medium | 3-6 months | Phase 8 |
| E4 | Streaming | Out-of-core sweep | Process candidates without loading full matrix | Medium | Medium | 3-6 months | Phase 6 |
| E5 | Visualization | Interactive Pareto explorer | Web-based frontier visualization with sliders | Low | Medium | 3-6 months | Phase 6 |
| E6 | Benchmarking | Standardized NAS benchmark | Define evaluation protocol for frontier methods | High | Medium | 6-9 months | Community |
| E7 | Artifact | Zenodo + PyPI | DOI, versioned releases, PyPI package | High | High | 1 month | Phase 10 |
| **F** | **Applications** | | | | | | |
| F1 | Robust Model Selection | Production deployment | Select model for deployment given robustness budget | High | High | 3-6 months | Phase 1, 8 |
| F2 | Architecture Design | Robustness-aware search | Guide architecture design with frontier feedback | High | Low | 12+ months | C7 |
| F3 | Certification | Safety-critical systems | Formal robustness certificates for deployment | High | Low | 12+ months | A6, D1 |
| F4 | Model Compression | Pruning with robustness | Maintain robustness while compressing | Medium | Medium | 6-9 months | C7 |
| F5 | Federated Robustness | Cross-silo evaluation | Evaluate robustness across data silos | Medium | Low | 12+ months | New |

---

## Priority Matrix

### Immediate (0-3 months) — High Impact, High Feasibility
| Extension | Reason |
|-----------|--------|
| B9: Anytime algorithm | Trivial to add; huge practical value |
| B10: Query caching | Easy win for multi-seed experiments |
| E1: CLI Package | Required for artifact badge |
| E2: CI/CD | Required for artifact badge |
| E7: Zenodo/PyPI | Required for citation |
| D4: Bootstrap confidence | Low effort, adds rigor |
| D6: Weight sensitivity | Already have weighted infrastructure |
| D8: h sensitivity | Already have anchor infrastructure |

### Short-term (3-6 months) — High Impact, Medium Feasibility
| Extension | Reason |
|-----------|--------|
| B3: Adaptive greedy | Natural extension of online method |
| B7: ParetoIncumbent | Core multi-resource feature |
| B8: Scalarized multi-λ | Easy extension of sweep |
| C2: Larger timm models | Data exists, just need compute |
| C4: ImageNet-C/CIFAR-10-C | Standard benchmarks, high impact |
| D7: k sensitivity | Important practical question |
| A3: Hardest-first worst-case | Theoretical gap, tractable |

### Medium-term (6-12 months) — High Impact, Lower Feasibility
| Extension | Reason |
|-----------|--------|
| A1: Online competitive ratio | Major theoretical contribution |
| A2: Greedy approximation | Requires submodularity analysis |
| B1: Bandit ordering | Novel algorithmic contribution |
| B5: Hybrid conformal | Practical improvement |
| B6: Budget-aware stopping | Connects conformal to practice |
| C5: OOD conditions | High relevance for robustness |
| C8: Hardware-aware | Critical for deployment |
| D1: Conditional conformal | Statistical rigor |
| E3: Parallelization | Needed for scale |
| E6: Standardized benchmark | Community impact |

### Long-term (12+ months) — Transformative
| Extension | Reason |
|-----------|--------|
| A4: Information-theoretic lower bounds | Foundational |
| A6: Sequential conformal | Major statistical advance |
| A8: Multi-objective theory | New theoretical framework |
| B2: Neural scheduler | ML for systems |
| C7: Training from scratch | Closes loop to NAS |
| F2: Architecture design | End-to-end application |
| F3: Certification | Real-world impact |

---

## Cross-Cutting Themes

### Theme 1: From Evaluation to Search (C7, F2)
**Current:** Evaluate fixed checkpoints  
**Future:** Integrate frontier evaluation into NAS search loop  
**Challenge:** Search space exploration vs. evaluation cost trade-off

### Theme 2: From Deterministic to Probabilistic (A6, B5, D1)
**Current:** Deterministic exact bounds  
**Future:** Probabilistic guarantees with calibrated risk  
**Challenge:** Maintaining exact recovery while gaining efficiency

### Theme 3: From Single to Multi-Resource (B7, B8, C8, C9)
**Current:** Parameter count only  
**Future:** Full Pareto frontier across compute, memory, latency, energy  
**Challenge:** Data collection; visualization; decision-making

### Theme 4: From Static to Adaptive (B1, B3, B6)
**Current:** Fixed or online greedy ordering  
**Future:** Learned, bandit-optimized, budget-aware ordering  
**Challenge:** Exploration-exploitation in ordering space

### Theme 5: From Local to Global (C2, C3, C10)
**Current:** 5 datasets, ~2K models  
**Future:** 10K+ models, HuggingFace scale, transfer learning  
**Challenge:** Compute; data standardization; representativeness

---

## Resource Requirements

| Resource | Current | For Extensions |
|----------|---------|----------------|
| Compute | Single CPU, ~30 min | GPU cluster for C2, C4, C7, C8 |
| Data | 4 panels in repo | NAS-Bench-201, ImageNet-C, HF Hub |
| Engineering | Research code | Package (E1), CI (E2), Parallel (E3) |
| Theory | 5 proofs verified | Competitive analysis, conformal theory |
| Community | Solo project | Benchmark (E6), NAS-Bench access |

---

## Recommended Next Steps (Priority Order)

1. **Week 1-2:** Complete Phase 8 (CLI, CI, PyPI, Zenodo) — unblocks artifact
2. **Week 3-4:** Implement B9 (anytime) + B10 (caching) — immediate practical value
3. **Month 2:** Implement B7 (ParetoIncumbent) + B8 (multi-λ) — core multi-resource
4. **Month 2-3:** Run C2 (full timm) + C4 (ImageNet-C) — scale experiments
5. **Month 3-4:** Theoretical work on A3 (hardest-first bound) + A2 (greedy ratio)
6. **Month 4-6:** B1 (bandit ordering) + D1 (conditional conformal) — algorithmic/statistical
7. **Month 6+:** C7 (search integration) + F1 (deployment tool) — application focus

---

## Connection to Publication Strategy

| Paper | Extensions Enabled |
|-------|-------------------|
| Current (NeurIPS/ICML) | A1-A3, B3-B4, B7-B9, C2, C4, D1-D2, D7 |
| Follow-up 1 (JMLR) | A4-A8, B1-B2, B5-B6, C5, C8, D3 |
| Follow-up 2 (Systems) | E3-E6, C7, F1-F2, F4 |
| Workshop (Robust ML) | C6, C10, F3, F5 |

---

## Summary

| Category | Immediate | Short-term | Medium-term | Long-term | Total |
|----------|-----------|------------|-------------|-----------|-------|
| Theoretical (A) | 0 | 1 | 4 | 4 | 9 |
| Algorithmic (B) | 2 | 4 | 4 | 0 | 10 |
| Empirical (C) | 0 | 2 | 5 | 3 | 10 |
| Statistical (D) | 2 | 1 | 2 | 1 | 6 |
| Engineering (E) | 4 | 1 | 2 | 0 | 7 |
| Applications (F) | 0 | 0 | 1 | 4 | 5 |
| **Total** | **8** | **9** | **18** | **12** | **47** |

**Focus recommendation:** Execute all 8 immediate + 9 short-term items in next 6 months for maximum impact-to-effort ratio.

---

**End of Phase VIII: Research Extensions**