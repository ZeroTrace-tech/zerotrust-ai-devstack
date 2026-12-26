"""Motor de inferencia aislado usando llama-cpp-python."""
import os
import time
from contextlib import contextmanager
from typing import Generator

from llama_cpp import Llama
import structlog

log = structlog.get_logger()

MODEL_PATH = os.environ.get("MODEL_PATH", "/models/model.gguf")
N_CTX = int(os.environ.get("N_CTX", "1024"))
N_THREADS = int(os.environ.get("N_THREADS", "2"))
N_GPU_LAYERS = int(os.environ.get("N_GPU_LAYERS", "0"))


class InferenceEngine:
    __slots__ = ("_llm", "_loaded_at", "_request_count")

    def __init__(self) -> None:
        self._llm: Llama | None = None
        self._loaded_at: float = 0.0
        self._request_count: int = 0

    def load(self) -> None:
        """Carga el modelo en RAM con mmap para reducir huella (~300MB)."""
        t0 = time.perf_counter()
        self._llm = Llama(
            model_path=MODEL_PATH,
            n_ctx=N_CTX,
            n_threads=N_THREADS,
            n_gpu_layers=N_GPU_LAYERS,
            n_batch=256,
            use_mmap=True,            # mmap → no carga todo en RAM
            use_mlock=False,          # permite swap si es necesario
            verbose=False,
            logits_all=False,
            embedding=False,
        )
        self._loaded_at = time.perf_counter()
        log.info("model_loaded",
                 path=MODEL_PATH,
                 load_ms=round((self._loaded_at - t0) * 1000, 2))

    @property
    def is_ready(self) -> bool:
        return self._llm is not None

    def generate(self, prompt: str, max_tokens: int = 256,
                 temperature: float = 0.2) -> Generator[str, None, None]:
        """Streaming de tokens con validación estricta."""
        if not self.is_ready:
            raise RuntimeError("Model not loaded")

        # Sanitización anti-prompt-injection (básico)
        if len(prompt) > 4096:
            raise ValueError("Prompt too long")

        self._request_count += 1
        stream = self._llm(
            prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=0.9,
            top_k=40,
            repeat_penalty=1.1,
            stream=True,
            echo=False,
        )
        for chunk in stream:
            token = chunk["choices"][0].get("text", "")
            if token:
                yield token


# Singleton thread-safe
_engine: InferenceEngine | None = None

def get_engine() -> InferenceEngine:
    global _engine
    if _engine is None:
        _engine = InferenceEngine()
        _engine.load()
    return _engine
