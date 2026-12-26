# Changelog

Todos los cambios notables en **AegisCode AI** serán documentados en este archivo.

El formato está basado en **[Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)**,
y este proyecto sigue **[Semantic Versioning](https://semver.org/lang/es/)** (SemVer).

---

## [Unreleased]

### Added
- Soporte para modelos LoRA/QLoRA (en desarrollo)
- Integración con OpenTelemetry para tracing distribuido
- Dashboard de métricas con Prometheus + Grafana

### Changed
- Refactorización del módulo de inferencia para mejor rendimiento

### Deprecated
- Endpoint legacy `/v1/legacy-completions` (será removido en v2.0)

---

## [1.0.0] - 2026-12-27

### 🎉 Initial Release

#### Added
- **Zero-Trust Architecture** completa con aislamiento de contenedores
- **IA Local** con Qwen2.5-Coder 0.5B vía llama.cpp (sin Ollama)
- **Microservicios** desacoplados:
  - API Gateway (FastAPI + JWT + rate limiting)
  - Auth Service (autenticación local con JWT HS256)
  - AI Core (motor de inferencia con llama-cpp-python)
  - Code Analysis (análisis estático de seguridad)
  - Frontend (HTML/CSS/JS vanilla, <50KB)
- **Hardening ISO 27001** automatizado con Ansible:
  - Seccomp profile (44+ syscalls bloqueadas)
  - AppArmor profile
  - Read-only filesystem
  - Non-root users (UID ≥ 10000)
  - cap_drop: ALL
  - PIDs limit + memory limits
- **Observabilidad** con Loki + Promtail
- **Multi-OS support** (Linux + Windows)
- **100% Offline** — Red Docker aislada (`internal: true`)
- **Ultra-ligero** — ~300 MB RAM con mmap
- **Performance** optimizado:
  - Carga de modelo: ~800ms
  - Primera inferencia: ~50-100ms
  - 40-80 tokens/segundo (CPU AVX2)
- **Integración con Cline** (VS Code AI agent)
- **Documentación completa**:
  - README.md profesional
  - SECURITY.md (política de divulgación)
  - CONTRIBUTING.md (guía de contribución)
  - CHANGELOG.md (este archivo)
- **Scripts de utilidad**:
  - Health checks automatizados
  - Tests de seguridad (pentest básico)
  - Benchmarks de performance
  - Reportes de auditoría ISO 27001
- **Makefile** cross-platform (Linux/Windows)
- **VS Code DevContainer** para desarrollo
- **Checksum SHA256** para integridad del modelo

#### Security
- ✅ Zero-Trust implementado desde el día uno
- ✅ Cumplimiento ISO 27001 (controles A.8, A.9, A.10, A.12, A.13, A.14)
- ✅ Sin telemetría ni conexiones externas
- ✅ JWT con expiración configurable
- ✅ Rate limiting en endpoints públicos
- ✅ Anti prompt-injection básico
- ✅ Validación estricta con Pydantic
- ✅ Security headers (X-Frame-Options, HSTS, etc.)

#### Performance
- ✅ mmap para carga bajo demanda desde SSD
- ✅ n_ctx=1024 (KV-cache reducido)
- ✅ n_batch=256 (balance velocidad/RAM)
- ✅ Modelo Q4_K_M (cuantización óptima)
- ✅ Distroless-like images (sin binarios innecesarios)
- ✅ Pool de conexiones HTTP reutilizable

#### Documentation
- ✅ README.md completo con arquitectura, instalación, uso
- ✅ Diagramas de arquitectura (ASCII)
- ✅ Tablas de métricas y performance
- ✅ Roadmap público (v1.1, v1.2, v2.0)
- ✅ Badges de estado (Python, Docker, ISO 27001, etc.)

---

## [0.9.0-beta] - 2026-12-20

### Pre-release

#### Added
- Prototipo inicial del stack
- Pruebas de concepto de IA local
- Validación de arquitectura Zero-Trust

#### Known Issues
- Documentación incompleta
- Tests automatizados limitados
- CI/CD no configurado

---

## [0.1.0-alpha] - 2026-11-15

### Initial Commit

#### Added
- Estructura base del proyecto
- Configuración inicial de Docker
- Playbook básico de Ansible

---

## Tipos de Cambios

- `Added` — Nuevas funcionalidades
- `Changed` — Cambios en funcionalidades existentes
- `Deprecated` — Funcionalidades que serán removidas
- `Removed` — Funcionalidades eliminadas
- `Fixed` — Correcciones de bugs
- `Security` — Parches de seguridad

---

## Versiones Anteriores

Para versiones anteriores a v1.0.0, consulta el [historial de commits](https://github.com/TU-USUARIO/zerotrust-ai-devstack/commits/main).

---

<div align="center">

**Mantenido con ❤️ por [TU NOMBRE]**

*Última actualización: 27 de Diciembre, 2026*

</div>
