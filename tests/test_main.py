import unittest
from unittest.mock import patch

from app.main import app, conversar, health


class ChatEndpointTests(unittest.TestCase):
    @patch("app.main.salvar_conversa")
    @patch("app.main.buscar_historico", return_value=[])
    @patch("app.main.encontrar_memorias", return_value=[])
    @patch("app.main.extrair_fatos", return_value=[])
    @patch("app.main.tratar_comando_de_memoria", return_value=None)
    @patch("app.main.gerar_resposta")
    def test_endpoint_retorna_apenas_resultado_da_groq(
        self,
        mock_gerar_resposta,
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
            {},
        )

        with self.assertLogs("app.main", level="INFO") as logs:
            corpo = conversar("O que é SQL?")

        self.assertEqual(corpo["resposta"], "Resposta válida")
        self.assertEqual(corpo["provedor"], "groq")
        self.assertEqual(corpo["modelo"], "openai/gpt-oss-20b")
        self.assertEqual(corpo["desempenho"]["finish_reason"], "stop")
        self.assertIn(
            "provedor=groq modelo=openai/gpt-oss-20b",
            logs.output[0],
        )
        self.assertEqual(
            set(mock_gerar_resposta.call_args.kwargs),
            {"pergunta", "memorias", "historico"},
        )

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



if __name__ == "__main__":
    unittest.main()
