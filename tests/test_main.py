import unittest
from unittest.mock import patch

import httpx

from app.auth import AuthContext
from app.config import ConfigurationError, DatabaseConfig, RuntimeConfig
from app.main import app, conversar, health, iniciar_aplicacao


class ChatEndpointTests(unittest.TestCase):
    @patch("app.main.migrar_historico_legado")
    @patch("app.main.iniciar_banco")
    @patch("app.main.get_runtime_config")
    def test_startup_propaga_owner_configurado(
        self, mock_config, mock_banco, mock_historico
    ):
        mock_config.return_value = RuntimeConfig(
            environment="test",
            database=DatabaseConfig(backend="sqlite"),
            owner_id="owner-servidor",
        )
        iniciar_aplicacao()
        mock_banco.assert_called_once_with("owner-servidor")
        mock_historico.assert_called_once_with("owner-servidor")

    @patch("app.main.iniciar_banco")
    @patch("app.main.get_runtime_config", side_effect=ConfigurationError("incompleta"))
    def test_startup_falha_antes_de_abrir_banco_em_config_invalida(
        self, _config, mock_banco
    ):
        with self.assertRaises(ConfigurationError):
            iniciar_aplicacao()
        mock_banco.assert_not_called()

    @patch("app.main.salvar_conversa")
    @patch("app.main.buscar_historico", return_value=[])
    @patch("app.main.encontrar_memorias", return_value=[])
    @patch("app.main.extrair_fatos", return_value=[])
    @patch("app.main.tratar_comando_de_memoria", return_value=None)
    @patch("app.main.create_episode", return_value=False)
    @patch("app.main.retrieve_episodes", return_value=[])
    @patch("app.main.gerar_resposta")
    def test_endpoint_retorna_apenas_resultado_da_groq(
        self,
        mock_gerar_resposta,
        _mock_retrieve,
        _mock_create_episode,
        _mock_comando,
        _mock_extrair,
        _mock_encontrar,
        _mock_historico,
        _mock_salvar,
    ):
        mock_gerar_resposta.return_value = (
            "Resposta válida",
            {
                "provedor": "groq",
                "modelo": "openai/gpt-oss-20b",
                "groq_total_ms": 10.0,
                "tokens_prompt": 5,
                "tokens_gerados": 3,
                "tempo_geracao_ms": None,
                "tokens_por_segundo": None,
                "finish_reason": "stop",
            },
            {"caracteres_episodios": 0},
        )

        with self.assertLogs("app.main", level="INFO") as logs:
            corpo = conversar("O que é SQL?", AuthContext(owner_id="local"))

        self.assertEqual(corpo["resposta"], "Resposta válida")
        self.assertEqual(corpo["provedor"], "groq")
        self.assertEqual(corpo["modelo"], "openai/gpt-oss-20b")
        self.assertEqual(corpo["desempenho"]["finish_reason"], "stop")
        self.assertEqual(corpo["episodios_usados"], 0)
        self.assertEqual(corpo["episodios_salvos"], 0)
        self.assertIn("caracteres_episodios", corpo["contexto"])
        self.assertIn(
            "provedor=groq modelo=openai/gpt-oss-20b",
            logs.output[0],
        )
        self.assertEqual(
            set(mock_gerar_resposta.call_args.kwargs),
            {"pergunta", "memorias", "historico", "episodios"},
        )
        _mock_comando.assert_called_once_with("local", "O que é SQL?")
        _mock_encontrar.assert_called_once_with("local", "O que é SQL?")
        _mock_historico.assert_called_once()
        self.assertEqual(_mock_historico.call_args.args[0], "local")

    def test_rota_modelos_foi_removida(self):
        rotas = {rota.path for rota in app.routes}

        self.assertNotIn("/modelos", rotas)

    def test_health_informa_groq(self):
        corpo = health()

        self.assertEqual(corpo["status"], "ok")
        self.assertEqual(corpo["provedor"], "groq")
        self.assertEqual(
            corpo["modelo"],
            "openai/gpt-oss-20b",
        )


class RouteAuthenticationTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.runtime = RuntimeConfig(
            environment="test",
            database=DatabaseConfig(backend="sqlite"),
            api_token="token-api",
            owner_id="owner-estavel",
        )
        self.config_patch = patch(
            "app.auth.get_runtime_config",
            return_value=self.runtime,
        )
        self.config_patch.start()

    def tearDown(self):
        self.config_patch.stop()

    async def request(self, method, path, **kwargs):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport, base_url="http://test"
        ) as client:
            return await client.request(method, path, **kwargs)

    async def test_todas_as_rotas_privadas_exigem_bearer(self):
        requests = (
            ("post", "/chat?pergunta=oi"),
            ("get", "/memorias"),
            ("delete", "/memorias/nome"),
            ("get", "/episodios"),
            ("delete", "/episodios/1"),
        )
        for method, path in requests:
            with self.subTest(path=path):
                response = await self.request(method, path)
                self.assertEqual(response.status_code, 401)
                self.assertEqual(response.headers["www-authenticate"], "Bearer")

    def test_rotas_publicas_continuam_sem_dependencia_de_auth(self):
        public_paths = {"/health", "/docs", "/redoc", "/openapi.json"}
        found = {route.path for route in app.routes if route.path in public_paths}
        self.assertEqual(found, public_paths)
        health_route = next(route for route in app.routes if route.path == "/health")
        self.assertEqual(health_route.dependant.dependencies, [])

    def test_cliente_nao_escolhe_owner(self):
        schema = app.openapi()
        for path in (
            "/chat", "/memorias", "/memorias/{chave}",
            "/episodios", "/episodios/{episode_id}",
        ):
            parameters = schema["paths"][path][
                "post" if path == "/chat" else "get" if path in {"/memorias", "/episodios"} else "delete"
            ].get("parameters", [])
            self.assertNotIn("owner_id", {item["name"] for item in parameters})



if __name__ == "__main__":
    unittest.main()
