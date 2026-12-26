# 🔐 Security Policy

<div align="center">

**AegisCode AI — Zero-Trust Local AI DevStack**

*Seguridad primero. Siempre.*

</div>

---

## 📋 Versiones Soportadas

Actualmente brindamos soporte de seguridad para las siguientes versiones del proyecto:

| Versión | Soporte            | Estado         |
|---------|--------------------|----------------|
| 1.1.x   | ✅ Soporte activo  | Estable        |
| 1.0.x   | ⚠️ Soporte limitado | Mantenimiento  |
| < 1.0   | ❌ Sin soporte     | Obsoleto       |

> **Recomendación:** Siempre actualiza a la última versión estable para recibir parches de seguridad.

---

## 🛡️ Postura de Seguridad del Proyecto

AegisCode AI fue diseñado bajo el principio **"Security by Design"** con los siguientes controles implementados:

- ✅ **Zero-Trust Architecture** — Aislamiento total de contenedores
- ✅ **Cumplimiento ISO 27001** — Controles A.8, A.9, A.10, A.12, A.13, A.14
- ✅ **IA 100% Offline** — Sin telemetría, sin conexiones externas
- ✅ **Hardening automatizado** — Seccomp, AppArmor, cap_drop: ALL
- ✅ **Observabilidad** — Loki + Promtail + auditd
- ✅ **Integridad verificada** — SHA256 checksum de modelos y binarios

---

## 🐛 Reportar una Vulnerabilidad

**⚠️ NO abras un issue público para vulnerabilidades críticas o sensibles.**

### Proceso de Divulgación Responsable

1. **Envía un correo** a: **[security@tudominio.com](mailto:security@tudominio.com)**
2. **Incluye en el correo:**
   - Descripción detallada de la vulnerabilidad
   - Pasos para reproducir (PoC si es posible)
   - Impacto potencial estimado
   - Versión afectada
   - Tus datos de contacto (opcional, para reconocimiento)
3. **Si tienes clave PGP**, cifra el reporte con nuestra clave pública:
   ```
   Key ID: 0xXXXXXXXXXXXXXXXX
   Fingerprint: XXXX XXXX XXXX XXXX XXXX  XXXX XXXX XXXX XXXX XXXX
   ```
   Descarga la clave desde: [keys.openpgp.org](https://keys.openpgp.org)

---

## ⏱️ Timeline de Respuesta

Nos comprometemos a los siguientes tiempos de respuesta:

| Fase                          | Tiempo máximo |
|-------------------------------|---------------|
| **Confirmación de recepción** | 48 horas      |
| **Análisis inicial**          | 7 días        |
| **Plan de remediación**       | 14 días       |
| **Parche disponible**         | 30 días       |
| **Divulgación pública**       | 90 días (o antes con acuerdo mutuo) |

---

## 🏆 Reconocimiento

Agradecemos profundamente a los investigadores de seguridad que nos ayudan a mejorar. Si reportas una vulnerabilidad válida:

- ✅ Serás reconocido en nuestro **[Hall of Fame](./SECURITY_HALL_OF_FAME.md)** (con tu permiso)
- ✅ Mención en las notas de la versión del parche
- ✅ Agradecimiento público en redes sociales del proyecto (opcional)

---

## 🚫 Lo que NO consideramos vulnerabilidades

- Problemas de configuración del usuario final
- Vulnerabilidades en dependencias de terceros (repórtalas directamente al mantenedor upstream)
- Ataques de denegación de servicio (DoS) en instancias auto-hospedadas
- Problemas de spam o ingeniería social
- Vulnerabilidades en versiones no soportadas

---

## 🔍 Auditorías Externas

El proyecto se somete periódicamente a auditorías de seguridad:

- [ ] Análisis SAST con **Semgrep**
- [ ] Análisis DAST con **OWASP ZAP**
- [ ] Escaneo de contenedores con **Trivy**
- [ ] Revisión de dependencias con **Safety** y **Dependabot**
- [ ] Pentesting manual trimestral

---

## 📞 Contacto de Emergencia

Para incidentes de seguridad **críticos y activos**:

- **Email:** [security@tudominio.com](mailto:security@tudominio.com)
- **Signal/Telegram:** [@tu_usuario_seguridad](https://signal.me)
- **PGP Key:** Disponible en servidores públicos

---

<div align="center">

*La seguridad es un proceso, no un producto. — Bruce Schneier*

**Gracias por ayudar a mantener AegisCode AI seguro para todos.** 🛡️

</div>
