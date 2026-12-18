# NovaTech: common tasks. Run `make help` to see them.
.PHONY: help up down seed logs test test-api test-ai test-web build-web

help:            ## Show this help
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-12s %s\n", $$1, $$2}'

up:              ## Build and start the whole stack (web :5173, api :8000, ai :3001)
	@test -f .env || cp .env.example .env
	docker compose up --build -d

down:            ## Stop the stack
	docker compose down

seed:            ## Load demo data (admin@admin.com / customer@novatech.demo, password: password)
	docker compose exec api php artisan db:seed --class=DemoSeeder --force

logs:            ## Follow logs of all services
	docker compose logs -f

test: test-api test-ai test-web ## Run every test suite locally

test-api:        ## Laravel feature tests
	cd apps/api-laravel && php artisan test

test-ai:         ## FastAPI tests
	cd apps/ai-service && python -m pytest -q

test-web:        ## Type-check, lint and build the web app
	cd apps/web && npm run build
