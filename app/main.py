import logging
import time

from fastapi import FastAPI, HTTPException

from .assistant import gerar_resposta, listar_modelos_ollama
from .config import (
    GROQ_MODEL,
    HISTORY_CONTEXT_CHAR_LIMIT,
    HISTORY_LIMIT,
    MEMORY_CONTEXT_CHAR_LIMIT,
    MODEL,
)
from .database import conectar, iniciar_banco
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
    iniciar_banco()
    migrar_historico_legado()


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "modelo": MODEL,
    }


@app.get("/memorias")
def consultar_memorias() -> dict:
    memorias = listar_memorias()

    return {
        "total": len(memorias),
        "memorias": memorias,
    }


@app.get("/modelos")
def consultar_modelos() -> dict:
    try:
        modelos_ollama = listar_modelos_ollama()
    except Exception as erro:
        raise HTTPException(
            status_code=503,
            detail="Não foi possível consultar os modelos locais do Ollama.",
        ) from erro

    return {
        "padrao": {
            "provedor": "groq",
            "modelo": GROQ_MODEL,
        },
        "modelos_groq": [GROQ_MODEL],
        "modelos_ollama": modelos_ollama,
    }


@app.delete("/memorias/{chave}")
def apagar_memoria(chave: str) -> dict:
    with conectar() as conn:
        cursor = conn.execute(
            "DELETE FROM memorias WHERE chave = ?",
            (chave,),
        )

    if cursor.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Memória não encontrada",
        )

    return {"apagada": chave}


@app.post("/chat")
def conversar(
    pergunta: str,
    provedor: str | None = None,
    modelo: str | None = None,
) -> dict:
    inicio_requisicao = time.perf_counter_ns()
    pergunta = pergunta.strip()

    if not pergunta:
        raise HTTPException(
            status_code=400,
            detail="A pergunta não pode estar vazia",
        )

    provedor_selecionado, modelo_selecionado = _resolver_selecao_modelo(
        provedor,
        modelo,
    )

    resposta_de_comando = tratar_comando_de_memoria(pergunta)

    if resposta_de_comando is not None:
        salvar_conversa(pergunta, resposta_de_comando)

        resultado = {
            "pergunta": pergunta,
            "resposta": resposta_de_comando,
            "provedor": "sem_consulta",
            "modelo": None,
            "memorias_usadas": len(listar_memorias()),
            "desempenho": {
                "provedor": "sem_consulta",
                "modelo": None,
                "tempo_total_ms": round(
                    (time.perf_counter_ns() - inicio_requisicao) / 1_000_000,
                    3,
                ),
                "groq_total_ms": None,
                "ollama_total_ms": None,
                "ollama_carregamento_ms": None,
                "tokens_prompt": None,
                "tokens_gerados": None,
                "tempo_geracao_ms": None,
                "tokens_por_segundo": None,
            },
            "contexto": {
                "caracteres_sistema": 0,
                "caracteres_memorias": 0,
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
        salvar_fatos(fatos)

    memorias_encontradas = encontrar_memorias(pergunta)
    resposta_memoria = responder_memoria_direta(
        pergunta,
        memorias_encontradas,
    )

    if resposta_memoria is not None:
        salvar_conversa(pergunta, resposta_memoria)

        resultado = {
            "pergunta": pergunta,
            "resposta": resposta_memoria,
            "provedor": "sem_consulta",
            "modelo": None,
            "memorias_usadas": len(memorias_encontradas),
            "memorias_salvas": len(fatos),
            "desempenho": {
                "provedor": "sem_consulta",
                "modelo": None,
                "tempo_total_ms": round(
                    (time.perf_counter_ns() - inicio_requisicao) / 1_000_000,
                    3,
                ),
                "groq_total_ms": None,
                "ollama_total_ms": None,
                "ollama_carregamento_ms": None,
                "tokens_prompt": None,
                "tokens_gerados": None,
                "tempo_geracao_ms": None,
                "tokens_por_segundo": None,
            },
            "contexto": {
                "caracteres_sistema": 0,
                "caracteres_memorias": 0,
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
    historico_completo = buscar_historico(HISTORY_LIMIT)
    historico_relacionado = selecionar_historico(
        pergunta,
        historico_completo,
    )
    historico = limitar_historico_por_caracteres(
        historico_relacionado,
        HISTORY_CONTEXT_CHAR_LIMIT,
    )

    texto_resposta, desempenho, contexto = gerar_resposta(
        pergunta=pergunta,
        memorias=memorias,
        historico=historico,
        provedor=provedor_selecionado,
        modelo=modelo_selecionado,
    )

    salvar_conversa(pergunta, texto_resposta)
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


def _resolver_selecao_modelo(
    provedor: str | None,
    modelo: str | None,
) -> tuple[str | None, str | None]:
    provedor_normalizado = (provedor or "automatico").strip().lower()
    modelo_normalizado = modelo.strip() if modelo and modelo.strip() else None

    if provedor_normalizado not in {"automatico", "groq", "ollama"}:
        raise HTTPException(
            status_code=400,
            detail="Provedor inválido. Use automatico, groq ou ollama.",
        )

    if provedor_normalizado == "groq":
        if modelo_normalizado not in {None, GROQ_MODEL}:
            raise HTTPException(
                status_code=400,
                detail="Modelo inválido para o provedor Groq.",
            )

        return "groq", GROQ_MODEL

    if provedor_normalizado == "automatico" and modelo_normalizado in {
        None,
        GROQ_MODEL,
    }:
        return None, None

    modelo_local = modelo_normalizado or MODEL

    try:
        modelos_disponiveis = listar_modelos_ollama()
    except Exception as erro:
        raise HTTPException(
            status_code=503,
            detail="Não foi possível consultar os modelos locais do Ollama.",
        ) from erro

    if modelo_local not in modelos_disponiveis:
        raise HTTPException(
            status_code=400,
            detail="O modelo local solicitado não está disponível no Ollama.",
        )

    return "ollama", modelo_local
