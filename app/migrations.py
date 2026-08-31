from typing import Any


class MigrationError(RuntimeError):
    """Indica um schema desconhecido ou parcialmente migrado."""


TABLES = ("conversas", "memorias", "configuracoes")
EPISODIC_TABLES = ("episodios", "episodio_associacoes")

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

EPISODIC_CREATE_STATEMENTS = (
    """
    CREATE TABLE episodios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_id TEXT NOT NULL,
        resumo TEXT NOT NULL,
        fingerprint TEXT NOT NULL,
        importancia INTEGER NOT NULL CHECK(importancia BETWEEN 1 AND 5),
        criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        ultima_recuperacao_em TEXT,
        quantidade_recuperacoes INTEGER NOT NULL DEFAULT 0,
        UNIQUE(owner_id, fingerprint),
        UNIQUE(owner_id, id)
    )
    """,
    """
    CREATE TABLE episodio_associacoes (
        owner_id TEXT NOT NULL,
        episodio_id INTEGER NOT NULL,
        tipo TEXT NOT NULL CHECK(tipo IN ('pessoa', 'assunto', 'etiqueta')),
        valor TEXT NOT NULL,
        UNIQUE(owner_id, episodio_id, tipo, valor),
        FOREIGN KEY(owner_id, episodio_id)
            REFERENCES episodios(owner_id, id) ON DELETE CASCADE
    )
    """,
    "CREATE INDEX idx_episodios_owner_tempo ON episodios(owner_id, criado_em DESC)",
    "CREATE INDEX idx_associacoes_owner_valor ON episodio_associacoes(owner_id, tipo, valor)",
    "CREATE INDEX idx_associacoes_episodio ON episodio_associacoes(episodio_id)",
)

EPISODIC_COLUMNS = {
    "episodios": (
        "id", "owner_id", "resumo", "fingerprint", "importancia",
        "criado_em", "ultima_recuperacao_em", "quantidade_recuperacoes",
    ),
    "episodio_associacoes": (
        "owner_id", "episodio_id", "tipo", "valor",
    ),
}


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


def _create_episodic_schema(connection: Any) -> None:
    for statement in EPISODIC_CREATE_STATEMENTS:
        connection.execute(statement)


def _ensure_episodic_schema(connection: Any) -> None:
    schemas = {table: _columns(connection, table) for table in EPISODIC_TABLES}
    present = {table for table, columns in schemas.items() if columns}
    if not present:
        _create_episodic_schema(connection)
        return
    if present != set(EPISODIC_TABLES):
        raise MigrationError("Schema episódico parcial.")
    if any(schemas[table] != EPISODIC_COLUMNS[table] for table in EPISODIC_TABLES):
        raise MigrationError("Schema episódico incompatível.")
    if not _has_unique_key(connection, "episodios", ("owner_id", "fingerprint")):
        raise MigrationError("Schema inconsistente em episodios.")
    if not _has_unique_key(
        connection,
        "episodio_associacoes",
        ("owner_id", "episodio_id", "tipo", "valor"),
    ):
        raise MigrationError("Schema inconsistente em episodio_associacoes.")
    episode_indexes = {
        row["name"]
        for row in connection.execute("PRAGMA index_list(episodios)").fetchall()
    }
    association_indexes = {
        row["name"]
        for row in connection.execute(
            "PRAGMA index_list(episodio_associacoes)"
        ).fetchall()
    }
    if "idx_episodios_owner_tempo" not in episode_indexes or not {
        "idx_associacoes_owner_valor", "idx_associacoes_episodio"
    }.issubset(association_indexes):
        raise MigrationError("Índices episódicos ausentes.")
    foreign_keys = connection.execute(
        "PRAGMA foreign_key_list(episodio_associacoes)"
    ).fetchall()
    pairs = {(row["from"], row["to"]) for row in foreign_keys}
    if pairs != {("owner_id", "owner_id"), ("episodio_id", "id")}:
        raise MigrationError("Integridade episódica incompatível.")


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
        _create_episodic_schema(connection)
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
        _ensure_episodic_schema(connection)
        return
    if set(states.values()) == {"final"}:
        _validate_final_constraints(connection)
        _ensure_episodic_schema(connection)
        return
    raise MigrationError("Schema inconsistente ou parcialmente migrado.")
