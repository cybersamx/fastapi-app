### Variables ###

COMPOSE_DEV  = docker compose -f docker-compose.yaml
COMPOSE_TEST = docker compose -f docker-compose.test.yaml
TEST_DB_URL   = postgresql://testuser:testpassword@localhost:5433/testdb

.PHONY: help test test-up test-down test-run lint fmt dev db-migrate db-migrate-dev

help:           ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*##' $(MAKEFILE_LIST) | \
	  awk 'BEGIN{FS=":.*## "}{printf "  \033[36m%-20s\033[0m %s\n",$$1,$$2}'


### Tests ###

# Test cycle: start db → run tests → stop db
test: test-up test-run test-down

test-up:        ## Start the test Postgres container and wait until healthy
	$(COMPOSE_TEST) up -d --wait
	@echo "✓ Test database is ready"

test-run:       ## Run pytest against the test Postgres (DB must be running)
	TEST_DATABASE_URL=$(TEST_DB_URL) uv run pytest $(ARGS)

test-down:      ## Stop and remove the test Postgres container + volume
	$(COMPOSE_TEST) down -v

test-watch:     ## Re-run tests on file changes (requires entr: brew install entr)
	find app db tests -name '*.py' -o -name '*.sql' | entr -c make test-run


### Dev ###

dev:            ## Start the full development stack (app + postgres + hot-reload)
	$(COMPOSE_DEV) up

dev-down:		## Stop and remove the dev postgres container, dev fastapi dev server, and volumes
	$(COMPOSE_DEV) down -v

### Lint ###

lint:           ## Run ruff linter
	uv run ruff check .

fmt:            ## Run ruff formatter
	uv run ruff format .
