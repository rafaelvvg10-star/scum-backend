import os
import tempfile
import unittest

from app import database
from app.memory import (
    encontrar_memorias,
    extrair_fatos,
    limitar_historico_por_caracteres,
    limitar_memorias_por_caracteres,
    listar_memorias,
    responder_memoria_direta,
    salvar_conversa,
    salvar_fatos,
    selecionar_historico,
    texto_das_memorias,
    tratar_comando_de_memoria,
)


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.pasta_temporaria = tempfile.TemporaryDirectory()
        self.caminho_original = database.DB_PATH

        database.DB_PATH = os.path.join(
            self.pasta_temporaria.name,
            "teste_memoria.db",
        )

        database.iniciar_banco()

    def tearDown(self):
        database.DB_PATH = self.caminho_original
        self.pasta_temporaria.cleanup()

    def test_salva_nome(self):
        salvar_fatos(extrair_fatos("Meu nome é Kunh."))

        memorias = listar_memorias()

        self.assertEqual(len(memorias), 1)
        self.assertEqual(memorias[0]["chave"], "nome_usuario")
        self.assertEqual(memorias[0]["valor"], "Kunh")

    def test_salva_gosto(self):
        salvar_fatos(extrair_fatos("Eu gosto de programação."))

        memorias = listar_memorias()

        self.assertEqual(len(memorias), 1)
        self.assertEqual(memorias[0]["chave"], "gosto_programacao")
        self.assertEqual(memorias[0]["valor"], "programação")

    def test_salva_curso(self):
        salvar_fatos(
            extrair_fatos(
                "Estou cursando Sistemas de Informação."
            )
        )

        memorias = listar_memorias()

        self.assertEqual(len(memorias), 1)
        self.assertEqual(memorias[0]["chave"], "curso_atual")
        self.assertEqual(
            memorias[0]["valor"],
            "Sistemas de Informação",
        )

    def test_salva_objetivo(self):
        salvar_fatos(
            extrair_fatos(
                "Meu objetivo é criar a Sky Companion."
            )
        )

        memorias = listar_memorias()

        self.assertEqual(len(memorias), 1)
        self.assertEqual(
            memorias[0]["chave"],
            "objetivo_principal",
        )
        self.assertEqual(
            memorias[0]["valor"],
            "criar a Sky Companion",
        )

    def test_salva_planeta_favorito(self):
        salvar_fatos(
            extrair_fatos(
                "Meu planeta imaginário favorito se chama Lumina."
            )
        )

        memorias = listar_memorias()

        self.assertEqual(len(memorias), 1)
        self.assertEqual(
            memorias[0]["chave"],
            "planeta_imaginario_favorito",
        )
        self.assertEqual(memorias[0]["valor"], "Lumina")

    def test_encontra_memoria_relacionada(self):
        salvar_fatos(
            extrair_fatos(
                "Meu planeta imaginário favorito se chama Lumina."
            )
        )

        memorias = encontrar_memorias(
            "Qual é meu planeta imaginário favorito?"
        )

        self.assertEqual(len(memorias), 1)
        self.assertEqual(memorias[0]["valor"], "Lumina")

    def test_ignora_memoria_sem_relacao(self):
        salvar_fatos(
            extrair_fatos(
                "Meu planeta imaginário favorito se chama Lumina."
            )
        )

        memorias = encontrar_memorias("Explique o que é uma API.")

        self.assertEqual(memorias, [])

    def test_lore_nao_aparece_em_pergunta_tecnica_aleatoria(self):
        salvar_fatos(
            extrair_fatos(
                "Lembre que no nosso lore existe o reino da Capinha Azul."
            )
        )

        memorias = encontrar_memorias("Como funciona uma API REST?")

        self.assertEqual(memorias, [])

    def test_limita_memorias_por_caracteres(self):
        memorias = [
            {
                "categoria": "preferencia",
                "chave": "planeta_favorito",
                "valor": "Lumina",
            },
            {
                "categoria": "estudo",
                "chave": "curso_atual",
                "valor": "Sistemas de Informação",
            },
        ]
        limite = len(texto_das_memorias([memorias[0]]))

        resultado = limitar_memorias_por_caracteres(memorias, limite)

        self.assertEqual(resultado, [memorias[0]])

    def test_nao_envia_memoria_parcial(self):
        memorias = [
            {
                "categoria": "preferencia",
                "chave": "planeta_favorito",
                "valor": "Lumina",
            }
        ]
        limite = len(texto_das_memorias(memorias)) - 1

        resultado = limitar_memorias_por_caracteres(memorias, limite)

        self.assertEqual(resultado, [])

    def test_responde_memoria_direta(self):
        memorias = [
            {
                "categoria": "preferencia",
                "chave": "planeta_imaginario_favorito",
                "valor": "Lumina",
            }
        ]

        resposta = responder_memoria_direta(
            "Qual é meu planeta imaginário favorito?",
            memorias,
        )

        self.assertEqual(
            resposta,
            "Memória confirmada: planeta imaginario favorito: Lumina.",
        )

    def test_nao_responde_memoria_para_pergunta_aberta(self):
        memorias = [
            {
                "categoria": "preferencia",
                "chave": "planeta_imaginario_favorito",
                "valor": "Lumina",
            }
        ]

        resposta = responder_memoria_direta(
            "Conte mais sobre meu planeta imaginário favorito.",
            memorias,
        )

        self.assertIsNone(resposta)

    def test_seleciona_historico_relacionado(self):
        historico = [
            {
                "role": "user",
                "content": "O que é uma API?",
            },
            {
                "role": "assistant",
                "content": "Uma API permite a comunicação entre sistemas.",
            },
            {
                "role": "user",
                "content": "O que é um banco de dados?",
            },
            {
                "role": "assistant",
                "content": "Um banco de dados armazena informações.",
            },
        ]

        resultado = selecionar_historico(
            "Como funciona uma API?",
            historico,
        )

        self.assertEqual(resultado, historico[:2])

    def test_limita_historico_priorizando_par_mais_recente(self):
        par_mais_recente = [
            {
                "role": "user",
                "content": "p" * 40,
            },
            {
                "role": "assistant",
                "content": "r" * 40,
            },
        ]
        historico = [
            {
                "role": "user",
                "content": "p" * 100,
            },
            {
                "role": "assistant",
                "content": "r" * 100,
            },
            *par_mais_recente,
        ]

        resultado = limitar_historico_por_caracteres(historico, 100)

        self.assertEqual(resultado, par_mais_recente)

    def test_nao_corta_par_de_historico(self):
        historico = [
            {
                "role": "user",
                "content": "p" * 60,
            },
            {
                "role": "assistant",
                "content": "r" * 60,
            },
        ]

        resultado = limitar_historico_por_caracteres(historico, 100)

        self.assertEqual(resultado, [])

    def test_ignora_historico_com_mesma_pergunta(self):
        historico = [
            {
                "role": "user",
                "content": "vc ja fumou maconha?",
            },
            {
                "role": "assistant",
                "content": "Uma API é uma explicação errada para essa pergunta.",
            },
        ]

        resultado = selecionar_historico(
            "Você já fumou maconha?",
            historico,
        )

        self.assertEqual(resultado, [])

    def test_ignora_historico_sem_relacao(self):
        historico = [
            {
                "role": "user",
                "content": "Como funciona uma API?",
            },
            {
                "role": "assistant",
                "content": "Uma API permite a comunicação entre sistemas.",
            },
            {
                "role": "user",
                "content": "O que é um banco de dados?",
            },
            {
                "role": "assistant",
                "content": "Um banco de dados armazena informações.",
            },
        ]

        resultado = selecionar_historico(
            "Você já fumou maconha?",
            historico,
        )

        self.assertEqual(resultado, [])

    def test_atualiza_memoria_existente(self):
        salvar_fatos(
            extrair_fatos(
                "Meu planeta imaginário favorito se chama Lumina."
            )
        )

        salvar_fatos(
            extrair_fatos(
                "Meu planeta imaginário favorito se chama Aurora."
            )
        )

        memorias = listar_memorias()

        self.assertEqual(len(memorias), 1)
        self.assertEqual(memorias[0]["valor"], "Aurora")

    def test_limpar_historico_nao_apaga_memorias(self):
        salvar_fatos(extrair_fatos("Meu nome é Kunh."))
        salvar_conversa("Olá", "Oi!")

        with database.conectar() as conn:
            conn.execute("DELETE FROM conversas")
            total_conversas = conn.execute(
                "SELECT COUNT(*) FROM conversas"
            ).fetchone()[0]

        self.assertEqual(total_conversas, 0)
        self.assertEqual(len(listar_memorias()), 1)
        self.assertEqual(listar_memorias()[0]["valor"], "Kunh")

    def test_esquece_mesmo_com_ponto_final(self):
        salvar_fatos(
            extrair_fatos(
                "Meu planeta imaginário favorito se chama Lumina."
            )
        )

        resposta = tratar_comando_de_memoria(
            "Esqueça meu planeta favorito."
        )

        self.assertEqual(resposta, "Certo. Esqueci: Lumina.")
        self.assertEqual(listar_memorias(), [])

    def test_esquece_todas_memorias(self):
        salvar_fatos(extrair_fatos("Meu nome é Kunh."))
        salvar_fatos(
            extrair_fatos(
                "Meu planeta imaginário favorito se chama Lumina."
            )
        )

        resposta = tratar_comando_de_memoria(
            "Esqueça tudo sobre mim."
        )

        self.assertEqual(
            resposta,
            "Certo. Apaguei todas as memórias essenciais sobre você.",
        )
        self.assertEqual(listar_memorias(), [])

    def test_nao_salva_dado_sensivel(self):
        fatos = extrair_fatos(
            "Guarde que minha senha é teste123."
        )

        self.assertEqual(fatos, [])

    def test_salva_projeto(self):
        salvar_fatos(
            extrair_fatos(
                "Meu projeto atual se chama Sky Companion."
            )
        )

        memorias = listar_memorias()

        self.assertEqual(len(memorias), 1)
        self.assertEqual(memorias[0]["chave"], "projeto_atual")
        self.assertEqual(
            memorias[0]["valor"],
            "Sky Companion",
        )
if __name__ == "__main__":
    unittest.main()
