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


OWNER_ID = "owner-test"
_encontrar_memorias = encontrar_memorias
_listar_memorias = listar_memorias
_salvar_conversa = salvar_conversa
_salvar_fatos = salvar_fatos
_tratar_comando_de_memoria = tratar_comando_de_memoria


def encontrar_memorias(assunto):
    return _encontrar_memorias(OWNER_ID, assunto)


def listar_memorias():
    return _listar_memorias(OWNER_ID)


def salvar_conversa(pergunta, resposta):
    return _salvar_conversa(OWNER_ID, pergunta, resposta)


def salvar_fatos(fatos):
    return _salvar_fatos(OWNER_ID, fatos)


def tratar_comando_de_memoria(pergunta):
    return _tratar_comando_de_memoria(OWNER_ID, pergunta)


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.pasta_temporaria = tempfile.TemporaryDirectory()
        self.caminho_original = database.DB_PATH

        database.DB_PATH = os.path.join(
            self.pasta_temporaria.name,
            "teste_memoria.db",
        )

        database.iniciar_banco(OWNER_ID)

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

        self.assertEqual(resultado, historico)

    def test_inclui_ultimo_turno_sem_sobreposicao(self):
        historico = [
            {"role": "user", "content": "Explique uma API."},
            {"role": "assistant", "content": "Uma API conecta sistemas."},
        ]

        for pergunta in ("e aí?", "suave?", "e você?", "por quê?"):
            with self.subTest(pergunta=pergunta):
                self.assertEqual(
                    selecionar_historico(pergunta, historico),
                    historico,
                )

    def test_nao_duplica_ultimo_turno_relevante(self):
        historico = [
            {"role": "user", "content": "Falamos sobre música."},
            {"role": "assistant", "content": "Sim, sobre rock."},
        ]

        resultado = selecionar_historico("E a música?", historico)

        self.assertEqual(resultado, historico)
        self.assertEqual(len(resultado), 2)

    def test_preserva_ordem_de_par_antigo_relevante_e_ultimo(self):
        historico = [
            {"role": "user", "content": "Meu computador está travando."},
            {"role": "assistant", "content": "Vamos verificar a memória."},
            {"role": "user", "content": "Também ouvi uma música."},
            {"role": "assistant", "content": "Certo."},
        ]

        resultado = selecionar_historico(
            "Por que o computador trava?",
            historico,
        )

        self.assertEqual(resultado, historico)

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

    def test_mantem_ultimo_par_menor_que_limite(self):
        ultimo_par = [
            {"role": "user", "content": "p" * 250},
            {"role": "assistant", "content": "r" * 250},
        ]

        resultado = limitar_historico_por_caracteres(ultimo_par, 600)

        self.assertEqual(resultado, ultimo_par)

    def test_trunca_ultimo_par_maior_que_600_preservando_papeis(self):
        historico = [
            {
                "role": "user",
                "content": "inicio-usuario-" + "u" * 700,
            },
            {
                "role": "assistant",
                "content": "inicio-assistente-" + "a" * 700,
            },
        ]

        resultado = limitar_historico_por_caracteres(historico, 600)

        self.assertEqual(
            [mensagem["role"] for mensagem in resultado],
            ["user", "assistant"],
        )
        self.assertEqual(resultado[0]["content"], "u" * 300)
        self.assertEqual(resultado[1]["content"], "a" * 300)
        self.assertEqual(
            sum(len(mensagem["content"]) for mensagem in resultado),
            600,
        )
        self.assertTrue(all(mensagem["content"] for mensagem in resultado))

    def test_descarta_pares_antigos_antes_do_mais_recente(self):
        par_antigo = [
            {"role": "user", "content": "u" * 100},
            {"role": "assistant", "content": "a" * 100},
        ]
        par_recente = [
            {"role": "user", "content": "p" * 250},
            {"role": "assistant", "content": "r" * 250},
        ]

        resultado = limitar_historico_por_caracteres(
            [*par_antigo, *par_recente],
            600,
        )

        self.assertEqual(resultado, par_recente)

    def test_inclui_ultimo_turno_com_mesma_pergunta(self):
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

        self.assertEqual(resultado, historico)

    def test_mantem_apenas_ultimo_historico_sem_relacao(self):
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

        self.assertEqual(resultado, historico[-2:])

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
