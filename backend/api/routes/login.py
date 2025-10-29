from fastapi import APIRouter, HTTPException, Request, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import Response
import os
from ..auth.jwt import create_access_token, decode_token

router = APIRouter()
security = HTTPBearer()


@router.options("/login")
async def login_options():
    """Handle preflight OPTIONS request for login"""
    return Response(
        status_code=200,
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "POST, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type, Authorization",
        }
    )


@router.post("/login")
async def login(request: Request):
    body = await request.json()
    password = body.get("password")

    if password != os.getenv("APP_PASSWORD"):
        raise HTTPException(status_code=401, detail="Mot de passe incorrect")

    token = create_access_token({"sub": "unique_user"})
    return {"access_token": token}


@router.get("/verify-token")
async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Vérifie si le token JWT est valide"""
    try:
        payload = decode_token(credentials.credentials)
        return {"valid": True, "user": payload.get("sub")}
    except Exception as e:
        raise HTTPException(status_code=401, detail="Token invalide ou expiré")
