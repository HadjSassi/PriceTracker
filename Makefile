COMPOSE_FILE := docker-base/docker-compose.yml
APP_SERVICE := app

.PHONY: install run stop down cli ps lint test

install:
	mkdir -p core/data core/runtime
	python -m pip install --upgrade pip
	python -m pip install -r docker-base/requirements.txt
	python -m playwright install chromium

run:
	docker compose -f $(COMPOSE_FILE) up --build -d

stop:
	docker compose -f $(COMPOSE_FILE) stop

down:
	docker compose -f $(COMPOSE_FILE) down --remove-orphans

cli:
	docker compose -f $(COMPOSE_FILE) exec $(APP_SERVICE) bash

ps:
	docker compose -f $(COMPOSE_FILE) ps

lint:
	PYTHONPATH=core/src python -m ruff check core/src core/tests

test:
	PYTHONPATH=core/src python -m pytest core/tests


