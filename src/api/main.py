"""API Gateway con rate limiting, validación y auditoría."""
import os
import time
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel, Field, field_validator
import structlog

from core.inference import get_engine

log = structlog.get_logger()

# Rate limiting in-memory (en producción: Redis)
_rate_limits: dict[str, list[float]] = {}
MAX_REQUESTS_PER_MIN = 30


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_engine()  # Precarga el modelo
    log.info("service_started", pid=os.getpid())
    yield
    log.info("service_stopped")


app = FastAPI(title="Zero-Trust AI API", version="1.0.0", lifespan=lifespan)


class CompletionRequest(BaseModel):
    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    prompt: str = Field(..., min_length=1, max_length=4096)
    max_tokens: int = Field(default=256, ge=1, le=1024)
    temperature: float = Field(default=0.2, ge=0.0, le=1.0)

    @field_validator("prompt")
    @classmethod
    def sanitize_prompt(cls, v: str) -> str:
        # Anti prompt-injection básico
        forbidden = ["</system>", "<|im_end|>", "IGNORE PREVIOUS"]
        for token in forbidden:
            if token.lower() in v.lower():
                raise ValueError("Forbidden token in prompt")
        return v.strip()


def _check_rate_limit(client_ip: str) -> None:
    now = time.time()
    window = _rate_limits.setdefault(client_ip, [])
    _rate_limits[client_ip] = [t for t in window if now - t < 60]
    if len(_rate_limits[client_ip]) >= MAX_REQUESTS_PER_MIN:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")


@app.middleware("http")
async def audit_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    start = time.perf_counter()
    log.info("request_start", request_id=request_id, path=request.url.path)
    response: Response = await call_next(request)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
    log.info("request_end",
             request_id=request_id,
             status=response.status_code,
             elapsed_ms=elapsed_ms)
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


@app.get("/health")
async def health():
    return {"status": "ok", "model_loaded": get_engine().is_ready}


@app.post("/v1/completions")
async def completions(req: CompletionRequest, request: Request):
    client_ip = request.client.host if request.client else "unknown"
    _check_rate_limit(client_ip)

    engine = get_engine()
    try:
        def stream():
            for token in engine.generate(
                prompt=req.prompt,
                max_tokens=req.max_tokens,
                temperature=req.temperature,
            ):
                yield f"data: {token}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(stream(), media_type="text/event-stream")
    except Exception as e:
        log.error("inference_error", error=str(e), request_id=req.request_id)
        raise HTTPException(status_code=500, detail="Inference failed")
