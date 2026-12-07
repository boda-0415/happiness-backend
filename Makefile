.PHONY: install install-dev install-test
.PHONY: update-requirements test-pytest
.PHONY: docker-build docker-test help

DOCKER_IMAGE = happiness-analysis
VERSION = 0.1.0

install:
	python -m pip install -r requirements.txt
	python -m pip install -c requirements.txt .

install-dev:
	python -m pip install -r requirements.txt
	python -m pip install -c requirements.txt -e ".[dev,test]"

install-test:
	python -m pip install -r requirements.txt
	python -m pip install -c requirements.txt ".[test]"

update-requirements:
	python -m piptools compile setup.cfg

test-pytest:
	python -m pytest

docker-build:
	docker build -t $(DOCKER_IMAGE):$(VERSION) .

docker-test:
	docker run --rm $(DOCKER_IMAGE):$(VERSION) --version

help:
	@echo "make install-dev          Install development dependencies"
	@echo "make test-pytest          Run pytest"
	@echo "make update-requirements  Update requirements.txt"
	@echo "make docker-build         Build Docker image"
	@echo "make docker-test          Test Docker image"