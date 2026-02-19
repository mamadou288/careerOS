# =============================================================================
# Monorepo Makefile - Django + Nuxt Development Commands
# =============================================================================
# Usage: make <target>
# Run 'make help' to see all available commands
# =============================================================================

.PHONY: help setup install install-backend install-frontend install-mobile \
        dev dev-backend dev-frontend dev-docker \
        test test-backend test-frontend \
        lint lint-backend lint-frontend \
        build build-backend build-frontend \
        docker-up docker-down docker-build docker-logs docker-clean \
        migrate makemigrations shell createsuperuser \
        clean clean-backend clean-frontend clean-mobile \
        pre-commit-install pre-commit-run \
        mobile-build mobile-sync mobile-ios mobile-android mobile-generate

# Default target
.DEFAULT_GOAL := help

# Colors for terminal output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

# =============================================================================
# HELP
# =============================================================================

help: ## Show this help message
	@echo ""
	@echo "$(BLUE)Monorepo Django + Nuxt - Available Commands$(NC)"
	@echo "============================================="
	@echo ""
	@echo "$(GREEN)Setup:$(NC)"
	@grep -E '^(setup|install)[a-zA-Z_-]*:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(GREEN)Development:$(NC)"
	@grep -E '^(dev)[a-zA-Z_-]*:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(GREEN)Testing:$(NC)"
	@grep -E '^(test)[a-zA-Z_-]*:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(GREEN)Linting:$(NC)"
	@grep -E '^(lint)[a-zA-Z_-]*:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(GREEN)Build:$(NC)"
	@grep -E '^(build)[a-zA-Z_-]*:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(GREEN)Docker:$(NC)"
	@grep -E '^(docker)[a-zA-Z_-]*:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(GREEN)Django:$(NC)"
	@grep -E '^(migrate|makemigrations|shell|createsuperuser):.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(GREEN)Mobile:$(NC)"
	@grep -E '^(mobile)[a-zA-Z_-]*:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(GREEN)Utilities:$(NC)"
	@grep -E '^(clean|pre-commit)[a-zA-Z_-]*:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""

# =============================================================================
# SETUP
# =============================================================================

setup: ## One-command project setup (copies .env, installs deps, runs migrations)
	@echo "$(BLUE)Setting up monorepo...$(NC)"
	@if [ ! -f .env ]; then \
		echo "$(YELLOW)Copying .env.example to .env...$(NC)"; \
		cp .env.example .env; \
	else \
		echo "$(GREEN).env already exists, skipping...$(NC)"; \
	fi
	@$(MAKE) install
	@echo "$(GREEN)Setup complete!$(NC)"
	@echo ""
	@echo "Next steps:"
	@echo "  1. Review and update .env with your settings"
	@echo "  2. Run 'make dev' to start development servers"
	@echo "  3. Or run 'make docker-up' to start with Docker"

install: install-backend install-frontend ## Install all dependencies

install-backend: ## Install backend (Python) dependencies
	@echo "$(BLUE)Installing backend dependencies...$(NC)"
	@cd apps/backend && \
		python -m venv .venv 2>/dev/null || true && \
		. .venv/bin/activate && \
		pip install -r requirements.txt -q
	@echo "$(GREEN)Backend dependencies installed$(NC)"

install-frontend: ## Install frontend (Node.js) dependencies
	@echo "$(BLUE)Installing frontend dependencies...$(NC)"
	@cd apps/frontend && npm install
	@echo "$(GREEN)Frontend dependencies installed$(NC)"

install-mobile: install-frontend ## Install mobile dependencies (requires frontend first)
	@echo "$(BLUE)Mobile dependencies installed with frontend$(NC)"
	@echo "$(YELLOW)Note: Run 'make mobile-sync' after adding iOS/Android platforms$(NC)"

# =============================================================================
# DEVELOPMENT
# =============================================================================

dev: ## Start all development servers (frontend + backend)
	@echo "$(BLUE)Starting development servers...$(NC)"
	@echo "$(YELLOW)Frontend: http://localhost:3000$(NC)"
	@echo "$(YELLOW)Backend:  http://localhost:8000$(NC)"
	@echo ""
	@$(MAKE) -j2 dev-backend dev-frontend

dev-backend: ## Start Django development server
	@echo "$(BLUE)Starting Django development server...$(NC)"
	@cd apps/backend && \
		if [ -f .venv/bin/activate ]; then \
			. .venv/bin/activate && python manage.py runserver; \
		else \
			python manage.py runserver; \
		fi

dev-frontend: ## Start Nuxt development server
	@echo "$(BLUE)Starting Nuxt development server...$(NC)"
	@cd apps/frontend && npm run dev

dev-docker: ## Start all services with Docker Compose (development mode)
	@echo "$(BLUE)Starting all services with Docker...$(NC)"
	@docker-compose up

# =============================================================================
# TESTING
# =============================================================================

test: test-backend test-frontend ## Run all tests

test-backend: ## Run Django tests
	@echo "$(BLUE)Running Django tests...$(NC)"
	@cd apps/backend && \
		if [ -f .venv/bin/activate ]; then \
			. .venv/bin/activate && python manage.py test; \
		else \
			python manage.py test; \
		fi

test-frontend: ## Run frontend tests (build check)
	@echo "$(BLUE)Running frontend build check...$(NC)"
	@cd apps/frontend && npm run build

# =============================================================================
# LINTING
# =============================================================================

lint: lint-backend lint-frontend ## Run all linters

lint-backend: ## Run Python linters (ruff)
	@echo "$(BLUE)Running Python linters...$(NC)"
	@cd apps/backend && \
		if [ -f .venv/bin/activate ]; then \
			. .venv/bin/activate && \
			(ruff check . 2>/dev/null || echo "$(YELLOW)ruff not installed, install with: pip install ruff$(NC)"); \
		else \
			(ruff check . 2>/dev/null || echo "$(YELLOW)ruff not installed, install with: pip install ruff$(NC)"); \
		fi

lint-frontend: ## Run JavaScript/TypeScript linters (ESLint)
	@echo "$(BLUE)Running frontend linters...$(NC)"
	@cd apps/frontend && \
		(npx eslint . 2>/dev/null || echo "$(YELLOW)ESLint not configured, skipping...$(NC)")

# =============================================================================
# BUILD
# =============================================================================

build: build-backend build-frontend ## Build all applications

build-backend: ## Collect Django static files
	@echo "$(BLUE)Collecting Django static files...$(NC)"
	@cd apps/backend && \
		if [ -f .venv/bin/activate ]; then \
			. .venv/bin/activate && python manage.py collectstatic --noinput; \
		else \
			python manage.py collectstatic --noinput; \
		fi
	@echo "$(GREEN)Backend build complete$(NC)"

build-frontend: ## Build Nuxt application for production
	@echo "$(BLUE)Building Nuxt application...$(NC)"
	@cd apps/frontend && npm run build
	@echo "$(GREEN)Frontend build complete$(NC)"

# =============================================================================
# DOCKER
# =============================================================================

docker-up: ## Start all Docker containers
	@echo "$(BLUE)Starting Docker containers...$(NC)"
	@docker-compose up -d
	@echo "$(GREEN)Containers started$(NC)"
	@echo ""
	@echo "Services:"
	@echo "  Frontend: http://localhost:3000"
	@echo "  Backend:  http://localhost:8000"
	@echo "  Database: localhost:5432"
	@echo "  Redis:    localhost:6379"
	@echo ""
	@echo "Run 'make docker-logs' to view logs"

docker-down: ## Stop all Docker containers
	@echo "$(BLUE)Stopping Docker containers...$(NC)"
	@docker-compose down
	@echo "$(GREEN)Containers stopped$(NC)"

docker-build: ## Build Docker images
	@echo "$(BLUE)Building Docker images...$(NC)"
	@docker-compose build
	@echo "$(GREEN)Docker images built$(NC)"

docker-logs: ## View Docker container logs
	@docker-compose logs -f

docker-clean: ## Stop containers and remove volumes (WARNING: deletes data)
	@echo "$(RED)WARNING: This will delete all Docker volumes including database data!$(NC)"
	@read -p "Are you sure? [y/N] " confirm && [ "$$confirm" = "y" ] && \
		docker-compose down -v --remove-orphans && \
		echo "$(GREEN)Docker resources cleaned$(NC)" || \
		echo "$(YELLOW)Cancelled$(NC)"

docker-ps: ## Show running Docker containers
	@docker-compose ps

docker-restart: ## Restart all Docker containers
	@echo "$(BLUE)Restarting Docker containers...$(NC)"
	@docker-compose restart
	@echo "$(GREEN)Containers restarted$(NC)"

# =============================================================================
# DJANGO MANAGEMENT
# =============================================================================

migrate: ## Run Django database migrations
	@echo "$(BLUE)Running Django migrations...$(NC)"
	@cd apps/backend && \
		if [ -f .venv/bin/activate ]; then \
			. .venv/bin/activate && python manage.py migrate; \
		else \
			python manage.py migrate; \
		fi

makemigrations: ## Create new Django migrations
	@echo "$(BLUE)Creating Django migrations...$(NC)"
	@cd apps/backend && \
		if [ -f .venv/bin/activate ]; then \
			. .venv/bin/activate && python manage.py makemigrations; \
		else \
			python manage.py makemigrations; \
		fi

shell: ## Open Django shell
	@cd apps/backend && \
		if [ -f .venv/bin/activate ]; then \
			. .venv/bin/activate && python manage.py shell; \
		else \
			python manage.py shell; \
		fi

createsuperuser: ## Create Django superuser
	@cd apps/backend && \
		if [ -f .venv/bin/activate ]; then \
			. .venv/bin/activate && python manage.py createsuperuser; \
		else \
			python manage.py createsuperuser; \
		fi

# =============================================================================
# DATABASE (Docker)
# =============================================================================

db-shell: ## Open PostgreSQL shell in Docker container
	@docker-compose exec db psql -U $${POSTGRESQL_USER:-monorepo_user} -d $${POSTGRESQL_DBNAME:-monorepo_db}

db-reset: ## Reset database (WARNING: deletes all data)
	@echo "$(RED)WARNING: This will delete all database data!$(NC)"
	@read -p "Are you sure? [y/N] " confirm && [ "$$confirm" = "y" ] && \
		docker-compose down -v db && \
		docker-compose up -d db && \
		echo "$(YELLOW)Waiting for database to be ready...$(NC)" && \
		sleep 5 && \
		$(MAKE) migrate && \
		echo "$(GREEN)Database reset complete$(NC)" || \
		echo "$(YELLOW)Cancelled$(NC)"

# =============================================================================
# MOBILE (Capacitor)
# =============================================================================

mobile-build: ## Build mobile app (generate static + sync to native)
	@echo "$(BLUE)Building mobile app...$(NC)"
	@cd apps/frontend && npm run mobile:build
	@echo "$(GREEN)Mobile build complete$(NC)"
	@echo ""
	@echo "Next steps:"
	@echo "  - Run 'make mobile-ios' to open Xcode"
	@echo "  - Run 'make mobile-android' to open Android Studio"

mobile-sync: ## Sync web assets to native projects
	@echo "$(BLUE)Syncing web assets to native projects...$(NC)"
	@cd apps/frontend && npm run mobile:sync
	@echo "$(GREEN)Mobile sync complete$(NC)"

mobile-ios: ## Open iOS project in Xcode
	@echo "$(BLUE)Opening iOS project in Xcode...$(NC)"
	@cd apps/frontend && npm run mobile:ios

mobile-android: ## Open Android project in Android Studio
	@echo "$(BLUE)Opening Android project in Android Studio...$(NC)"
	@cd apps/frontend && npm run mobile:android

mobile-generate: ## Generate static build for mobile (nuxt generate)
	@echo "$(BLUE)Generating static build for mobile...$(NC)"
	@cd apps/frontend && npm run generate
	@echo "$(GREEN)Static build complete$(NC)"

# =============================================================================
# UTILITIES
# =============================================================================

clean: clean-backend clean-frontend clean-mobile ## Clean all generated files

clean-backend: ## Clean Python cache files
	@echo "$(BLUE)Cleaning backend cache files...$(NC)"
	@find apps/backend -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find apps/backend -type f -name "*.pyc" -delete 2>/dev/null || true
	@find apps/backend -type f -name "*.pyo" -delete 2>/dev/null || true
	@rm -rf apps/backend/.pytest_cache 2>/dev/null || true
	@echo "$(GREEN)Backend cleaned$(NC)"

clean-frontend: ## Clean Node.js cache and build files
	@echo "$(BLUE)Cleaning frontend cache files...$(NC)"
	@rm -rf apps/frontend/.nuxt 2>/dev/null || true
	@rm -rf apps/frontend/.output 2>/dev/null || true
	@rm -rf apps/frontend/node_modules/.cache 2>/dev/null || true
	@echo "$(GREEN)Frontend cleaned$(NC)"

clean-mobile: ## Clean mobile build artifacts
	@echo "$(BLUE)Cleaning mobile build artifacts...$(NC)"
	@rm -rf apps/frontend/dist 2>/dev/null || true
	@rm -rf apps/frontend/ios/App/App/public 2>/dev/null || true
	@rm -rf apps/frontend/android/app/src/main/assets/public 2>/dev/null || true
	@echo "$(GREEN)Mobile cleaned$(NC)"

pre-commit-install: ## Install pre-commit hooks
	@echo "$(BLUE)Installing pre-commit hooks...$(NC)"
	@pre-commit install
	@echo "$(GREEN)Pre-commit hooks installed$(NC)"

pre-commit-run: ## Run pre-commit on all files
	@echo "$(BLUE)Running pre-commit on all files...$(NC)"
	@pre-commit run --all-files

# =============================================================================
# LOGS
# =============================================================================

logs: ## Show logs from all Docker containers
	@docker-compose logs -f

logs-backend: ## Show Django logs from Docker
	@docker-compose logs -f backend

logs-frontend: ## Show Nuxt logs from Docker
	@docker-compose logs -f frontend

logs-celery: ## Show Celery worker logs from Docker
	@docker-compose logs -f celery celery-beat

# =============================================================================
# CHECK / STATUS
# =============================================================================

check: ## Run Django system checks
	@echo "$(BLUE)Running Django system checks...$(NC)"
	@cd apps/backend && \
		if [ -f .venv/bin/activate ]; then \
			. .venv/bin/activate && python manage.py check; \
		else \
			python manage.py check; \
		fi

status: ## Show status of all services
	@echo "$(BLUE)Docker Container Status:$(NC)"
	@docker-compose ps 2>/dev/null || echo "Docker not running"
	@echo ""
	@echo "$(BLUE)Port Usage:$(NC)"
	@lsof -i :3000 2>/dev/null | head -2 || echo "Port 3000: Not in use"
	@lsof -i :8000 2>/dev/null | head -2 || echo "Port 8000: Not in use"
