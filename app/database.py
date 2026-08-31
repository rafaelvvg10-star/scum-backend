import importlib
import sqlite3
from collections.abc import Iterable, Iterator, Mapping, Sequence
from typing import Any

from .config import DB_PATH, DatabaseConfig, get_database_config


class DatabaseRow(Sequence[Any]):
    def __init__(self, columns: Sequence[str], values: Sequence[Any]) -> None:
        self._columns = tuple(columns)
        self._values = tuple(values)
        self._indexes = {name: index for index, name in enumerate(self._columns)}

    def __getitem__(self, key: int | slice | str) -> Any:
        if isinstance(key, str):
            return self._values[self._indexes[key]]
        return self._values[key]

    def __iter__(self) -> Iterator[Any]:
        return iter(self._values)

    def __len__(self) -> int:
        return len(self._values)

    def keys(self) -> tuple[str, ...]:
        return self._columns


class DatabaseCursor:
    def __init__(self, cursor: Any) -> None:
        self._cursor = cursor
        description = cursor.description or ()
        self._columns = tuple(column[0] for column in description)
        self.rowcount = cursor.rowcount

    def _normalize(self, row: Any) -> DatabaseRow | None:
        if row is None:
            return None
        if isinstance(row, Mapping):
            values = tuple(row[column] for column in self._columns)
        else:
            values = tuple(row)
        return DatabaseRow(self._columns, values)

    def fetchone(self) -> DatabaseRow | None:
        return self._normalize(self._cursor.fetchone())

    def fetchall(self) -> list[DatabaseRow]:
        rows = []
        for row in self._cursor.fetchall():
            normalized = self._normalize(row)
            if normalized is not None:
                rows.append(normalized)
        return rows

    def close(self) -> None:
        if self._cursor is not None:
            cursor, self._cursor = self._cursor, None
            close = getattr(cursor, "close", None)
            if close is not None:
                close()


class DatabaseConnection:
    def __init__(self, connection: Any) -> None:
        self._connection = connection
        self._cursors: list[DatabaseCursor] = []

    def execute(
        self,
        statement: str,
        parameters: Sequence[Any] = (),
    ) -> DatabaseCursor:
        return self._wrap(self._connection.execute(statement, parameters))

    def executemany(
        self,
        statement: str,
        parameters: Iterable[Sequence[Any]],
    ) -> DatabaseCursor:
        return self._wrap(self._connection.executemany(statement, parameters))

    def _wrap(self, cursor: Any) -> DatabaseCursor:
        wrapped = DatabaseCursor(cursor)
        self._cursors.append(wrapped)
        return wrapped

    def __enter__(self) -> "DatabaseConnection":
        return self

    def __exit__(self, exc_type: Any, exc_value: Any, traceback: Any) -> bool:
        try:
            if exc_type is None:
                try:
                    self._connection.commit()
                except Exception:
                    self._connection.rollback()
                    raise
            else:
                self._connection.rollback()
        finally:
            for cursor in self._cursors:
                cursor.close()
            self._connection.close()
        return False


def conectar(config: DatabaseConfig | None = None) -> DatabaseConnection:
    selected = config or get_database_config()
    if selected.backend == "turso":
        driver = importlib.import_module("turso_serverless")
        raw_connection = driver.connect(
            selected.database_url,
            auth_token=selected.auth_token,
        )
    else:
        raw_connection = sqlite3.connect(DB_PATH, timeout=10)
    return DatabaseConnection(raw_connection)


def iniciar_banco() -> None:
    with conectar() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS conversas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pergunta TEXT NOT NULL,
                resposta TEXT NOT NULL
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS memorias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                categoria TEXT NOT NULL,
                chave TEXT NOT NULL UNIQUE,
                valor TEXT NOT NULL,
                criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                atualizado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS configuracoes (
                chave TEXT PRIMARY KEY,
                valor TEXT NOT NULL
            )
            """
        )
