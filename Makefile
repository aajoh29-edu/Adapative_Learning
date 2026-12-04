SHELL := /bin/sh

COMPOSE := docker compose
TEST_COMPOSE := docker compose -f compose.test.yaml
PRODUCTION_COMPOSE := docker compose -f compose.production.yaml -f compose.local-mail.yaml
RUN_BUILD_FLAG := $(if $(filter 1,$(NO_BUILD)),--no-build,--build)
CLEAN_IMAGE := node:22-bookworm-slim@sha256:e9f565d32859f0cbfb52125eafe8be39390f24dac302dc3cdf566e8ba3ab21ee

.PHONY: up down build seed train e2e test audit clean logs prod prod-e2e prod-seed-attempts setup

up:
	$(COMPOSE) up --build -d db migrate backend frontend

down:
	$(COMPOSE) down --remove-orphans

build:
	$(COMPOSE) --profile seed --profile ml build
	$(TEST_COMPOSE) build e2e backend-test frontend-test backend-audit frontend-audit
	PROD_POSTGRES_PASSWORD=$${PROD_POSTGRES_PASSWORD:-build-placeholder} $(PRODUCTION_COMPOSE) build

seed:
	$(COMPOSE) --profile seed run --rm seed

train:
	$(COMPOSE) --profile ml run --rm train

e2e:
	@set -eu; \
	trap '$(TEST_COMPOSE) down --remove-orphans --volumes >/dev/null 2>&1 || true' EXIT; \
	$(TEST_COMPOSE) run --build --rm e2e

test:
	@set -eu; \
	trap '$(TEST_COMPOSE) down --remove-orphans --volumes >/dev/null 2>&1 || true' EXIT; \
	$(TEST_COMPOSE) run --build --rm backend-test; \
	$(TEST_COMPOSE) run --build --rm e2e; \
	$(TEST_COMPOSE) run --build --rm frontend-test

audit:
	@set -eu; \
	trap '$(TEST_COMPOSE) down --remove-orphans --volumes >/dev/null 2>&1 || true' EXIT; \
	$(TEST_COMPOSE) run --build --rm frontend-audit; \
	$(TEST_COMPOSE) run --build --rm backend-audit

clean:
	docker compose -p readquest down --remove-orphans --volumes
	$(COMPOSE) down --remove-orphans --volumes
	$(TEST_COMPOSE) down --remove-orphans --volumes
	PROD_POSTGRES_PASSWORD=$${PROD_POSTGRES_PASSWORD:-clean-placeholder} $(PRODUCTION_COMPOSE) down --remove-orphans --volumes
	docker run --rm -v "$$(pwd):/workspace" -w /workspace $(CLEAN_IMAGE) sh -c 'rm -rf dist server.js'

logs:
	@status=0; \
	$(COMPOSE) logs --follow || status=$$?; \
	[ "$$status" -eq 0 ] || [ "$$status" -eq 130 ]

prod:
	## Stop dev and start production stack (NO_BUILD=1 to skip build)
	$(COMPOSE) down --remove-orphans
	$(PRODUCTION_COMPOSE) up $(RUN_BUILD_FLAG) -d --wait --remove-orphans db migrate backend frontend mailpit

prod-e2e: ## Start the local production stack with Mailpit and seed the demo curriculum
	$(PRODUCTION_COMPOSE) up $(RUN_BUILD_FLAG) -d --wait --remove-orphans db migrate backend frontend mailpit
	$(PRODUCTION_COMPOSE) exec -T backend python -m app.seeds.demo

prod-seed-attempts: ## Add simulated attempts to learners in local production Compose
	$(PRODUCTION_COMPOSE) exec -T backend python - < backend/app/seeds/seed_attempts.py

setup: up ## Start dev stack, seed demo data, and train ML models
	$(MAKE) seed
	$(MAKE) train
