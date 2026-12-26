#!/usr/bin/env bash
# Reporte de auditoría ISO 27001
set -euo pipefail

REPORT="audit-report-$(date +%Y%m%d-%H%M%S).txt"

{
    echo "═══════════════════════════════════════════════════"
    echo "  AUDITORÍA ISO 27001 - Zero-Trust AI Stack"
    echo "  Fecha: $(date)"
    echo "═══════════════════════════════════════════════════"
    echo ""
    
    echo "[A.8.1] Inventario de activos"
    docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Status}}" 2>/dev/null || echo "  Docker no disponible"
    echo ""
    
    echo "[A.9.1] Control de acceso - Usuarios"
    echo "  Contenedores corriendo como non-root:"
    for c in $(docker ps -q); do
        name=$(docker inspect -f '{{.Name}}' $c | sed 's/\///')
        user=$(docker inspect -f '{{.Config.User}}' $c)
        echo "    - $name: ${user:-root (⚠)}"
    done
    echo ""
    
    echo "[A.12.4] Logs y monitoreo"
    echo "  Loki status:"
    curl -s http://localhost:3100/ready 2>/dev/null && echo " ✓" || echo " ✗"
    echo ""
    
    echo "[A.13.1] Seguridad de red"
    echo "  Puertos expuestos:"
    docker ps --format "{{.Names}}: {{.Ports}}"
    echo ""
    
    echo "[A.14.2] Integridad de modelos"
    if [ -f "models/checksum.sha256" ]; then
        echo "  Checksum registrado:"
        cat models/checksum.sha256
    fi
    echo ""
    
    echo "═══════════════════════════════════════════════════"
    echo "  Fin del reporte"
    echo "═══════════════════════════════════════════════════"
} > "$REPORT"

echo "✓ Reporte generado: $REPORT"
cat "$REPORT"
