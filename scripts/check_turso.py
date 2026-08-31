"""Homologação destrutiva somente para registros próprios e isolados."""

import sys
import uuid

from app.config import get_runtime_config
from app.database import conectar, iniciar_banco


def cleanup(owner_id: str) -> None:
    with conectar() as connection:
        connection.execute(
            "DELETE FROM episodio_associacoes WHERE owner_id = ?", (owner_id,)
        )
        connection.execute("DELETE FROM episodios WHERE owner_id = ?", (owner_id,))
        connection.execute("DELETE FROM memorias WHERE owner_id = ?", (owner_id,))
        connection.execute("DELETE FROM conversas WHERE owner_id = ?", (owner_id,))
        connection.execute("DELETE FROM configuracoes WHERE owner_id = ?", (owner_id,))


def main() -> int:
    test_owner = f"homologacao-{uuid.uuid4().hex}"
    turso_validated = False
    try:
        config = get_runtime_config()
        if config.environment != "production" or config.database.backend != "turso":
            raise RuntimeError("A homologação exige configuração production com Turso.")
        turso_validated = True
        iniciar_banco(config.owner_id)

        with conectar() as connection:
            connection.execute(
                """
                INSERT INTO conversas (owner_id, pergunta, resposta)
                VALUES (?, ?, ?)
                """,
                (test_owner, "checagem", "ok"),
            )
            row = connection.execute(
                "SELECT owner_id, resposta FROM conversas WHERE owner_id = ?",
                (test_owner,),
            ).fetchone()
            if row is None or row["owner_id"] != test_owner or row[1] != "ok":
                raise RuntimeError("Falha na normalização de linhas.")

        try:
            with conectar() as connection:
                connection.execute(
                    """
                    INSERT INTO configuracoes (owner_id, chave, valor)
                    VALUES (?, ?, ?)
                    """,
                    (test_owner, "rollback", "nao_persistir"),
                )
                raise RuntimeError("rollback-controlado")
        except RuntimeError as error:
            if str(error) != "rollback-controlado":
                raise

        with conectar() as connection:
            rolled_back = connection.execute(
                """
                SELECT valor FROM configuracoes
                WHERE owner_id = ? AND chave = ?
                """,
                (test_owner, "rollback"),
            ).fetchone()
            if rolled_back is not None:
                raise RuntimeError("Rollback não foi aplicado.")

        cleanup(test_owner)
        print("Homologação Turso concluída com sucesso.")
        return 0
    except Exception:
        if turso_validated:
            try:
                cleanup(test_owner)
            except Exception:
                pass
        print("Homologação Turso falhou com segurança.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
