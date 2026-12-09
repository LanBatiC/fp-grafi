SAGE ?= sage
SAGE_PYTHON = $(SAGE) -python
CXX ?= c++
CXXFLAGS ?= -O3 -Wall -Wextra -Wpedantic

.PHONY: all census search symmetry analysis verify docs reproduce
all:
	echo 'Gl_XIS' | $(SAGE_PYTHON) scripts/sage_metrics.py

# The original standalone evaluator remains available for comparisons.
build/measure: src/measure.cpp
	mkdir -p build
	$(CXX) $(CXXFLAGS) -std=c++17 $< -o $@

census:
	$(SAGE_PYTHON) scripts/census.py
	$(SAGE_PYTHON) scripts/summarize.py

search:
	$(SAGE_PYTHON) scripts/search.py

symmetry:
	$(SAGE_PYTHON) scripts/symmetry.py $(if $(COUNTG),--countg "$(COUNTG)")

analysis:
	$(SAGE_PYTHON) scripts/tables.py
	$(SAGE_PYTHON) scripts/figures.py

verify:
	$(SAGE_PYTHON) scripts/verify.py
	$(SAGE) scripts/chains.sage

docs:
	mkdir -p build/tex
	cd docs && for stem in porocilo nacrt zagovor; do \
		for pass in 1 2; do pdflatex -interaction=nonstopmode -halt-on-error -output-directory=../build/tex "$$stem.tex" > "../build/tex/$$stem.stdout" || { cat "../build/tex/$$stem.stdout"; exit 1; }; done; \
		cp "../build/tex/$$stem.pdf" "$$stem.pdf" || exit 1; \
	done

reproduce:
	$(MAKE) census
	$(MAKE) search
	$(MAKE) symmetry
	$(MAKE) analysis
	$(MAKE) verify
	$(MAKE) docs
