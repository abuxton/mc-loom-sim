.PHONY: test lint venv wiring sim site-diagrams site-serve

# Shell tests run with macOS's built-in bash 3.2, the bash the lessons use.
# The controller's logic is plain C++, tested on the Mac with its own compiler.
# Python tests use only the standard library, so they need no .venv.
test:
	@status=0; for t in test/sh/test_*.sh; do /bin/bash "$$t" || status=1; done; \
	mkdir -p tmp && $(CXX) -std=c++11 -Wall -Wextra -Werror -o tmp/test_loom \
	  test/cpp/test_loom.cpp $(addprefix firmware/loom/src/,ignition.cpp button.cpp input_command.cpp indicators.cpp set_command.cpp) && tmp/test_loom || status=1; \
	python3 -I -m unittest discover -s test/py -q || status=1; exit $$status

lint:
	shellcheck -s bash -x lib/*.sh tools/*.command $(wildcard day*/teach.sh) test/sh/*.sh

# WireViz (and PyYAML) for drawing the loom. Graphviz comes from Homebrew.
venv:
	python3 -m venv .venv && .venv/bin/pip install -q -r requirements-wiring.txt

# Redraw every docs/wiring/dayNN.svg/.png from the dayNN.yaml files, the breadboard pictures, and the parts.
wiring:
	@[ -x .venv/bin/wireviz ] || { echo "WireViz is not installed: run make venv"; exit 1; }
	.venv/bin/python tools/wiring.py
	.venv/bin/python tools/breadboard.py
	.venv/bin/python tools/parts.py

# Each day's virtual bench: dayNN/sim/diagram.json, and a .zip per sketch in tmp/sim/ to open in Velxio.
sim:
	python3 tools/sim.py

# Sample website (website/): restyled diagrams with hoverable wires, then a local preview.
# Not deployed yet. Needs `make venv` plus: .venv/bin/pip install -r requirements-site.txt
site-diagrams:
	@[ -x .venv/bin/wireviz ] || { echo "WireViz is not installed: run make venv"; exit 1; }
	.venv/bin/python tools/restyle.py --day 1
	.venv/bin/python tools/restyle.py --day 1 --extra website/samples/preview-indicators.yaml --name preview
	.venv/bin/python tools/restyle.py --day 1 --extra website/samples/preview-indicators.yaml --name preview --plain
	cp docs/wiring/day01.svg website/docs/assets/diagrams/day01-current.svg

site-serve:
	.venv/bin/mkdocs serve -f website/mkdocs.yml

# The website: index.html and a page for each day, made from the lessons. See web/README.md.
.PHONY: site
site:
	python3 web/build.py
