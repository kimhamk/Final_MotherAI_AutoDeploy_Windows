
.PHONY: setup run test fmt lint build

setup:
	python -m venv venv && . venv/bin/activate && pip install -U pip wheel && pip install -r requirements.txt

run:
	PYTHONPATH=. python mother_dashboard/app.py

test:
	PYTHONPATH=. python -m compileall .
	pytest -q

fmt:
	black .

lint:
	flake8 .

build:
	zip -r build.zip . -x "venv/*" "__pycache__/*"
