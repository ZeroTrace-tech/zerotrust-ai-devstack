"""Code Analysis Service - Static analysis ultra rápido."""
import os
import re
import tempfile
import time
from pathlib import Path
from typing import List

from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel, Field
import structlog

# Importaciones lazy para reducir startup
log = structlog.get_logger()

app = FastAPI(title="Code Analysis Service", version="1.0.0")

ANALYSIS_TIMEOUT = int(os.environ.get("ANALYSIS_TIMEOUT", "30"))


class CodeRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=50000)
    language: str = Field(default="python", pattern="^(python|javascript|bash)$")


class Issue(BaseModel):
    severity: str  # low, medium, high, critical
    message: str
    line: int
    rule: str


class AnalysisResponse(BaseModel):
    issues_count: int
    security_score: int
    complexity_score: int
    issues: List[Issue]
    analysis_time_ms: float


# ===== PATRONES DE SEGURIDAD (regex rápidos) =====
SECURITY_PATTERNS = {
    "python": [
        (r"eval\s*\(", "high", "Uso de eval() - riesgo de inyección"),
        (r"exec\s*\(", "high", "Uso de exec() - riesgo de ejecución arbitraria"),
        (r"os\.system\s*\(", "high", "os.system() - usar subprocess"),
        (r"subprocess\.call.*shell\s*=\s*True", "critical", "shell=True en subprocess"),
        (r"pickle\.loads?\s*\(", "critical", "Pickle inseguro - posible RCE"),
        (r"yaml\.load\s*\((?!.*Loader)", "high", "yaml.load sin Loader seguro"),
        (r"__import__\s*\(", "medium", "Import dinámico detectado"),
        (r"password\s*=\s*['\"][^'\"]+['\"]", "critical", "Credencial hardcodeada"),
        (r"(?i)(api[_-]?key|secret|token)\s*=\s*['\"][^'\"]+['\"]", "critical", "Secreto hardcodeado"),
        (r"DEBUG\s*=\s*True", "medium", "DEBUG habilitado"),
    ],
    "javascript": [
        (r"eval\s*\(", "high", "eval() en JS"),
        (r"innerHTML\s*=", "medium", "innerHTML - posible XSS"),
        (r"document\.write\s*\(", "high", "document.write() inseguro"),
        (r"(?i)(api[_-]?key|secret|token)\s*[:=]\s*['\"][^'\"]+['\"]", "critical", "Secreto hardcodeado"),
    ],
    "bash": [
        (r"curl.*\|\s*(bash|sh)", "critical", "Pipe a shell remoto"),
        (r"rm\s+-rf\s+/", "critical", "rm -rf en raíz"),
        (r"\$\{?[A-Z_]*(PASSWORD|SECRET|KEY)", "medium", "Variable sensible expuesta"),
    ],
}


def analyze_security(code: str, language: str) -> List[Issue]:
    """Análisis de seguridad por regex (ultra rápido, <5ms)."""
    issues = []
    patterns = SECURITY_PATTERNS.get(language, [])
    
    for i, line in enumerate(code.split("\n"), 1):
        for pattern, severity, message in patterns:
            if re.search(pattern, line):
                issues.append(Issue(
                    severity=severity,
                    message=message,
                    line=i,
                    rule=f"SEC-{language[:2].upper()}-{len(issues)+1:03d}"
                ))
    return issues


def analyze_complexity(code: str) -> int:
    """Métrica de complejidad ciclomática simplificada (rápida)."""
    score = 1
    keywords = ["if", "elif", "else", "for", "while", "except", "case", "&&", "||"]
    for kw in keywords:
        score += len(re.findall(rf"\b{kw}\b", code))
    return min(score, 100)


def calculate_security_score(issues: List[Issue]) -> int:
    """Score 0-100 (100 = perfecto)."""
    penalties = {"low": 2, "medium": 5, "high": 15, "critical": 30}
    total_penalty = sum(penalties.get(i.severity, 0) for i in issues)
    return max(0, 100 - total_penalty)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "code-analysis"}


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_code(req: CodeRequest):
    """Endpoint principal - análisis en <200ms."""
    t0 = time.perf_counter()
    
    try:
        # 1. Análisis de seguridad (regex)
        issues = analyze_security(req.code, req.language)
        
        # 2. Complejidad
        complexity = analyze_complexity(req.code)
        if complexity > 20:
            issues.append(Issue(
                severity="medium",
                message=f"Complejidad ciclomática alta: {complexity}",
                line=1,
                rule="COMPLEX-001"
            ))
        
        # 3. Score
        security_score = calculate_security_score(issues)
        
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
        
        log.info("analysis_complete",
                 language=req.language,
                 issues=len(issues),
                 score=security_score,
                 elapsed_ms=elapsed_ms)
        
        return AnalysisResponse(
            issues_count=len(issues),
            security_score=security_score,
            complexity_score=complexity,
            issues=issues,
            analysis_time_ms=elapsed_ms
        )
    except Exception as e:
        log.error("analysis_error", error=str(e))
        raise HTTPException(status_code=500, detail="Analysis failed")
