PYTHON ?= python
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
.PHONY: test train reproduce analyze paper
test:
	$(PYTHON) -m unittest discover -s tests -v
train:
	$(PYTHON) scripts/train_fresh.py
analyze:
	$(PYTHON) scripts/analyze.py
reproduce: test
	$(PYTHON) scripts/reproduce_naswot.py
	$(PYTHON) scripts/measure.py smoke --rebuild
	$(PYTHON) scripts/measure.py pilot --rebuild
	$(PYTHON) scripts/measure.py main --rebuild
	$(PYTHON) scripts/supplement.py
	$(PYTHON) scripts/anchor_sensitivity.py
	$(PYTHON) scripts/time_inference.py
	$(PYTHON) scripts/analyze.py
	$(PYTHON) scripts/audit.py
	$(PYTHON) scripts/report_logs.py
paper: analyze
	$(PYTHON) scripts/bibliography.py
	cd paper && xelatex -halt-on-error main.tex && xelatex -halt-on-error main.tex && xelatex -halt-on-error pi_review.tex
