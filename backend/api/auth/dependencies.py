from fastapi import HTTPException, Header
from jose import JWTError
from .jwt import decode_token
from datetime import datetime, timezone


def verify_token(authorization: str = Header(...)):
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(
                status_code=401, detail="Schéma d'authentification invalide"
            )

        payload = decode_token(token)

        # Vérification supplémentaire de l'expiration
        exp = payload.get("exp")
        if exp and datetime.fromtimestamp(exp, tz=timezone.utc) < datetime.now(
            timezone.utc
        ):
            raise HTTPException(status_code=401, detail="Token expiré")

        return payload
    except ValueError:
        raise HTTPException(status_code=401, detail="Format du token invalide")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token invalide")
