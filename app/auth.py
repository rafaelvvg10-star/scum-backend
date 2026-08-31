import hmac
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .config import get_runtime_config


@dataclass(frozen=True, slots=True)
class AuthContext:
    owner_id: str


bearer_scheme = HTTPBearer(auto_error=False)


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=401,
        detail="Credenciais inválidas",
        headers={"WWW-Authenticate": "Bearer"},
    )


async def require_auth(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
) -> AuthContext:
    config = get_runtime_config()
    if not config.api_token:
        if config.environment in {"development", "test"}:
            return AuthContext(owner_id=config.owner_id)
        raise _unauthorized()

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _unauthorized()
    if not hmac.compare_digest(credentials.credentials, config.api_token):
        raise _unauthorized()
    return AuthContext(owner_id=config.owner_id)
