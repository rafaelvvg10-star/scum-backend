from typing import Any


class MigrationError(RuntimeError):
    """Indica um schema desconhecido ou parcialmente migrado."""


TABLES = ("conversas", "memorias", "configuracoes")

LEGACY_COLUMNS = {
    "conversas": ("id", "pergunta", "resposta"),
    "memorias": (
        "id", "categoria", "chave", "valor", "criado_em", "atualizado_em",
    ),
    "configuracoes": ("chave", "valor"),
}

FINAL_COLUMNS = {
    "conversas": ("id", "owner_id", "pergunta", "resposta"),
    "memorias": (
        "id", "owner_id", "categoria", "chave", "valor", "criado_em",
        "atualizado_em",
    ),
    "configuracoes": ("owner_id", "chave", "valor"),
}

CREATE_STATEMENTS = (
    """
    CREATE TABLE conversas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id TEXT NOT NULL,
        pergunta TEXT NOT NULL,
        resposta TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE memorias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id TEXT NOT NULL,
        categoria TEXT NOT NULL,
        chave TEXT NOT NULL,
        valor TEXT NOT NULL,
        criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        atualizado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(owner_id, chave)
    )
    """,
    """
    CREATE TABLE configuracoes (
        owner_id TEXT NOT NULL,
        chave TEXT NOT NULL,
        valor TEXT NOT NULL,
        PRIMARY KEY(owner_id, chave)
    )
    """,
)


def _columns(connection: Any, table: str) -> tuple[str, ...]:
    rows = connection.execute(f"PRAGMA table_info({table})").fetchall()
    return tuple(row["name"] for row in rows)


def _primary_key(connection: Any, table: str) -> tuple[str, ...]:
    rows = connection.execute(f"PRAGMA table_info({table})").fetchall()
    keyed = sorted((row["pk"], row["name"]) for row in rows if row["pk"])
    return tuple(name for _, name in keyed)


def _has_unique_key(
    connection: Any,
    table: str,
    expected: tuple[str, ...],
) -> bool:
    indexes = connection.execute(f"PRAGMA index_list({table})").fetchall()
    for index in indexes:
        if not index["unique"]:
            continue
        name = index["name"]
        columns = connection.execute(
            "SELECT name FROM pragma_index_info(?) ORDER BY seqno",
            (name,),
        ).fetchall()
        if tuple(row["name"] for row in columns) == expected:
            return True
    return False


def _create_schema(connection: Any) -> None:
    for statement in CREATE_STATEMENTS:
        connection.execute(statement)


def _validate_final_constraints(connection: Any) -> None:
    if _primary_key(connection, "conversas") != ("id",):
        raise MigrationError("Schema inconsistente em conversas.")
    if _primary_key(connection, "memorias") != ("id",):
        raise MigrationError("Schema inconsistente em memorias.")
    if not _has_unique_key(connection, "memorias", ("owner_id", "chave")):
        raise MigrationError("Schema inconsistente em memorias.")
    if _primary_key(connection, "configuracoes") != ("owner_id", "chave"):
        raise MigrationError("Schema inconsistente em configuracoes.")


def _migrate_legacy(connection: Any, owner_id: str) -> None:
    if _primary_key(connection, "conversas") != ("id",):
        raise MigrationError("Schema legado inconsistente em conversas.")
    if _primary_key(connection, "memorias") != ("id",) or not _has_unique_key(
        connection, "memorias", ("chave",)
    ):
        raise MigrationError("Schema legado inconsistente em memorias.")
    if _primary_key(connection, "configuracoes") != ("chave",):
        raise MigrationError("Schema legado inconsistente em configuracoes.")

    for table in TABLES:
        connection.execute(f"ALTER TABLE {table} RENAME TO legacy_{table}")

    _create_schema(connection)
    connection.execute(
        """
        INSERT INTO conversas (id, owner_id, pergunta, resposta)
        SELECT id, ?, pergunta, resposta FROM legacy_conversas
        """,
        (owner_id,),
    )
    connection.execute(
        """
        INSERT INTO memorias (
            id, owner_id, categoria, chave, valor, criado_em, atualizado_em
        )
        SELECT id, ?, categoria, chave, valor, criado_em, atualizado_em
        FROM legacy_memorias
        """,
        (owner_id,),
    )
    connection.execute(
        """
        INSERT INTO configuracoes (owner_id, chave, valor)
        SELECT ?, chave, valor FROM legacy_configuracoes
        """,
        (owner_id,),
    )
    for table in TABLES:
        connection.execute(f"DROP TABLE legacy_{table}")


def migrate(connection: Any, owner_id: str) -> None:
    schemas = {table: _columns(connection, table) for table in TABLES}
    present = {table for table, columns in schemas.items() if columns}

    if not present:
        _create_schema(connection)
        return
    if present != set(TABLES):
        raise MigrationError("Schema parcial: tabelas obrigatórias ausentes.")

    states = {
        table: (
            "legacy" if columns == LEGACY_COLUMNS[table]
            else "final" if columns == FINAL_COLUMNS[table]
            else "unknown"
        )
        for table, columns in schemas.items()
    }
    if set(states.values()) == {"legacy"}:
        _migrate_legacy(connection, owner_id)
        return
    if set(states.values()) == {"final"}:
        _validate_final_constraints(connection)
        return
    raise MigrationError("Schema inconsistente ou parcialmente migrado.")
