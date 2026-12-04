# Paper and Publication Package
**Date:** 2026-12-04  
**Project:** RAM-MOENAS Robustness Frontier Study  
**Phase:** 9 - Paper and Publication Package

---

## 1. Current Manuscript Status

### 1.1 Files in `paper/`

| File | Description |
|------|-------------|
| `main.tex` | Main manuscript (9 pages) |
| `main.pdf` | Compiled PDF (168 KB) |
| `pi_review.tex` | Vietnamese PI brief |
| `pi_review.pdf` | PI brief PDF |
| `macros.tex` | Auto-generated LaTeX macros (key numbers) |
| `primary.tex` | Primary results table |
| `inference.tex` | Statistical inference table |
| `ablations.tex` | Ablation table |
| `conformal.tex` | Conformal results table |
| `evolution.tex` | Evolutionary baseline table |
| `timing.tex` | Inference timing table |
| `transfer.tex` | Transfer/ablation table |
| `sensitivity.tex` | Sensitivity table (large) |
| `bibliography.py` | BibTeX generation script |

### 1.2 Paper Structure (from `main.tex`)

```
1. Introduction
2. Problem Setting
   2.1 Finite-panel robustness frontier
   2.2 Cost model and oracle
3. Exact Screening Algorithm
   3.1 Optimistic upper bounds
   3.2 Sweep with incumbent pruning
   3.3 Correctness proof
4. Condition Ordering
   4.1 Fixed and online baselines
   4.2 Reference-based DP and greedy
   4.3 Hindsight bound
5. Conformal Prediction for Pruning
   5.1 Marginal coverage
   5.2 Simultaneous coverage gap
6. Experiments
   6.1 Benchmarks (CNN, timm, fresh MLP)
   6.2 Primary results
   6.3 Ablations and sensitivity
   6.4 Transfer and generalization
7. Discussion
   7.1 Limitations
   7.2 Broader impact
8. References
Supplementary Material
```

### 1.3 Key Claims in Paper

| Claim | Status | Evidence |
|-------|--------|----------|
| 1,555 timm configs | ✅ | `timm.csv` |
| 7,775 exhaustive evals | ✅ | 1555 × 5 |
| 1,766 online evals (77.3% reduction) | ✅ | `whole.csv` + audit |
| Exact frontier recovery | ✅ | All `exact=True` |
| Online ≈ oracle (1,766 vs 1,703) | ✅ | `whole.csv` floor |
| History helps but cold cost | ✅ | Primary statistics |
| Marginal conformal 89.3% | ✅ | `conformal.csv` |
| Simultaneous conformal ~30% | ✅ | Documented limitation |
| No transfer guarantee | ✅ | Counterexamples + empirical |

---

## 2. Publication Checklist

### 2.1 Manuscript Readiness

| Item | Status | Notes |
|------|--------|-------|
| Main text complete | ✅ | 9 pages |
| Supplementary complete | ✅ | Included in main.pdf |
| All tables generated | ✅ | `analyze.py` → `results/tables/` |
| All figures generated | ✅ | `cost_and_budget.pdf` |
| References verified | ✅ | 27 papers in `papers.bib` |
| Proofs included | ✅ | In main + supplement |
| Limitations documented | ✅ | Section 7 + `INDEPENDENT_REVIEW.md` |
| Reproducibility statement | ✅ | README + `REPRODUCIBILITY_STATUS.md` |

### 2.2 LaTeX Compilation

**Requirements (from README):**
- XeLaTeX
- Packages: fontspec, amsmath, booktabs, graphicx, fancyhdr, hyperref, Latin Modern

**Commands:**
```bash
cd paper
xelatex -halt-on-error main.tex
xelatex -halt-on-error main.tex
xelatex -halt-on-error main.tex
```

**Auto-generated content:** `macros.tex` from `analyze.py` — must re-run `make analyze` before `make paper`.

---

## 3. Supplementary Material

### 3.1 Included in Main PDF
- Extended proofs (Theorems 1-5)
- Additional ablations (h sensitivity, weighted costs)
- Conformal details
- Evolutionary baseline details
- Transfer/leave-one-out tables
- NASWOT reproduction

### 3.2 Separate Files (for submission)
| File | Purpose |
|------|---------|
| `supplementary.pdf` | Extended supplement (if separate) |
| `reproducibility_checklist.pdf` | NeurIPS/ICML checklist |
| `artifact_description.pdf` | ACM artifact evaluation |

---

## 4. Submission Package Preparation

### 4.1 Target Venues (Suggested)

| Venue | Fit | Deadline | Page Limit |
|-------|-----|----------|------------|
| NeurIPS 2027 | High (ML systems + theory) | May 2027 | 9 + unlimited supp |
| ICML 2027 | High (robustness + NAS) | Jan 2027 | 8 + unlimited supp |
| ICLR 2027 | High (theory + experiment) | Sep 2026 | 9 + unlimited supp |
| ICSE 2027 | Medium (SE for ML) | Oct 2026 | 10 pages |
| FSE 2026 | Medium (tool paper) | Jan 2026 | 10 pages |
| Journal (JMLR/TPAMI) | High (archival) | Rolling | Unlimited |

### 4.2 Submission Checklist

**For NeurIPS/ICML/ICLR:**
- [ ] Anonymized PDF (remove author names, affiliations, self-citations)
- [ ] Supplementary PDF (can be separate)
- [ ] Reproducibility checklist (completed)
- [ ] Code availability statement (GitHub/Zenodo link)
- [ ] Data availability statement (included in repo)
- [ ] Compute requirements (CPU, ~30 min, 2 GB RAM)
- [ ] Broader impact statement
- [ ] COI declaration

### 4.3 Artifact Preparation (ACM Artifact Evaluation)

**Required for "Artifacts Evaluated - Functional" badge:**
- [ ] Public repository (GitHub) — **BLOCKED** (GitHub delivery rejected)
- [ ] README with reproduction steps
- [ ] License (MIT — present)
- [ ] Requirements pinned — **present**
- [ ] Expected outputs documented — **present**
- [ ] Run time < 30 min — **yes**
- [ ] Deterministic key results — **yes**

**To unblock:** Manual GitHub repo creation needed (see `README.md` lines 46-52).

---

## 5. Bibliography Management

### 5.1 Current State
- `research/literature/papers.bib` — 27 entries
- `research/literature/papers.csv` — Metadata
- `scripts/bibliography.py` — Generates formatted bib

### 5.2 Required for Submission
- [ ] All cited works in `.bib`
- [ ] DOI/URL for each entry
- [ ] Consistent formatting (conference/journal)
- [ ] No duplicate entries
- [ ] Cross-references resolved

---

## 6. Figures and Tables

### 6.1 Main Figure
`results/figures/cost_and_budget.pdf` — Two-panel figure:
- **Panel A:** Cost % vs exhaustive for each dataset/method
- **Panel B:** Budget regret curves on timm

### 6.2 Tables (Auto-generated)
| Table | Source | Rows |
|-------|--------|------|
| Primary results | `primary.tex` | 5 datasets × 4 methods |
| Statistical inference | `inference.tex` | 5 datasets |
| Ablations | `ablations.tex` | 5 datasets × 2 k × 7 methods |
| Conformal | `conformal.tex` | 5 datasets |
| Evolutionary | `evolution.tex` | 4 datasets × 3 h × 2 methods |
| Timing | `timing.tex` | 4 methods |
| Transfer | `transfer.tex` | 3 datasets |

---

## 7. Phase 9 Action Items

### 7.1 Immediate (Pre-submission)
- [ ] Final proofread of `main.tex`
- [ ] Verify all macros match `analyze.py` output
- [ ] Generate anonymized version
- [ ] Prepare supplementary PDF
- [ ] Complete reproducibility checklist
- [ ] **Unblock GitHub repository** (manual creation)

### 7.2 Repository Preparation
```bash
# From project root:
git init -b main
git add .
git -c user.name="RAM-MOENAS research project" -c user.email="research@local.invalid" commit -m "Release reproducible robustness frontier study"
gh repo create reliable-nas-research --private --source=. --remote=origin --push
# Then: make public, add license, create release, Zenodo DOI
```

### 7.3 Zenodo/Figshare Archive
- [ ] Create `.zenodo.json` metadata
- [ ] Upload full repo as zip
- [ ] Get DOI for citation
- [ ] Add DOI to `CITATION.cff` and paper

### 7.4 Post-Acceptance
- [ ] Camera-ready with reviewer fixes
- [ ] Update artifact with camera-ready version
- [ ] Create project website (GitHub Pages)
- [ ] Blog post / social media announcement

---

## 8. Citation Metadata (`CITATION.cff`)

```yaml
cff-version: 1.2.0
message: "If you use this software, please cite it as below."
authors:
  - family-names: Nguyen
    given-names: Nhut
    orcid: "https://orcid.org/..."
title: "RAM-MOENAS: Robustness Frontier Evaluation for Neural Architecture Search"
version: 0.1.0
doi: "10.5281/zenodo.XXXXXXX"  # To be filled
date-released: 2026-12-04
url: "https://github.com/.../reliable-nas-research"
license: MIT
```

---

## 9. Summary

| Component | Status | Blocker |
|-----------|--------|---------|
| Manuscript | ✅ Complete | — |
| Tables/figures | ✅ Auto-generated | — |
| Bibliography | ✅ 27 refs | — |
| Reproducibility | ✅ Documented | — |
| GitHub repo | 🚫 BLOCKED | Auto-approval rejected |
| Zenodo DOI | ⏳ Pending | Needs repo |
| Anonymized version | ⏳ Pending | For submission |
| Supplementary | ✅ In main | Separate if needed |

**Critical path:** Manual GitHub repository creation → Zenodo upload → Submission.

---

**End of Publication Package Documentation**

This document addresses Phase 9 requirement: "Paper and publication package".