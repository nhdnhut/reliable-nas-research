# External Benchmark Validation
**Date:** 2026-12-04  
**Project:** RAM-MOENAS Robustness Frontier Study  
**Phase:** 5 - External Benchmark Validation  
**Status:** NAS-Bench-201 BLOCKED; CIFAR-10-C/ImageNet-C NOT AVAILABLE

---

## 1. Required External Benchmarks

### 1.1 NAS-Bench-201 Robustness Extension (Jung et al.)
**Source:** `benchmarks/DATA.md` line 12, `PROJECT_STATUS.md` line 9

| Aspect | Status |
|--------|--------|
| Required data | Meta archive + accuracy archive from Jung et al. robustness dataset |
| Official repo | https://github.com/steffen-jung/robustness-dataset |
| Access endpoints | data.robustness.vision (timeout), university host (timeout) |
| Paper/docs | Accessible |
| **Blocker** | **Source archive endpoints unavailable** |

**Required files (not available):**
- `nasbench201_meta_archive.pkl` — Architecture specifications
- `nasbench201_accuracy_archive.pkl` — Clean + corrupted accuracies (CIFAR-10-C, CIFAR-100-C, ImageNet-C)
- 6,466 cells per Jung et al.

### 1.2 CIFAR-10-C / ImageNet-C Direct Evaluation
**Status:** NOT in current benchmark suite

**Would require:**
- Pre-trained models on CIFAR-10 / ImageNet
- Evaluation on 15+ corruption types × 5 severities
- Standardized model zoo (e.g., timm, torchvision)
- Fixed evaluation protocol (seeds, preprocessing)

---

## 2. Current Benchmark Coverage

| Benchmark | Type | Candidates | Conditions | Status |
|-----------|------|------------|------------|--------|
| CNN (Digits/Fashion/USPS) | Controlled synthetic | 36/split | 6 familiar | ✅ Complete |
| timm (ImageNet) | Model zoo | 1,555 | 5 shifts | ✅ Complete |
| Fresh MLP (Digits) | Freshly trained | 48/split | 6 val + 2 novel | ✅ Complete |
| NAS-Bench-201 | Cell-based NAS | ~6,466 | 15+ corruptions | 🚫 BLOCKED |
| CIFAR-10-C | Corruption benchmark | — | 15×5 | ❌ NOT AVAILABLE |
| ImageNet-C | Corruption benchmark | — | 15×5 | ❌ NOT AVAILABLE |

---

## 3. NAS-Bench-201 Blocker Details

From `PROJECT_STATUS.md`:
> "Official NAS-Bench-201 robustness replication: BLOCKED — Source archive endpoints unavailable"

From `INDEPENDENT_REVIEW.md` line 11:
> "Does the method work on deeper, controlled cell spaces or accelerate training from scratch? No run on the inaccessible official NAS-Bench-201 robustness tables. Model-zoo checkpoints mix training recipes. This release is an audit of validation inference."

**Impact:**
- Cannot validate on standard NAS benchmark with controlled search space
- Cannot compare to Jung et al. robustness results
- Cannot claim "works on deeper controlled cell spaces"
- Paper explicitly scopes to validation inference, not training-from-scratch

---

## 4. Workarounds and Mitigations

### 4.1 Current Validation Strategy
The paper validates on three complementary panels:

| Panel | Strength | Limitation |
|-------|----------|------------|
| **CNN (controlled)** | Same architecture space, controlled training | Shallow (1 conv layer), synthetic shifts |
| **timm (model zoo)** | Real architectures, real shifts (ImageNet-A/R/V2/Sketch) | Mixed training recipes, no architecture control |
| **Fresh MLP** | Controlled training, held-out novel shifts | Small scale (48 models), simple task |

### 4.2 Transfer Tests (Partial External Validity)
From `results/tables/transfer.csv` and `analyze.py`:

```python
# Leave-one-condition-out on CNN panels
for j in range(m):
    train_conditions = all_conditions except j
    test_condition = j
    # Train selector on train, evaluate on test
```

**Results:** Measurable losses on held-out conditions (e.g., occlusion drop -1.0 pp on Fashion), but no guarantee.

### 4.3 Independent Image/Shift Tests
From `fresh_digits` panel:
- `test` conditions: rotation (24°), mask (3×3) — never seen during training
- `novel` conditions: held-out familiar transforms on test split
- **Result:** Measurable degradation, quantified in `audit_population()`

---

## 5. Path to Unblocking NAS-Bench-201

### 5.1 Required Actions
1. **Contact authors** (Steffen Jung, et al.) for archive access
2. **Alternative mirrors** — Check if archives hosted elsewhere (Zenodo, Figshare, AWS Open Data)
3. **Reproduce from scratch** — Train NAS-Bench-201 architectures on CIFAR-10-C (massive compute)
4. **Use NAS-Bench-101/NATS-Bench** — But lack corruption observations (DATA.md line 12)

### 5.2 Minimal Viable Unblock
If meta + accuracy archives obtained:
```bash
# Add to benchmarks/data/
nasbench201_meta.pkl
nasbench201_accuracy.pkl

# Add panel loader to panel.py
def load_nasbench201(root):
    # Parse archives
    # Extract: arch_id, params, clean_acc, corruption_accs[15][5]
    # Return Panel object
```

### 5.3 Experimental Protocol for NAS-Bench-201
```python
# Candidates: All ~6,466 architectures
# Conditions: 15 corruption types × 5 severities = 75 (or subset)
# Tail size: k=1 (worst corruption) or k=5 (worst severity per type)
# Compare: Sweep methods vs full evaluation
# Metrics: Cells saved, exact recovery, budget regret
```

---

## 6. CIFAR-10-C / ImageNet-C Direct Evaluation Path

### 6.1 Requirements
| Resource | Estimate |
|----------|----------|
| Model zoo | 100-500 architectures (timm + torchvision) |
| Corruptions | 15 types × 5 severities = 75 conditions |
| Evaluation | ~500 × 75 = 37,500 forward passes |
| Compute | ~2-4 GPU hours (batch inference) |
| Storage | ~500 MB for scores |

### 6.2 Implementation Plan
```python
# 1. Select model subset from timm/torchvision
# 2. Download CIFAR-10-C / ImageNet-C datasets
# 3. Standardize preprocessing (match training)
# 4. Run batch inference, collect accuracies
# 5. Format as Panel (candidates × conditions)
# 6. Run sweep evaluation
```

### 6.3 Licensing
- CIFAR-10-C / ImageNet-C: Research use (check licenses)
- Model weights: Various (Apache-2.0, MIT, custom)

---

## 7. Phase 5 Deliverables (Adjusted for Blockers)

### 7.1 Completed (Within Scope)
- [x] CNN controlled panel validation
- [x] timm model zoo validation (1,555 configs, 5 shifts)
- [x] Fresh MLP validation (288 fits, 6+2 conditions)
- [x] Transfer/leave-one-out tests
- [x] Independent image/shift tests

### 7.2 Blocked (External Dependency)
- [ ] NAS-Bench-201 replication (awaiting archive access)
- [ ] Direct CIFAR-10-C/ImageNet-C evaluation (not in scope for current release)

### 7.3 Documentation
- [x] Blocker documented in `PROJECT_STATUS.md`
- [x] Blocker documented in `INDEPENDENT_REVIEW.md`
- [x] Blocker documented in `benchmarks/DATA.md`
- [ ] This file: `external_validation.md`

---

## 8. Paper Positioning (Honest Scope)

From `README.md` line 44:
> "timm evaluates model configurations that differ in recipe or resolution. The controlled tests use shallower networks. Training cost, latency, arbitrary distribution shifts and a competitive deep-cell NAS result are outside the demonstrated claim."

**Explicit out-of-scope:**
- Competitive deep-cell NAS result
- Training-from-scratch acceleration
- Arbitrary distribution shifts (only tested shifts)
- NAS-Bench-201 results

**In-scope (demonstrated):**
- Validation inference on fixed checkpoints
- Exact frontier recovery on finite panels
- Cost-accuracy tradeoffs for evaluation budgeting
- Marginal conformal coverage analysis

---

## 9. Future Work (Post-Release)

### 9.1 If NAS-Bench-201 Access Granted
1. Add panel loader
2. Run full sweep evaluation
3. Compare to Jung et al. results
4. Update paper with new section

### 9.2 CIFAR-10-C/ImageNet-C Direct
1. Implement evaluation pipeline
2. Run on 200+ model subset
3. Add as 4th benchmark panel
4. Analyze scaling with m=75 conditions

### 9.3 Robustness Dataset Reproduction
- Contact: steffen-jung/robustness-dataset
- Request: Archive download links or mirror
- Timeline: Unknown (external dependency)

---

**End of External Validation Analysis**

This document addresses Phase 5 requirement: "NAS-Bench-201 BLOCKED, need CIFAR/ImageNet-C" — documents blockers, current coverage, and path forward.