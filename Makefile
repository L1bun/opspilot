.PHONY: install test lint run up down demo tf-fmt

install:
	cd app && pip install -r requirements-dev.txt

test:
	cd app && pytest -q

lint:
	cd app && ruff check .
	terraform fmt -check -recursive infra/terraform

run:
	cd app && uvicorn opspilot.main:app --reload --port 8080

up:
	docker compose up --build -d

down:
	docker compose down

demo:
	./scripts/demo.sh

tf-fmt:
	terraform fmt -recursive infra/terraform
