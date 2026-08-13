import unittest
from unittest.mock import patch

from fastapi import HTTPException

from app.main import _resolver_selecao_modelo, consultar_modelos, conversar


class ChatEndpointTests(unittest.TestCase):
    @patch("app.main.salvar_conversa")
    @patch("app.main.buscar_historico", return_value=[])
    @patch("app.main.encontrar_memorias", return_value=[])
    @patch("app.main.extrair_fatos", return_value=[])
    @patch("app.main.tratar_comando_de_memoria", return_value=None)
    @patch("app.main.gerar_resposta")
    def test_endpoint_retorna_provedor_e_modelo_reais(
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
                "provedor": "ollama",
                "modelo": "llama3.2:1b",
                "groq_total_ms": None,
                "ollama_total_ms": 10.0,
                "ollama_carregamento_ms": 1.0,
                "tokens_prompt": 5,
                "tokens_gerados": 3,
                "tempo_geracao_ms": 8.0,
                "tokens_por_segundo": 10.0,
            },
            {},
        )

        with self.assertLogs("app.main", level="INFO") as logs:
            corpo = conversar("O que é SQL?")

        self.assertEqual(corpo["resposta"], "Resposta válida")
        self.assertEqual(corpo["provedor"], "ollama")
        self.assertEqual(corpo["modelo"], "llama3.2:1b")
        self.assertIn("provedor=ollama modelo=llama3.2:1b", logs.output[0])
        self.assertIsNone(mock_gerar_resposta.call_args.kwargs["provedor"])
        self.assertIsNone(mock_gerar_resposta.call_args.kwargs["modelo"])

    @patch("app.main.listar_modelos_ollama")
    def test_lista_groq_padrao_e_modelos_locais(self, mock_listar):
        mock_listar.return_value = ["llama3.2:1b", "qwen2.5:1.5b"]

        corpo = consultar_modelos()

        self.assertEqual(
            corpo["padrao"],
            {"provedor": "groq", "modelo": "openai/gpt-oss-20b"},
        )
        self.assertEqual(
            corpo["modelos_ollama"],
            ["llama3.2:1b", "qwen2.5:1.5b"],
        )

    @patch("app.main.listar_modelos_ollama")
    def test_rejeita_modelo_local_invalido(self, mock_listar):
        mock_listar.return_value = ["llama3.2:1b"]

        with self.assertRaises(HTTPException) as contexto:
            conversar(
                "Explique SQL",
                provedor="ollama",
                modelo="modelo-inexistente:latest",
            )

        self.assertEqual(contexto.exception.status_code, 400)
        self.assertIn("não está disponível", contexto.exception.detail)

    @patch("app.main.listar_modelos_ollama")
    def test_aceita_modelo_local_valido(self, mock_listar):
        mock_listar.return_value = ["llama3.2:1b", "qwen2.5:1.5b"]

        selecao = _resolver_selecao_modelo(
            "ollama",
            "qwen2.5:1.5b",
        )

        self.assertEqual(selecao, ("ollama", "qwen2.5:1.5b"))


if __name__ == "__main__":
    unittest.main()
