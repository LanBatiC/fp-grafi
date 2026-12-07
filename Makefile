PYTHON ?= python3
CXX ?= c++
CXXFLAGS ?= -O3 -Wall -Wextra -Wpedantic
GENG ?= $(or $(shell command -v geng),$(shell command -v nauty-geng),geng)
COUNTG ?= $(or $(shell command -v countg),$(shell command -v nauty-countg),countg)

.PHONY: all census search symmetry analysis verify docs reproduce
all: build/measure

build/measure: src/measure.cpp
	mkdir -p build
	$(CXX) $(CXXFLAGS) -std=c++17 $< -o $@

census: build/measure
	$(PYTHON) scripts/census.py --geng "$(GENG)"
	$(PYTHON) scripts/summarize.py

search: build/measure
	$(PYTHON) scripts/search.py

symmetry:
	$(PYTHON) scripts/symmetry.py --countg "$(COUNTG)"

analysis:
	$(PYTHON) scripts/tables.py
	$(PYTHON) scripts/figures.py

verify: build/measure
	$(PYTHON) scripts/verify.py

docs:
	mkdir -p build/tex
	cd docs && for stem in porocilo nacrt zagovor; do \
		for pass in 1 2; do pdflatex -interaction=nonstopmode -halt-on-error -output-directory=../build/tex "$$stem.tex" > "../build/tex/$$stem.stdout" || { cat "../build/tex/$$stem.stdout"; exit 1; }; done; \
		cp "../build/tex/$$stem.pdf" "$$stem.pdf" || exit 1; \
	done

reproduce: build/measure
	$(MAKE) census
	$(MAKE) search
	$(MAKE) symmetry
	$(MAKE) analysis
	$(MAKE) verify
	$(MAKE) docs
