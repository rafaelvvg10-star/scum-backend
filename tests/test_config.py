import unittest

from app.config import SYSTEM_PROMPT


class SystemPromptTests(unittest.TestCase):
    def test_orienta_responder_perguntas_conceituais_e_fatos_estaveis(self):
        self.assertIn(
            "Responda normalmente a perguntas conceituais e sobre fatos estáveis.",
            SYSTEM_PROMPT,
        )

    def test_orienta_recusar_consultas_em_tempo_real(self):
        self.assertIn("não consegue consultar informações em tempo real", SYSTEM_PROMPT)
        self.assertIn("clima, notícias, preços, horários ou resultados", SYSTEM_PROMPT)

    def test_orienta_admitir_incerteza_sem_inventar(self):
        self.assertIn(
            "Quando não souber algo, admita a incerteza e nunca invente.",
            SYSTEM_PROMPT,
        )


if __name__ == "__main__":
    unittest.main()
