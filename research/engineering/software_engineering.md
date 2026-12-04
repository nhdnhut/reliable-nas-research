# Complete Software Engineering
**Date:** 2026-12-04  
**Project:** RAM-MOENAS Robustness Frontier Study  
**Phase:** 8 - Software Engineering (Modular Package, CLI, Tests, CI)

---

## 1. Current State

### 1.1 Package Structure

```
reliable-nas-research/
├── src/
│   └── reliable_nas/
│       ├── __init__.py          # Empty
│       ├── panel.py             # Panel loading, data processing
│       ├── search.py            # Oracle, Order, sweep, alternate
│       └── evaluate.py          # Replay, scoring, transfer, audit
├── scripts/                     # 12 experiment scripts
├── tests/
│   └── test_search.py           # 9 unit tests
├── benchmarks/                  # Data + configurations
├── results/                     # Pre-computed outputs
├── research/                    # Theory, literature, experiments
├── paper/                       # Manuscript
├── requirements.txt             # 8 pinned dependencies
├── pyproject.toml               # Minimal package metadata
├── Makefile                     # Build targets
├── SHA256SUMS                   # Integrity checksums
└── README.md                    # Documentation
```

### 1.2 Current Capabilities

| Feature | Status |
|---------|--------|
| Core algorithm | ✅ Implemented |
| Unit tests | ✅ 9 tests pass |
| Reproduction scripts | ✅ Makefile targets |
| Data loading | ✅ Multiple panels |
| Evaluation/analysis | ✅ Full pipeline |
| CLI | ❌ No unified CLI |
| Package install | ❌ Not pip-installable |
| CI/CD | ❌ Not configured |
| Type hints | ⚠️ Partial |
| Docstrings | ⚠️ Minimal |
| Logging | ❌ Print statements only |

---

## 2. Phase 8 Requirements

### 2.1 Modular Package (`pip install -e .`)

**Current `pyproject.toml`:**
```toml
[project]
name = "reliable-nas"
version = "0.1.0"
description = "RAM-MOENAS robustness frontier evaluation"
requires-python = ">=3.12"
dependencies = [
    "numpy==2.3.5",
    "pandas==2.2.3",
    "scipy==1.17.0",
    "scikit-learn==1.8.0",
    "matplotlib==3.10.8",
    "threadpoolctl==3.6.0",
    "joblib==1.5.3",
]
```

**Needed improvements:**
- [ ] Add `[project.optional-dependencies]` for dev/test/plotting
- [ ] Add `[tool.setuptools.packages.find]` for src layout
- [ ] Add `[tool.pytest.ini_options]` for test config
- [ ] Add version management (setuptools-scm or `__version__`)
- [ ] Add `README.md` as long_description
- [ ] Add license, authors, classifiers

### 2.2 Unified CLI

**Target interface:**
```bash
reliable-nas --help
reliable-nas sweep --panel timm --method online --k 1 --seed 42
reliable-nas reproduce --stage main
reliable-nas analyze --output results/tables/
reliable-nas audit --verify
reliable-nas benchmark --panel all --methods all
```

**Implementation:** `src/reliable_nas/cli.py` using `argparse` or `click`/`typer`

### 2.3 Comprehensive Tests

| Test Type | Current | Target |
|-----------|---------|--------|
| Unit | 9 | 20+ |
| Integration | 0 | 5+ |
| Property-based | 0 | 5+ (Hypothesis) |
| Regression | 0 | Golden master |
| Performance | 0 | Benchmark suite |

### 2.4 CI/CD Pipeline

**GitHub Actions workflow:**
```yaml
# .github/workflows/ci.yml
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ['3.11', '3.12', '3.13']
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: {python-version: ${{ matrix.python-version }}}
      - run: pip install -e .[test]
      - run: pytest -xvs
      - run: python -m reliable_nas.audit  # Quick audit
  
  reproduce:
    needs: test
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: pip install -e .
      - run: make reproduce
      - run: python scripts/audit.py
      - uses: actions/upload-artifact@v4
        with: {name: results, path: results/}
```

---

## 3. Implementation Plan

### 3.1 Week 1: Package & CLI

**Files to create/modify:**
```
src/reliable_nas/
├── __init__.py          # Export public API, __version__
├── cli.py               # Main CLI entry point
├── panel.py             # Add type hints, docstrings
├── search.py            # Add type hints, docstrings
├── evaluate.py          # Add type hints, docstrings
└── _version.py          # Version management

pyproject.toml           # Full metadata
```

**CLI structure:**
```python
# cli.py
def main():
    parser = argparse.ArgumentParser(prog='reliable-nas')
    sub = parser.add_subparsers(dest='command')
    
    # sweep command
    sweep_p = sub.add_parser('sweep')
    sweep_p.add_argument('--panel', choices=PANELS)
    sweep_p.add_argument('--method', choices=METHODS)
    sweep_p.add_argument('--k', type=int, default=1)
    sweep_p.add_argument('--seed', type=int, default=42)
    sweep_p.add_argument('--h', type=int, default=8)
    sweep_p.add_argument('--output', type=Path)
    
    # reproduce command
    repro_p = sub.add_parser('reproduce')
    repro_p.add_argument('--stage', choices=['smoke', 'pilot', 'main', 'all'])
    
    # analyze command
    anal_p = sub.add_parser('analyze')
    anal_p.add_argument('--input', type=Path, default='results/raw')
    anal_p.add_argument('--output', type=Path, default='results/tables')
    
    # audit command
    audit_p = sub.add_parser('audit')
    audit_p.add_argument('--verify', action='store_true')
    
    args = parser.parse_args()
    dispatch(args)
```

### 3.2 Week 2: Tests & Type Hints

**Test additions:**
```python
# tests/test_panel.py
def test_panel_loading_all_datasets():
    for panel in panels(ROOT):
        assert panel.scores.shape[1] == len(panel.names)
        assert (panel.scores >= 0).all() and (panel.scores <= SCALE).all()

def test_draw_family_separation():
    for panel in panels(ROOT):
        a, c = draw(panel, 123, 4, 12)
        assert len(set(panel.families[np.r_[a, c]])) == 16

# tests/test_integration.py
def test_full_sweep_pipeline():
    panel = next(p for p in panels(ROOT) if p.dataset == 'digits')
    a, c = draw(panel, 42, 8, 36)
    oracle = Oracle(panel.scores[c])
    events = list(sweep(oracle, panel.scores[a], 1, 'online', 42, [1]*6))
    result = score_events(events, panel.scores[c], panel.sizes[c], 1, [1]*6, 0)
    assert result['exact']

# tests/test_property.py (Hypothesis)
@given(...)
def test_upper_bound_monotonic(partial, m, k):
    # Adding observations never increases upper bound
    pass
```

**Type hints:** Add to all public functions in `panel.py`, `search.py`, `evaluate.py`

### 3.3 Week 3: CI/CD & Documentation

**Files:**
```
.github/workflows/
├── ci.yml           # Test matrix
├── reproduce.yml    # Full reproduction on main
└── docs.yml         # Build docs (optional)

docs/
├── conf.py          # Sphinx config
├── index.rst
├── api.rst
├── cli.rst
└── tutorial.rst
```

**Sphinx setup:**
```python
# docs/conf.py
extensions = ['sphinx.ext.autodoc', 'sphinx.ext.napoleon', 'sphinx.ext.viewcode']
autodoc_typehints = 'description'
```

### 3.4 Week 4: Polish & Release Prep

- [ ] `CHANGELOG.md`
- [ ] `CONTRIBUTING.md`
- [ ] `CODE_OF_CONDUCT.md`
- [ ] PyPI publish config (trusted publishing)
- [ ] Zenodo/DOI integration
- [ ] Dockerfile for reproducible environment

---

## 4. API Design

### 4.1 Public API (`src/reliable_nas/__init__.py`)

```python
"""RAM-MOENAS: Robustness Frontier Evaluation for Neural Architecture Search."""

from .panel import Panel, panels, draw, ticks, SCALE
from .search import Oracle, Order, sweep, alternate, Event
from .evaluate import (
    winners, objective, tail_sum, upper,
    score_events, hindsight, transfer, audit_population
)

__version__ = "0.1.0"
__all__ = [
    'Panel', 'panels', 'draw', 'ticks', 'SCALE',
    'Oracle', 'Order', 'sweep', 'alternate', 'Event',
    'winners', 'objective', 'tail_sum', 'upper',
    'score_events', 'hindsight', 'transfer', 'audit_population',
]
```

### 4.2 Typical Usage

```python
from reliable_nas import panels, draw, Oracle, sweep, score_events

# Load panel
panel = next(p for p in panels(Path('.')) if p.dataset == 'timm')

# Draw anchors/candidates
anchors, candidates = draw(panel, seed=42, h=8, n=1555)

# Run sweep
oracle = Oracle(panel.scores[candidates])
events = list(sweep(oracle, panel.scores[anchors], k=1, method='online', seed=42, weights=[1]*5))

# Evaluate
result = score_events(events, panel.scores[candidates], panel.sizes[candidates], k=1, weights=[1]*5, anchor_charge=8*5)
print(f"Cells: {result['cells']}, Exact: {result['exact']}")
```

---

## 5. Quality Gates

### 5.1 Pre-commit Hooks (`.pre-commit-config.yaml`)

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.6.0
    hooks:
      - id: ruff
      - id: ruff-format
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.11.0
    hooks:
      - id: mypy
        additional_dependencies: [numpy, pandas, scipy]
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.6.0
    hooks:
      - id: check-yaml
      - id: check-toml
      - id: end-of-file-fixer
      - id: trailing-whitespace
```

### 5.2 CI Quality Gates

| Gate | Tool | Threshold |
|------|------|-----------|
| Linting | ruff | 0 errors |
| Type checking | mypy | 0 errors |
| Unit tests | pytest | 100% pass |
| Integration tests | pytest | 100% pass |
| Audit | scripts/audit.py | PASS |
| Reproduction | make reproduce | Deterministic match |
| Coverage | pytest-cov | > 90% |

---

## 6. Current vs Target Summary

| Component | Current | Target | Effort |
|-----------|---------|--------|--------|
| Package install | ❌ | `pip install -e .` | 2h |
| CLI | ❌ | `reliable-nas` command | 4h |
| Type hints | ⚠️ Partial | Complete + mypy clean | 8h |
| Docstrings | ⚠️ Minimal | NumPy style all public | 8h |
| Unit tests | 9 | 20+ | 8h |
| Integration tests | 0 | 5+ | 4h |
| Property tests | 0 | 5+ (Hypothesis) | 8h |
| CI/CD | ❌ | GitHub Actions matrix | 4h |
| Pre-commit | ❌ | Ruff + mypy + hooks | 2h |
| Documentation | ❌ | Sphinx + tutorials | 8h |
| Release automation | ❌ | PyPI + Zenodo | 4h |

**Total estimated: ~60 hours**

---

## 7. Dependencies Update

**Current (pinned):**
```
numpy==2.3.5
pandas==2.2.3
scipy==1.17.0
scikit-learn==1.8.0
matplotlib==3.10.8
threadpoolctl==3.6.0
joblib==1.5.3
```

**Proposed (compatible ranges):**
```toml
dependencies = [
    "numpy>=2.0,<3",
    "pandas>=2.2,<3",
    "scipy>=1.13,<2",
    "scikit-learn>=1.5,<2",
    "matplotlib>=3.8,<4",
    "threadpoolctl>=3.0,<4",
    "joblib>=1.4,<2",
]
```

**Optional dependencies:**
```toml
[project.optional-dependencies]
test = ["pytest>=8.0", "pytest-cov", "hypothesis>=6.0"]
dev = ["ruff", "mypy", "pre-commit", "pytest", "hypothesis"]
docs = ["sphinx", "sphinx-rtd-theme", "numpydoc"]
plotting = ["matplotlib"]  # Already in main
```

---

**End of Software Engineering Plan**

This document addresses Phase 8 requirement: "Complete software engineering (modular package, CLI, tests, CI)".