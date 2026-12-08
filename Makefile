.PHONY: test lint venv wiring

# Shell tests run with macOS's built-in bash 3.2, the bash the lessons use.
# Python tests use only the standard library, so they need no .venv.
test:
	@status=0; for t in test/sh/test_*.sh; do /bin/bash "$$t" || status=1; done; \
	python3 -I -m unittest discover -s test/py -q || status=1; exit $$status

lint:
	shellcheck -s bash -x lib/*.sh $(wildcard day*/teach.sh) test/sh/*.sh

# WireViz (and PyYAML) for drawing the loom. Graphviz comes from Homebrew.
venv:
	python3 -m venv .venv && .venv/bin/pip install -q -r requirements-wiring.txt

# Redraw every docs/wiring/dayNN.svg/.png from the dayNN.yaml files.
wiring:
	@[ -x .venv/bin/wireviz ] || { echo "WireViz is not installed: run make venv"; exit 1; }
	.venv/bin/python tools/wiring.py
