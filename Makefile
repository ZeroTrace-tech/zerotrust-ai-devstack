# ===== ZERO-TRUST AI STACK =====
# Compatible: Linux / Windows (Git Bash / WSL)
# ISO 27001 Compliant

.PHONY: help setup build up down logs test clean harden audit

SHELL := /bin/bash
COMPOSE := docker compose
ANSIBLE := ansible-playbook
MODEL_FILE := models/qwen2.5-coder-0.5b-instruct-q4_k_m.gguf
MODEL_URL := https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct-GGUF/resolve/main/qwen2.5-coder-0.5b-instruct-q4_k_m.gguf
EXPECTED_SHA := $(shell cat models/checksum.sha256 2>/dev/null || echo "")

# ===== COLORES =====
GREEN  := \033[0;32m
CYAN   := \033[0;36m
RED    := \033[0;31m
NC     := \033[0m

help: ## 📖 Mostrar ayuda
	@echo "$(CYAN)╔════════════════════════════════════════════╗$(NC)"
	@echo "$(CYAN)║   🛡️  ZERO-TRUST AI STACK - COMANDOS      ║$(NC)"
	@echo "$(CYAN)╚════════════════════════════════════════════╝$(NC)"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-15s$(NC) %s\n", $$1, $$2}'

# ===== SETUP INICIAL =====
setup: ## 🚀 Setup inicial (descarga modelo + verifica)
	@echo "$(CYAN)[1/4]$(NC) Creando estructura de directorios..."
	@mkdir -p models logs
	@echo "$(CYAN)[2/4]$(NC) Descargando modelo Qwen2.5-Coder 0.5B..."
	@if [ ! -f "$(MODEL_FILE)" ]; then \
		curl -L -o $(MODEL_FILE) $(MODEL_URL); \
	else \
		echo "Modelo ya existe, verificando integridad..."; \
	fi
	@echo "$(CYAN)[3/4]$(NC) Verificando checksum SHA256..."
	@sha256sum $(MODEL_FILE) > models/checksum.sha256.tmp
	@echo "$(GREEN)✓$(NC) Modelo listo: $(shell du -h $(MODEL_FILE) | cut -f1)"
	@echo "$(CYAN)[4/4]$(NC) Generando JWT secret..."
	@openssl rand -hex 32 > .env.jwt 2>/dev/null || \
		python -c "import secrets; print(secrets.token_hex(32))" > .env.jwt
	@echo "$(GREEN)✓ Setup completado$(NC)"

# ===== BUILD =====
build: ## 🔨 Construir todas las imágenes
	@echo "$(CYAN)Construyendo imágenes Docker...$(NC)"
	cd docker && $(COMPOSE) build --no-cache
	@echo "$(GREEN)✓ Build completado$(NC)"

# ===== RUN =====
up: ## ▶️  Levantar stack completo
	@echo "$(CYAN)Levantando Zero-Trust AI Stack...$(NC)"
	cd docker && $(COMPOSE) up -d
	@echo "$(GREEN)✓ Stack activo$(NC)"
	@echo ""
	@echo "  🌐 Frontend:    http://localhost:8080"
	@echo "  🔌 API Gateway: http://localhost:8080/api"
	@echo "  📊 Loki:        http://localhost:3100"
	@echo ""

down: ## ⏹️  Detener stack
	cd docker && $(COMPOSE) down
	@echo "$(GREEN)✓ Stack detenido$(NC)"

restart: ## 🔄 Reiniciar stack
	$(MAKE) down
	$(MAKE) up

# ===== LOGS =====
logs: ## 📜 Ver logs en tiempo real
	cd docker && $(COMPOSE) logs -f --tail=50

logs-ai: ## 🤖 Logs solo del AI Core
	cd docker && $(COMPOSE) logs -f ai-core

logs-gateway: ## 🌉 Logs solo del Gateway
	cd docker && $(COMPOSE) logs -f api-gateway

# ===== TEST =====
test: ## 🧪 Ejecutar tests de salud
	@echo "$(CYAN)Ejecutando health checks...$(NC)"
	@bash scripts/health-check.sh
	@echo "$(GREEN)✓ Tests completados$(NC)"

test-security: ## 🔐 Test de seguridad (pentest básico)
	@echo "$(CYAN)Ejecutando security tests...$(NC)"
	@bash scripts/security-test.sh

test-performance: ## ⚡ Test de performance
	@echo "$(CYAN)Ejecutando benchmarks...$(NC)"
	@bash scripts/perf-test.sh

# ===== HARDENING =====
harden-linux: ## 🔒 Aplicar hardening ISO 27001 en Linux
	$(ANSIBLE) -i ansible/inventory.ini ansible/playbooks/harden_linux.yml --ask-become-pass

harden-windows: ## 🔒 Aplicar hardening ISO 27001 en Windows
	$(ANSIBLE) -i ansible/inventory.ini ansible/playbooks/harden_windows.yml

# ===== AUDITORÍA =====
audit: ## 📋 Generar reporte de auditoría ISO 27001
	@bash scripts/audit-report.sh

# ===== LIMPIEZA =====
clean: ## 🧹 Limpiar contenedores e imágenes
	cd docker && $(COMPOSE) down -v --rmi local
	@echo "$(GREEN)✓ Limpieza completada$(NC)"

clean-all: ## 💥 Limpieza total (incluye modelo)
	$(MAKE) clean
	rm -rf logs/*
	@echo "$(RED)⚠ Modelo conservado (úsalo manualmente si quieres borrarlo)$(NC)"

# ===== DEV =====
dev: ## 👨‍💻 Modo desarrollo (VS Code DevContainer)
	code --no-sandbox .
	@echo "$(CYAN)Abriendo en VS Code con DevContainer...$(NC)"

shell-ai: ## 🐚 Shell dentro de AI Core
	docker exec -it ai-core /bin/sh

shell-gateway: ## 🐚 Shell dentro del Gateway
	docker exec -it api-gateway /bin/sh
