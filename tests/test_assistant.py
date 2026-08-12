import sys
import unittest
from unittest.mock import MagicMock, patch

sys.modules.setdefault("ollama", MagicMock())

from app.assistant import (
    gerar_resposta,
    pergunta_exige_dados_em_tempo_real,
)


class RealTimeProtectionTests(unittest.TestCase):
    def test_detecta_perguntas_de_clima(self):
        perguntas = [
            "Como está o clima hoje?",
            "Qual é a previsão do tempo?",
            "QUAL A TEMPERATURA AGORA?",
        ]

        for pergunta in perguntas:
            with self.subTest(pergunta=pergunta):
                self.assertTrue(
                    pergunta_exige_dados_em_tempo_real(pergunta)
                )

    def test_detecta_perguntas_de_noticias(self):
        self.assertTrue(
            pergunta_exige_dados_em_tempo_real(
                "Quais são as últimas notícias?"
            )
        )

    def test_detecta_outros_dados_em_tempo_real(self):
        perguntas = [
            "Qual é a cotação do dólar?",
            "Que horas são em Brasília?",
            "Qual é o placar do jogo?",
            "Como está o trânsito agora?",
        ]

        for pergunta in perguntas:
            with self.subTest(pergunta=pergunta):
                self.assertTrue(
                    pergunta_exige_dados_em_tempo_real(pergunta)
                )

    def test_nao_detecta_pergunta_conceitual(self):
        self.assertFalse(
            pergunta_exige_dados_em_tempo_real("O que é uma API?")
        )

    @patch("app.assistant.ollama.chat")
    def test_nao_chama_ollama_para_pergunta_em_tempo_real(self, mock_chat):
        resposta, desempenho, contexto = gerar_resposta(
            pergunta="Como está o trânsito agora?",
            memorias=[],
            historico=[],
        )

        mock_chat.assert_not_called()
        self.assertIn("informações atualizadas em tempo real", resposta)
        self.assertIsNone(desempenho["ollama_total_ms"])
        self.assertEqual(
            contexto["caracteres_pergunta"],
            len("Como está o trânsito agora?"),
        )


if __name__ == "__main__":
    unittest.main()
