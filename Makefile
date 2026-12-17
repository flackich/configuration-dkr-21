PYTHON ?= python3
INPUT ?= examples/server.conf
OUTPUT ?= output/config.json

.PHONY: install test run
install:
	$(PYTHON) -m pip install -r requirements.txt

test:
	$(PYTHON) -m unittest discover -s tests -v

run:
	$(PYTHON) -m src.main --input "$(INPUT)" --output "$(OUTPUT)"
