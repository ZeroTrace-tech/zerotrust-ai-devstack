#!/usr/bin/env bash
# Benchmark de performance
set -euo pipefail

CYAN='\033[0;36m'
GREEN='\033[0;32m'
NC='\033[0m'

echo -e "${CYAN}[⚡] Performance Benchmark${NC}"
echo ""

# Login para obtener token
TOKEN=$(curl -s http://localhost:8080/auth/login \
    -X POST -H "Content-Type: application/json" \
    -d '{"username":"dev","password":"dev123"}' | grep -o '"token":"[^"]*"' | cut -d'"' -f4)

if [[ -z "$TOKEN" ]]; then
    echo "Error: No se pudo obtener token"
    exit 1
fi

# Test 1: Health endpoint
echo -e "${CYAN}[1/3]${NC} Health endpoint..."
total=0
for i in {1..10}; do
    start=$(date +%s%N)
    curl -s -o /dev/null http://localhost:8080/health
    end=$(date +%s%N)
    ms=$(( (end - start) / 1000000 ))
    total=$((total + ms))
done
avg=$((total / 10))
echo -e "  ${GREEN}Promedio: ${avg}ms${NC}"

# Test 2: Code analysis
echo -e "${CYAN}[2/3]${NC} Code analysis (10 requests)..."
total=0
for i in {1..10}; do
    start=$(date +%s%N)
    curl -s -o /dev/null http://localhost:8080/analyze \
        -X POST -H "Authorization: Bearer $TOKEN" \
        -H "Content-Type: application/json" \
        -d '{"code":"def foo():\n    return 1","language":"python"}'
    end=$(date +%s%N)
    ms=$(( (end - start) / 1000000 ))
    total=$((total + ms))
done
avg=$((total / 10))
echo -e "  ${GREEN}Promedio: ${avg}ms${NC}"

# Test 3: AI inference (1 request)
echo -e "${CYAN}[3/3]${NC} AI inference (first token)..."
start=$(date +%s%N)
curl -s http://localhost:8080/completions \
    -X POST -H "Authorization: Bearer $TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"prompt":"def hello():","max_tokens":10}' > /dev/null
end=$(date +%s%N)
ms=$(( (end - start) / 1000000 ))
echo -e "  ${GREEN}Tiempo total: ${ms}ms${NC}"

echo ""
echo -e "${GREEN}✓ Benchmark completado${NC}"
