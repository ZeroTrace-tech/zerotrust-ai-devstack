"""API Gateway - Orquestador central con auth + rate limit + audit."""
import os
import time
import uuid
from typing import Optional

from fastapi import FastAPI, HTTPException, Request, Response, Depends, Header
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field
import httpx
import jwt
import structlog

log = structlog.get_logger()

# URLs de microservicios (DNS interno Docker)
AUTH_URL = os.environ.get("AUTH_SERVICE_URL", "http://auth:8081")
AI_CORE_URL = os.environ.get("AI_CORE_URL", "http://ai-core:8080")
CODE_URL = os.environ.get("CODE_ANALYSIS_URL", "http://code-analysis:8082")
LOKI_URL = os.environ.get("LOKI_URL", "http://loki:3100")
JWT_SECRET = os.environ.get("JWT_SECRET", "changeme_in_production")

# Rate limit in-memory
_rate_limits: dict[str, list[float]] = {}
MAX_RPM = 60

app = FastAPI(title="Zero-Trust API Gateway", version="1.0.0")

# Pool de conexiones HTTP reutilizable (ultra rápido)
http_client = httpx.AsyncClient(timeout=10.0, limits=httpx.Limits(max_connections=100))


# ===== MODELOS =====
class LoginRequest(BaseModel):
    username: str
    password: str


class CompletionRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=4096)
    max_tokens: int = Field(default=256, ge=1, le=1024)
    temperature: float = Field(default=0.2, ge=0.0, le=1.0)


class CodeAnalysisRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=50000)
    language: str = Field(default="python")


# ===== MIDDLEWARE =====
async def verify_jwt(authorization: Optional[str] = Header(None)) -> dict:
    """Valida JWT en cada request protegido."""
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing token")
    try:
        token = authorization.replace("Bearer ", "")
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        if payload.get("exp", 0) < time.time():
            raise HTTPException(status_code=401, detail="Token expired")
        return payload
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


def check_rate_limit(client_ip: str) -> None:
    now = time.time()
    window = _rate_limits.setdefault(client_ip, [])
    _rate_limits[client_ip] = [t for t in window if now - t < 60]
    if len(_rate_limits[client_ip]) >= MAX_RPM:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    _rate_limits[client_ip].append(now)


@app.middleware("http")
async def audit_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    start = time.perf_counter()
    
    response: Response = await call_next(request)
    
    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
    log.info("request",
             request_id=request_id,
             method=request.method,
             path=request.url.path,
             status=response.status_code,
             elapsed_ms=elapsed_ms,
             client=request.client.host if request.client else "unknown")
    
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Strict-Transport-Security"] = "max-age=31536000"
    return response


# ===== ENDPOINTS PÚBLICOS =====
@app.get("/health")
async def health():
    return {
        "status": "ok",
        "services": {
            "gateway": "up",
            "auth": AUTH_URL,
            "ai_core": AI_CORE_URL,
            "code_analysis": CODE_URL
        }
    }


@app.post("/auth/login")
async def login(req: LoginRequest, request: Request):
    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(client_ip)
    
    try:
        resp = await http_client.post(f"{AUTH_URL}/login", json=req.model_dump())
        if resp.status_code != 200:
            raise HTTPException(status_code=resp.status_code, detail=resp.text)
        return resp.json()
    except httpx.RequestError as e:
        raise HTTPException(status_code=503, detail=f"Auth service unavailable: {e}")


# ===== ENDPOINTS PROTEGIDOS =====
@app.post("/completions")
async def completions(req: CompletionRequest,
                      request: Request,
                      user: dict = Depends(verify_jwt)):
    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(client_ip)
    
    try:
        # Streaming directo desde AI Core
        async def stream_generator():
            async with http_client.stream(
                "POST",
                f"{AI_CORE_URL}/v1/completions",
                json=req.model_dump(),
                timeout=60.0
            ) as resp:
                if resp.status_code != 200:
                    yield f"data: Error {resp.status_code}\n\n"
                    return
                async for chunk in resp.aiter_text():
                    yield chunk
        
        return StreamingResponse(stream_generator(), media_type="text/event-stream")
    except httpx.RequestError as e:
        raise HTTPException(status_code=503, detail=f"AI Core unavailable: {e}")


@app.post("/analyze")
async def analyze(req: CodeAnalysisRequest,
                  request: Request,
                  user: dict = Depends(verify_jwt)):
    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(client_ip)
    
    try:
        resp = await http_client.post(f"{CODE_URL}/analyze", json=req.model_dump())
        if resp.status_code != 200:
            raise HTTPException(status_code=resp.status_code, detail=resp.text)
        return resp.json()
    except httpx.RequestError as e:
        raise HTTPException(status_code=503, detail=f"Analysis service unavailable: {e}")


@app.get("/logs")
async def get_logs(limit: int = 100, user: dict = Depends(verify_jwt)):
    """Consulta logs desde Loki."""
    try:
        query = '{service=~".+"}'
        resp = await http_client.get(
            f"{LOKI_URL}/loki/api/v1/query_range",
            params={"query": query, "limit": limit}
        )
        if resp.status_code != 200:
            return {"logs": [], "error": "Loki query failed"}
        
        data = resp.json()
        logs = []
        for result in data.get("data", {}).get("result", []):
            service = result["stream"].get("service", "unknown")
            for value in result.get("values", []):
                logs.append(f"[{service}] {value[1]}")
        
        return {"logs": logs[-limit:]}
    except httpx.RequestError:
        return {"logs": [], "error": "Loki unavailable"}


@app.on_event("shutdown")
async def shutdown():
    await http_client.aclose()
