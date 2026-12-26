"""Auth Service - JWT local, zero internet."""
import os
import time
from datetime import datetime, timedelta
from typing import Optional

from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel
import jwt

app = FastAPI(title="Auth Service", version="1.0.0")

JWT_SECRET = os.environ.get("JWT_SECRET", "changeme_in_production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION = int(os.environ.get("JWT_EXPIRATION", "3600"))

# Usuarios hardcodeados (en producción: DB encriptada)
USERS = {
    "dev": {"password": "dev123", "role": "developer"},
    "admin": {"password": "admin123", "role": "admin"}
}


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    token: str
    expires_in: int


def verify_token(authorization: Optional[str] = Header(None)) -> dict:
    """Valida JWT token."""
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing token")
    
    try:
        token = authorization.replace("Bearer ", "")
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        
        if payload.get("exp", 0) < time.time():
            raise HTTPException(status_code=401, detail="Token expired")
        
        return payload
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "auth"}


@app.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest):
    user = USERS.get(req.username)
    if not user or user["password"] != req.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    payload = {
        "sub": req.username,
        "role": user["role"],
        "exp": datetime.utcnow() + timedelta(seconds=JWT_EXPIRATION),
        "iat": datetime.utcnow()
    }
    
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    
    return TokenResponse(token=token, expires_in=JWT_EXPIRATION)


@app.get("/verify")
async def verify(payload: dict = Depends(verify_token)):
    return {"valid": True, "user": payload}
