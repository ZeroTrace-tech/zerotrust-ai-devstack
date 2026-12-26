#!/usr/bin/env bash
# Health check de todos los servicios
set -euo pipefail

GREEN='\033[0;32m'
RED='\033[0;31m'
CYAN='\033[0;36m'
NC='\033[0m'

SERVICES=(
    "frontend|http://localhost:8080"
    "api-gateway|http://localhost:8080/health"
    "auth|http://localhost:8080/health"
    "ai-core|http://localhost:8080/health"
    "code-analysis|http://localhost:8080/health"
    "loki|http://localhost:3100/ready"
)

echo -e "${CYAN}╔═══════════════════════════════════════╗${NC}"
echo -e "${CYAN}║   🔍 HEALTH CHECK - Zero Trust AI    ║${NC}"
echo -e "${CYAN}╚═══════════════════════════════════════╝${NC}"
echo ""

FAILED=0
for entry in "${SERVICES[@]}"; do
    IFS='|' read -r name url <<< "$entry"
    start=$(date +%s%N)
    status=$(curl -s -o /dev/null -w "%{http_code}" --max-time 3 "$url" 2>/dev/null || echo "000")
    end=$(date +%s%N)
    ms=$(( (end - start) / 1000000 ))
    
    if [[ "$status" == "200" ]]; then
        echo -e "  ${GREEN}✓${NC} ${name} ${CYAN}(${ms}ms)${NC}"
    else
        echo -e "  ${RED}✗${NC} ${name} ${RED}(HTTP ${status})${NC}"
        FAILED=$((FAILED + 1))
    fi
done

echo ""
if [[ $FAILED -eq 0 ]]; then
    echo -e "${GREEN}✓ Todos los servicios operativos${NC}"
    exit 0
else
    echo -e "${RED}✗ ${FAILED} servicio(s) con problemas${NC}"
    exit 1
fi
