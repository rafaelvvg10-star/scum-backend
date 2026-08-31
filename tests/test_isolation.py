import os
import tempfile
import unittest

from app import database
from app.auth import AuthContext
from app.main import apagar_memoria
from app.episodic_memory import create_episode, list_episodes
from app.memory import (
    buscar_historico,
    listar_memorias,
    migrar_historico_legado,
    salvar_conversa,
    salvar_fatos,
    tratar_comando_de_memoria,
)


class OwnerIsolationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.original_path = database.DB_PATH
        database.DB_PATH = os.path.join(self.directory.name, "isolation.db")
        database.iniciar_banco("owner-a")

    def tearDown(self):
        database.DB_PATH = self.original_path
        self.directory.cleanup()

    def test_mesma_chave_e_memorias_isoladas(self):
        salvar_fatos("owner-a", [("identidade", "nome", "Ada")])
        salvar_fatos("owner-b", [("identidade", "nome", "Grace")])
        self.assertEqual(listar_memorias("owner-a")[0]["valor"], "Ada")
        self.assertEqual(listar_memorias("owner-b")[0]["valor"], "Grace")

    def test_upsert_altera_somente_owner_correto(self):
        salvar_fatos("owner-a", [("fato", "projeto", "A1")])
        salvar_fatos("owner-b", [("fato", "projeto", "B1")])
        salvar_fatos("owner-a", [("fato", "projeto", "A2")])
        self.assertEqual(listar_memorias("owner-a")[0]["valor"], "A2")
        self.assertEqual(listar_memorias("owner-b")[0]["valor"], "B1")

    def test_exclusao_individual_e_isolada(self):
        salvar_fatos("owner-a", [("fato", "planeta", "A")])
        salvar_fatos("owner-b", [("fato", "planeta", "B")])
        tratar_comando_de_memoria("owner-a", "esqueça planeta")
        self.assertEqual(listar_memorias("owner-a"), [])
        self.assertEqual(listar_memorias("owner-b")[0]["valor"], "B")

    def test_exclusao_da_rota_usa_owner_autenticado(self):
        salvar_fatos("owner-a", [("fato", "planeta", "A")])
        salvar_fatos("owner-b", [("fato", "planeta", "B")])
        apagar_memoria("planeta", AuthContext("owner-a"))
        self.assertEqual(listar_memorias("owner-a"), [])
        self.assertEqual(listar_memorias("owner-b")[0]["valor"], "B")

    def test_esqueca_tudo_e_isolado(self):
        salvar_fatos("owner-a", [("fato", "um", "A")])
        salvar_fatos("owner-b", [("fato", "um", "B")])
        create_episode("owner-a", "Ontem conversei com Hanzo no trabalho.", "Ok.")
        create_episode("owner-b", "Ontem conversei com Ronaldo no trabalho.", "Ok.")
        tratar_comando_de_memoria("owner-a", "esqueça tudo sobre mim")
        self.assertEqual(listar_memorias("owner-a"), [])
        self.assertEqual(len(listar_memorias("owner-b")), 1)
        self.assertEqual(list_episodes("owner-a"), [])
        self.assertEqual(len(list_episodes("owner-b")), 1)

    def test_historico_e_isolado(self):
        salvar_conversa("owner-a", "A?", "A!")
        salvar_conversa("owner-b", "B?", "B!")
        self.assertEqual(
            buscar_historico("owner-a", 10),
            [{"role": "user", "content": "A?"}, {"role": "assistant", "content": "A!"}],
        )
        self.assertEqual(
            buscar_historico("owner-b", 10),
            [{"role": "user", "content": "B?"}, {"role": "assistant", "content": "B!"}],
        )

    def test_configuracoes_sao_isoladas(self):
        salvar_conversa("owner-a", "A?", "A!")
        salvar_conversa("owner-b", "B?", "B!")
        migrar_historico_legado("owner-a")
        migrar_historico_legado("owner-b")
        with database.conectar() as connection:
            rows = connection.execute(
                "SELECT owner_id, chave, valor FROM configuracoes ORDER BY owner_id"
            ).fetchall()
        self.assertEqual([row["owner_id"] for row in rows], ["owner-a", "owner-b"])
        self.assertEqual({row["chave"] for row in rows}, {"historico_inicio"})
