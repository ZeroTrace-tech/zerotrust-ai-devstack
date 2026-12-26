# 🤝 Guía de Contribución — AegisCode AI

<div align="center">

**Gracias por tu interés en contribuir** 🎉

Este documento te guiará en el proceso de contribuir al proyecto.

</div>

---

## 📜 Código de Conducta

Este proyecto adopta el **[Contributor Covenant Code of Conduct](https://www.contributor-covenant.org/version/2/1/code_of_conduct/)**. Al participar, aceptas cumplir con sus estándares.

### Principios básicos

- 🤝 **Respeto** — Trata a todos con dignidad
- 💬 **Comunicación clara** — Sé constructivo en tus comentarios
- 🎯 **Enfoque técnico** — Critica el código, no a las personas
- 🌍 **Inclusión** — Bienvenidas todas las experiencias y niveles

---

## 🚀 ¿Cómo puedo contribuir?

### 1. 🐛 Reportar Bugs

Abre un **Bug Report** usando la plantilla correspondiente. Incluye:

- Descripción clara del problema
- Pasos para reproducir
- Entorno (OS, Docker version, Python version)
- Logs relevantes
- Comportamiento esperado vs. actual

### 2. 💡 Sugerir Mejoras

Abre un **Feature Request** describiendo:

- El problema que resuelve
- La solución propuesta
- Alternativas consideradas
- Impacto en seguridad/performance

### 3. 📝 Mejorar Documentación

Las contribuciones a la documentación son **tan valiosas** como las de código:

- Corregir errores tipográficos
- Mejorar ejemplos
- Traducir a otros idiomas
- Agregar tutoriales

### 4. 💻 Contribuir Código

Sigue el flujo descrito abajo 👇

---

## 🔄 Flujo de Trabajo Git

### 1. Fork el repositorio

```bash
# Clona tu fork
git clone https://github.com/TU-USUARIO/zerotrust-ai-devstack.git
cd zerotrust-ai-devstack

# Agrega el upstream
git remote add upstream https://github.com/ORIGINAL-OWNER/zerotrust-ai-devstack.git
```

### 2. Crea una rama feature

```bash
# Sincroniza con upstream
git checkout main
git pull upstream main

# Crea tu rama
git checkout -b feat/nombre-descriptivo
```

**Convenciones de nombres de ramas:**

| Tipo       | Prefijo     | Ejemplo                       |
|------------|-------------|-------------------------------|
| Feature    | `feat/`     | `feat/add-rag-support`        |
| Bugfix     | `fix/`      | `fix/memory-leak-inference`   |
| Docs       | `docs/`     | `docs/update-readme`          |
| Refactor   | `refactor/` | `refactor/auth-module`        |
| Test       | `test/`     | `test/gateway-integration`    |
| Security   | `security/` | `security/fix-xss-frontend`   |
| Chore      | `chore/`    | `chore/update-dependencies`   |

### 3. Desarrolla tus cambios

```bash
# Trabaja en tus cambios
# ...

# Commits atómicos y descriptivos
git add .
git commit -m "feat(auth): add JWT refresh token support"
```

### 4. Sincroniza y sube

```bash
# Rebase con upstream
git fetch upstream
git rebase upstream/main

# Sube tu rama
git push origin feat/nombre-descriptivo
```

### 5. Abre un Pull Request

Desde GitHub, abre un PR hacia la rama `main` del repositorio original.

---

## 📝 Convenciones de Commits

Usamos **[Conventional Commits](https://www.conventionalcommits.org/)** v1.0.0:

```
<tipo>(<alcance>): <descripción corta>

[cuerpo opcional]

[footer opcional]
```

### Tipos permitidos

| Tipo         | Descripción                                  |
|--------------|----------------------------------------------|
| `feat`       | Nueva funcionalidad                          |
| `fix`        | Corrección de bug                            |
| `docs`       | Cambios solo en documentación                |
| `style`      | Formato (espacios, comas, etc.)              |
| `refactor`   | Refactorización sin cambiar funcionalidad    |
| `perf`       | Mejoras de performance                       |
| `test`       | Agregar o corregir tests                     |
| `build`      | Cambios en sistema de build o dependencias   |
| `ci`         | Cambios en configuración CI/CD               |
| `chore`      | Otras tareas de mantenimiento                |
| `revert`     | Revertir un commit                           |
| `security`   | Parches de seguridad                         |

### Ejemplos

```bash
feat(ai-core): add streaming support for completions
fix(gateway): resolve JWT validation bypass
docs(readme): update installation instructions
perf(inference): reduce memory footprint by 15%
security(auth): patch timing attack in login endpoint
```

### Alcances permitidos

- `ai-core` — Motor de inferencia
- `gateway` — API Gateway
- `auth` — Servicio de autenticación
- `code-analysis` — Análisis estático
- `frontend` — Interfaz web
- `docker` — Configuración Docker
- `ansible` — Playbooks de hardening
- `docs` — Documentación
- `ci` — Integración continua

---

## 💻 Estándares de Código

### Python

- **Version:** Python 3.11+
- **Linter:** `ruff` (reemplaza flake8, isort, black)
- **Tipado:** `mypy --strict` (obligatorio)
- **Formato:** `black` con línea de 100 caracteres
- **Imports:** `isort` con perfil black

```bash
# Verificar calidad
make lint
make typecheck

# Formatear
make format
```

### Docker

- **Linter:** `hadolint`
- **Seguridad:** `trivy` (escaneo de vulnerabilidades)
- **Base:** Imágenes slim/alpine oficiales
- **Usuario:** Siempre non-root (UID ≥ 10000)

### Bash

- **Linter:** `shellcheck`
- **Formato:** `shfmt`
- **Modo:** `set -euo pipefail` en todos los scripts

### HTML/CSS/JS

- **HTML:** Validación W3C
- **CSS:** BEM naming convention
- **JS:** Vanilla JS, sin frameworks, strict mode

---

## 🧪 Tests

**Toda contribución debe incluir tests.**

### Tipos de tests requeridos

| Tipo          | Herramienta   | Cobertura mínima |
|---------------|---------------|------------------|
| Unitarios     | `pytest`      | 80%              |
| Integración   | `pytest`      | 70%              |
| Seguridad     | `bandit`      | 0 vulnerabilidades high/critical |
| E2E           | `playwright`  | Flujos críticos  |
| Performance   | `locust`/`k6` | Sin regresión    |

```bash
# Ejecutar todos los tests
make test

# Solo tests unitarios con coverage
make test-unit-coverage

# Tests de seguridad
make test-security
```

---

## 📋 Checklist de Pull Request

Antes de abrir tu PR, verifica:

- [ ] El código sigue las convenciones del proyecto
- [ ] Los commits siguen Conventional Commits
- [ ] Los tests pasan localmente (`make test`)
- [ ] La cobertura no disminuye (≥80%)
- [ ] No hay vulnerabilidades nuevas (`make test-security`)
- [ ] La documentación está actualizada
- [ ] El CHANGELOG.md fue actualizado (si aplica)
- [ ] El código está tipado (`mypy --strict` sin errores)
- [ ] No hay credenciales o secretos en el código
- [ ] Los Dockerfiles pasan `hadolint` y `trivy`

---

## 🔍 Proceso de Revisión

1. **Auto-review** — Revisa tu propio PR antes de solicitar revisión
2. **CI/CD** — Los checks automáticos deben pasar
3. **Mantenedor** — Al menos 1 maintainer debe aprobar
4. **Security review** — Requerido para cambios en auth, crypto, red
5. **Merge** — Solo via squash merge para historial limpio

### Criterios de aprobación

- ✅ Código limpio y legible
- ✅ Tests adecuados
- ✅ Documentación actualizada
- ✅ Sin problemas de seguridad
- ✅ Performance no degradada
- ✅ Cumple ISO 27001 (si aplica)

---

## 🏗️ Configuración del Entorno de Desarrollo

```bash
# Clonar y configurar
git clone https://github.com/TU-USUARIO/zerotrust-ai-devstack.git
cd zerotrust-ai-devstack

# Setup inicial
make setup

# Modo desarrollo con VS Code
make dev

# Verificar que todo funciona
make test
```

---

## 📞 ¿Necesitas ayuda?

- 💬 **Discussions:** [GitHub Discussions](https://github.com/TU-USUARIO/zerotrust-ai-devstack/discussions)
- 🐛 **Issues:** [GitHub Issues](https://github.com/TU-USUARIO/zerotrust-ai-devstack/issues)
- 📧 **Email:** [maintainer@tudominio.com](mailto:maintainer@tudominio.com)

---

<div align="center">

**¡Gracias por contribuir a hacer la IA más segura y accesible!** 🛡️🚀

*Cada contribución, por pequeña que sea, hace la diferencia.*

</div>
