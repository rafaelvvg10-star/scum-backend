import logging
import time
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException

from .assistant import RESPOSTA_FALHA_GERACAO, gerar_resposta
from .auth import AuthContext, require_auth
from .config import (
    GROQ_MODEL,
    HISTORY_CONTEXT_CHAR_LIMIT,
    HISTORY_LIMIT,
    MEMORY_CONTEXT_CHAR_LIMIT,
    EPISODIC_CONTEXT_CHAR_LIMIT,
    get_runtime_config,
)
from .database import conectar, iniciar_banco
from .episodic_memory import (
    create_episode,
    delete_episode,
    list_episodes,
    retrieve_episodes,
)
from .memory import (
    buscar_historico,
    encontrar_memorias,
    extrair_fatos,
    limitar_historico_por_caracteres,
    limitar_memorias_por_caracteres,
    listar_memorias,
    migrar_historico_legado,
    responder_memoria_direta,
    salvar_conversa,
    salvar_fatos,
    selecionar_historico,
    tratar_comando_de_memoria,
)


app = FastAPI(title="Sky Companion API", version="2.1.0")
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


@app.on_event("startup")
def iniciar_aplicacao() -> None:
    config = get_runtime_config()
    iniciar_banco(config.owner_id)
    migrar_historico_legado(config.owner_id)


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "provedor": "groq",
        "modelo": GROQ_MODEL,
    }


@app.get("/memorias")
def consultar_memorias(
    auth: Annotated[AuthContext, Depends(require_auth)],
) -> dict:
    memorias = listar_memorias(auth.owner_id)

    return {
        "total": len(memorias),
        "memorias": memorias,
    }


@app.get("/episodios")
def consultar_episodios(
    auth: Annotated[AuthContext, Depends(require_auth)],
) -> dict:
    episodios = list_episodes(auth.owner_id)
    return {"total": len(episodios), "episodios": episodios}


@app.delete("/episodios/{episode_id}")
def apagar_episodio(
    episode_id: int,
    auth: Annotated[AuthContext, Depends(require_auth)],
) -> dict:
    if not delete_episode(auth.owner_id, episode_id):
        raise HTTPException(status_code=404, detail="Episódio não encontrado")
    return {"apagado": episode_id}


@app.delete("/memorias/{chave}")
def apagar_memoria(
    chave: str,
    auth: Annotated[AuthContext, Depends(require_auth)],
) -> dict:
    with conectar() as conn:
        cursor = conn.execute(
            "DELETE FROM memorias WHERE owner_id = ? AND chave = ?",
            (auth.owner_id, chave),
        )
        rowcount = cursor.rowcount

    if rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Memória não encontrada",
        )

    return {"apagada": chave}


@app.post("/chat")
def conversar(
    pergunta: str,
    auth: Annotated[AuthContext, Depends(require_auth)],
) -> dict:
    inicio_requisicao = time.perf_counter_ns()
    pergunta = pergunta.strip()

    if not pergunta:
        raise HTTPException(
            status_code=400,
            detail="A pergunta não pode estar vazia",
        )

    owner_id = auth.owner_id
    resposta_de_comando = tratar_comando_de_memoria(owner_id, pergunta)

    if resposta_de_comando is not None:
        salvar_conversa(owner_id, pergunta, resposta_de_comando)
        episodio_salvo = create_episode(owner_id, pergunta, resposta_de_comando)

        resultado = {
            "pergunta": pergunta,
            "resposta": resposta_de_comando,
            "provedor": "sem_consulta",
            "modelo": None,
            "memorias_usadas": len(listar_memorias(owner_id)),
            "episodios_usados": 0,
            "episodios_salvos": int(episodio_salvo),
            "desempenho": {
                "provedor": "sem_consulta",
                "modelo": None,
                "tempo_total_ms": round(
                    (time.perf_counter_ns() - inicio_requisicao) / 1_000_000,
                    3,
                ),
                "groq_total_ms": None,
                "tokens_prompt": None,
                "tokens_gerados": None,
                "tempo_geracao_ms": None,
                "tokens_por_segundo": None,
            },
            "contexto": {
                "caracteres_sistema": 0,
                "caracteres_memorias": 0,
                "caracteres_episodios": 0,
                "caracteres_historico": 0,
                "mensagens_historico": 0,
                "caracteres_pergunta": 0,
                "caracteres_total_enviado": 0,
            },
        }
        _registrar_provedor(resultado["desempenho"])
        return resultado

    fatos = extrair_fatos(pergunta)

    if fatos:
        salvar_fatos(owner_id, fatos)

    memorias_encontradas = encontrar_memorias(owner_id, pergunta)
    resposta_memoria = responder_memoria_direta(
        pergunta,
        memorias_encontradas,
    )

    if resposta_memoria is not None:
        salvar_conversa(owner_id, pergunta, resposta_memoria)
        episodio_salvo = create_episode(owner_id, pergunta, resposta_memoria)

        resultado = {
            "pergunta": pergunta,
            "resposta": resposta_memoria,
            "provedor": "sem_consulta",
            "modelo": None,
            "memorias_usadas": len(memorias_encontradas),
            "memorias_salvas": len(fatos),
            "episodios_usados": 0,
            "episodios_salvos": int(episodio_salvo),
            "desempenho": {
                "provedor": "sem_consulta",
                "modelo": None,
                "tempo_total_ms": round(
                    (time.perf_counter_ns() - inicio_requisicao) / 1_000_000,
                    3,
                ),
                "groq_total_ms": None,
                "tokens_prompt": None,
                "tokens_gerados": None,
                "tempo_geracao_ms": None,
                "tokens_por_segundo": None,
            },
            "contexto": {
                "caracteres_sistema": 0,
                "caracteres_memorias": 0,
                "caracteres_episodios": 0,
                "caracteres_historico": 0,
                "mensagens_historico": 0,
                "caracteres_pergunta": 0,
                "caracteres_total_enviado": 0,
            },
        }
        _registrar_provedor(resultado["desempenho"])
        return resultado

    memorias = limitar_memorias_por_caracteres(
        memorias_encontradas,
        MEMORY_CONTEXT_CHAR_LIMIT,
    )
    historico_completo = buscar_historico(owner_id, HISTORY_LIMIT)
    historico_relacionado = selecionar_historico(
        pergunta,
        historico_completo,
    )
    historico = limitar_historico_por_caracteres(
        historico_relacionado,
        HISTORY_CONTEXT_CHAR_LIMIT,
    )
    episodios = retrieve_episodes(
        owner_id,
        pergunta,
        EPISODIC_CONTEXT_CHAR_LIMIT,
    )

    texto_resposta, desempenho, contexto = gerar_resposta(
        pergunta=pergunta,
        memorias=memorias,
        historico=historico,
        episodios=episodios,
    )

    salvar_conversa(owner_id, pergunta, texto_resposta)
    episodio_salvo = (
        texto_resposta != RESPOSTA_FALHA_GERACAO
        and create_episode(owner_id, pergunta, texto_resposta)
    )
    desempenho["tempo_total_ms"] = round(
        (time.perf_counter_ns() - inicio_requisicao) / 1_000_000,
        3,
    )

    resultado = {
        "pergunta": pergunta,
        "resposta": texto_resposta,
        "provedor": desempenho["provedor"],
        "modelo": desempenho["modelo"],
        "memorias_usadas": len(memorias),
        "memorias_salvas": len(fatos),
        "episodios_usados": len(episodios),
        "episodios_salvos": int(episodio_salvo),
        "desempenho": desempenho,
        "contexto": contexto,
    }
    _registrar_provedor(desempenho)
    return resultado


def _registrar_provedor(desempenho: dict) -> None:
    logger.info(
        "provedor=%s modelo=%s",
        desempenho["provedor"],
        desempenho["modelo"],
    )
