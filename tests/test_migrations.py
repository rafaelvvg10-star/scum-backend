import os
import tempfile
import unittest
from unittest.mock import patch

from app import database
from app.migrations import FINAL_COLUMNS, MigrationError


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.original_path = database.DB_PATH
        database.DB_PATH = os.path.join(self.directory.name, "migration.db")

    def tearDown(self):
        database.DB_PATH = self.original_path
        self.directory.cleanup()

    def _legacy_schema(self):
        with database.conectar() as connection:
            connection.execute(
                "CREATE TABLE conversas (id INTEGER PRIMARY KEY AUTOINCREMENT, pergunta TEXT NOT NULL, resposta TEXT NOT NULL)"
            )
            connection.execute(
                """
                CREATE TABLE memorias (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    categoria TEXT NOT NULL,
                    chave TEXT NOT NULL UNIQUE,
                    valor TEXT NOT NULL,
                    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    atualizado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.execute(
                "CREATE TABLE configuracoes (chave TEXT PRIMARY KEY, valor TEXT NOT NULL)"
            )

    def _columns(self, table):
        with database.conectar() as connection:
            return tuple(
                row["name"]
                for row in connection.execute(
                    f"PRAGMA table_info({table})"
                ).fetchall()
            )

    def test_banco_vazio_recebe_schema_final_diretamente(self):
        database.iniciar_banco("owner-a")
        for table, columns in FINAL_COLUMNS.items():
            self.assertEqual(self._columns(table), columns)

    def test_migra_legado_preservando_dados_ids_e_timestamps(self):
        self._legacy_schema()
        with database.conectar() as connection:
            connection.execute(
                "INSERT INTO conversas (id, pergunta, resposta) VALUES (?, ?, ?)",
                (41, "pergunta", "resposta"),
            )
            connection.execute(
                """
                INSERT INTO memorias (
                    id, categoria, chave, valor, criado_em, atualizado_em
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (17, "fato", "nome", "Ada", "2020-01-02", "2021-03-04"),
            )
            connection.execute(
                "INSERT INTO configuracoes (chave, valor) VALUES (?, ?)",
                ("historico_inicio", "12"),
            )

        database.iniciar_banco("owner-legado")
        with database.conectar() as connection:
            conversa = connection.execute("SELECT * FROM conversas").fetchone()
            memoria = connection.execute("SELECT * FROM memorias").fetchone()
            config = connection.execute("SELECT * FROM configuracoes").fetchone()
        self.assertEqual((conversa["id"], conversa["owner_id"]), (41, "owner-legado"))
        self.assertEqual((conversa["pergunta"], conversa["resposta"]), ("pergunta", "resposta"))
        self.assertEqual((memoria["id"], memoria["owner_id"]), (17, "owner-legado"))
        self.assertEqual((memoria["valor"], memoria["criado_em"], memoria["atualizado_em"]), ("Ada", "2020-01-02", "2021-03-04"))
        self.assertEqual((config["owner_id"], config["valor"]), ("owner-legado", "12"))

    def test_migracao_e_idempotente(self):
        database.iniciar_banco("owner-a")
        database.iniciar_banco("owner-a")
        self.assertEqual(self._columns("memorias"), FINAL_COLUMNS["memorias"])

    def test_migracao_aditiva_preserva_schema_checkpoint_2(self):
        database.iniciar_banco("owner-a")
        with database.conectar() as connection:
            connection.execute("DROP TABLE episodio_associacoes")
            connection.execute("DROP TABLE episodios")
            connection.execute(
                "INSERT INTO memorias (owner_id, categoria, chave, valor) VALUES (?, ?, ?, ?)",
                ("owner-a", "fato", "nome", "Ada"),
            )
        database.iniciar_banco("owner-a")
        with database.conectar() as connection:
            value = connection.execute("SELECT valor FROM memorias").fetchone()[0]
        self.assertEqual(value, "Ada")
        self.assertTrue(self._columns("episodios"))

    def test_schema_parcial_falha_e_faz_rollback(self):
        with database.conectar() as connection:
            connection.execute(
                "CREATE TABLE conversas (id INTEGER PRIMARY KEY, pergunta TEXT, resposta TEXT)"
            )
        with self.assertRaises(MigrationError):
            database.iniciar_banco("owner-a")
        self.assertEqual(self._columns("conversas"), ("id", "pergunta", "resposta"))
        self.assertEqual(self._columns("memorias"), ())

    def test_schema_episodico_parcial_falha_sem_destruir_dados(self):
        database.iniciar_banco("owner-a")
        with database.conectar() as connection:
            connection.execute("DROP TABLE episodio_associacoes")
            connection.execute(
                "INSERT INTO memorias (owner_id, categoria, chave, valor) VALUES (?, ?, ?, ?)",
                ("owner-a", "fato", "nome", "Ada"),
            )
        with self.assertRaises(MigrationError):
            database.iniciar_banco("owner-a")
        with database.conectar() as connection:
            value = connection.execute("SELECT valor FROM memorias").fetchone()[0]
        self.assertEqual(value, "Ada")

    def test_schema_episodico_sem_indice_falha_claramente(self):
        database.iniciar_banco("owner-a")
        with database.conectar() as connection:
            connection.execute("DROP INDEX idx_episodios_owner_tempo")
        with self.assertRaises(MigrationError):
            database.iniciar_banco("owner-a")

    def test_falha_durante_recriacao_reverte_renomes(self):
        self._legacy_schema()
        with patch(
            "app.migrations._create_schema",
            side_effect=RuntimeError("falha controlada"),
        ), self.assertRaisesRegex(RuntimeError, "falha controlada"):
            database.iniciar_banco("owner-a")
        self.assertEqual(self._columns("conversas"), ("id", "pergunta", "resposta"))
        with database.conectar() as connection:
            legacy = connection.execute(
                "PRAGMA table_info(legacy_conversas)"
            ).fetchall()
        self.assertEqual(legacy, [])

    def test_falha_na_criacao_episodica_reverte_migracao_inteira(self):
        with patch(
            "app.migrations._create_episodic_schema",
            side_effect=RuntimeError("falha episódica"),
        ), self.assertRaisesRegex(RuntimeError, "falha episódica"):
            database.iniciar_banco("owner-a")
        self.assertEqual(self._columns("conversas"), ())
        self.assertEqual(self._columns("episodios"), ())
