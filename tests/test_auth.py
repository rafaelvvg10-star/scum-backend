import asyncio
import unittest
from dataclasses import FrozenInstanceError
from unittest.mock import patch

from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app.auth import AuthContext, require_auth
from app.config import DatabaseConfig, RuntimeConfig


def runtime(api_token: str = "token-a", owner_id: str = "owner-1") -> RuntimeConfig:
    return RuntimeConfig(
        environment="test",
        database=DatabaseConfig(backend="sqlite"),
        api_token=api_token,
        owner_id=owner_id,
    )


class AuthenticationTests(unittest.TestCase):
    def test_contexto_e_imutavel(self):
        context = AuthContext("owner-1")
        with self.assertRaises(FrozenInstanceError):
            context.owner_id = "outro"

    def test_bearer_correto_devolve_owner_estavel(self):
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="token-a")
        with patch("app.auth.get_runtime_config", return_value=runtime()):
            self.assertEqual(asyncio.run(require_auth(credentials)).owner_id, "owner-1")

    def test_trocar_token_nao_muda_owner(self):
        owners = []
        for token in ("token-a", "token-b"):
            credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)
            with patch("app.auth.get_runtime_config", return_value=runtime(token)):
                owners.append(asyncio.run(require_auth(credentials)).owner_id)
        self.assertEqual(owners, ["owner-1", "owner-1"])

    def test_local_sem_token_permite_owner_configurado(self):
        with patch("app.auth.get_runtime_config", return_value=runtime("", "local-owner")):
            self.assertEqual(asyncio.run(require_auth(None)).owner_id, "local-owner")

    def test_credenciais_invalidas_sao_genericas(self):
        cases = (
            None,
            HTTPAuthorizationCredentials(scheme="Basic", credentials="token-a"),
            HTTPAuthorizationCredentials(scheme="Bearer", credentials="errado"),
        )
        for credentials in cases:
            with self.subTest(credentials=credentials), patch(
                "app.auth.get_runtime_config", return_value=runtime()
            ), self.assertRaises(HTTPException) as caught:
                asyncio.run(require_auth(credentials))
            self.assertEqual(caught.exception.status_code, 401)
            self.assertEqual(caught.exception.headers, {"WWW-Authenticate": "Bearer"})
            self.assertNotIn("token-a", caught.exception.detail)
