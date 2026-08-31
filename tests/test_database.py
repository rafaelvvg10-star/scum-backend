import sqlite3
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from app import database
from app.config import DatabaseConfig


class DatabaseAdapterTests(unittest.TestCase):
    def test_sqlite_preserva_acesso_por_nome_indice_e_dict(self):
        with tempfile.NamedTemporaryFile() as temporary, patch.object(
            database, "DB_PATH", temporary.name
        ):
            with database.conectar(DatabaseConfig(backend="sqlite")) as connection:
                connection.execute("CREATE TABLE sample (id INTEGER, nome TEXT)")
                connection.execute("INSERT INTO sample VALUES (?, ?)", (7, "Scum"))
                row = connection.execute("SELECT id, nome FROM sample").fetchone()
                self.assertEqual(row[0], 7)
                self.assertEqual(row["nome"], "Scum")
                self.assertEqual(dict(row), {"id": 7, "nome": "Scum"})

    def test_turso_e_importado_tardi_e_normaliza_description(self):
        raw_cursor = MagicMock()
        raw_cursor.description = (("id", None), ("nome", None))
        raw_cursor.rowcount = 2
        raw_cursor.fetchone.return_value = (1, "A")
        raw_cursor.fetchall.return_value = [(1, "A"), (2, "B")]
        raw_connection = MagicMock()
        raw_connection.execute.return_value = raw_cursor
        raw_connection.executemany.return_value = raw_cursor
        driver = MagicMock()
        driver.connect.return_value = raw_connection
        config = DatabaseConfig("turso", "https://db", "secret")

        with patch("app.database.importlib.import_module", return_value=driver) as imported:
            with database.conectar(config) as connection:
                cursor = connection.execute("SELECT id, nome FROM sample")
                self.assertEqual(cursor.fetchone()["nome"], "A")
                self.assertEqual(cursor.fetchall()[1][0], 2)
                self.assertEqual(cursor.rowcount, 2)
                connection.executemany("INSERT", [(1,), (2,)])
        imported.assert_called_once_with("libsql")
        driver.connect.assert_called_once_with(
            database="https://db", auth_token="secret"
        )
        raw_connection.commit.assert_called_once()
        raw_connection.rollback.assert_not_called()
        raw_connection.close.assert_called_once()
        raw_cursor.close.assert_called()

    def test_rollback_e_fechamento_na_excecao(self):
        raw = MagicMock()
        with self.assertRaisesRegex(ValueError, "falha"):
            with database.DatabaseConnection(raw):
                raise ValueError("falha")
        raw.commit.assert_not_called()
        raw.rollback.assert_called_once()
        raw.close.assert_called_once()

    def test_falha_no_commit_tenta_rollback_e_fecha(self):
        raw = MagicMock()
        raw.commit.side_effect = RuntimeError("commit")
        with self.assertRaises(RuntimeError):
            with database.DatabaseConnection(raw):
                pass
        raw.rollback.assert_called_once()
        raw.close.assert_called_once()
