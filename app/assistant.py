import re
import time
import unicodedata
from typing import Any

import ollama
from groq import Groq

from .config import (
    GROQ_API_KEY,
    GROQ_MODEL,
    MAX_OUTPUT_TOKENS,
    MODEL,
    SYSTEM_PROMPT,
)
from .memory import texto_das_memorias


RESPOSTA_SEM_DADOS_ATUAIS = (
    "Não consigo consultar informações atualizadas em tempo real agora."
)
RESPOSTA_FALHA_GERACAO = (
    "Não consegui formular uma resposta agora. Tente novamente em instantes."
)


def pergunta_exige_dados_em_tempo_real(pergunta: str) -> bool:
    texto = unicodedata.normalize("NFKD", pergunta)
    texto = "".join(
        caractere
        for caractere in texto
        if not unicodedata.combining(caractere)
    )
    texto = re.sub(r"\s+", " ", texto.lower()).strip()

    if re.match(r"^(?:o que (?:e|sao)|como funciona|explique)", texto):
        return False

    assuntos_atuais = (
        r"\b(?:clima|tempo|temperatura|previsao do tempo|vai chover)\b",
        r"\b(?:noticia|noticias|ultimas noticias)\b",
        r"\b(?:preco|precos|cotacao|cotacoes|valor do dolar|valor do euro)\b",
        r"\b(?:horario|horarios|que horas)\b",
        r"\b(?:placar|placares|resultado do jogo|resultados dos jogos)\b",
        r"\b(?:transito|congestionamento|engarrafamento)\b",
    )

    return any(re.search(padrao, texto) for padrao in assuntos_atuais)


def gerar_resposta(
    pergunta: str,
    memorias: list[dict],
    historico: list[dict],
    provedor: str | None = None,
    modelo: str | None = None,
) -> tuple[str, dict, dict]:
    texto_memorias = texto_das_memorias(memorias) if memorias else ""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
    ]

    if memorias:
        messages.append({"role": "system", "content": texto_memorias})

    messages.extend(historico)
    messages.append({"role": "user", "content": pergunta})
    caracteres_historico = sum(
        len(mensagem["content"])
        for mensagem in historico
    )
    contexto = {
        "caracteres_sistema": len(SYSTEM_PROMPT),
        "caracteres_memorias": len(texto_memorias),
        "caracteres_historico": caracteres_historico,
        "mensagens_historico": len(historico),
        "caracteres_pergunta": len(pergunta),
        "caracteres_total_enviado": (
            len(SYSTEM_PROMPT)
            + len(texto_memorias)
            + caracteres_historico
            + len(pergunta)
        ),
    }

    if pergunta_exige_dados_em_tempo_real(pergunta):
        desempenho = {
            "provedor": "sem_consulta",
            "modelo": None,
            "groq_total_ms": None,
            "ollama_total_ms": None,
            "ollama_carregamento_ms": None,
            "tokens_prompt": None,
            "tokens_gerados": None,
            "tempo_geracao_ms": None,
            "tokens_por_segundo": None,
        }

        return RESPOSTA_SEM_DADOS_ATUAIS, desempenho, contexto

    if provedor != "ollama" and GROQ_API_KEY:
        try:
            return _gerar_resposta_groq(messages, contexto)
        except Exception:
            # A indisponibilidade da Groq nunca deve interromper o chat.
            pass

    try:
        return _gerar_resposta_ollama(
            messages,
            contexto,
            modelo=modelo if provedor == "ollama" else MODEL,
        )
    except Exception:
        return RESPOSTA_FALHA_GERACAO, _desempenho_sem_consulta(), contexto


def _gerar_resposta_groq(
    messages: list[dict],
    contexto: dict,
) -> tuple[str, dict, dict]:
    inicio = time.perf_counter_ns()
    resposta = Groq(api_key=GROQ_API_KEY).chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0.2,
        max_tokens=MAX_OUTPUT_TOKENS,
    )
    total_ms = round((time.perf_counter_ns() - inicio) / 1_000_000, 3)
    texto = _validar_texto_resposta(resposta.choices[0].message.content)
    uso = getattr(resposta, "usage", None)

    desempenho = {
        "provedor": "groq",
        "modelo": GROQ_MODEL,
        "groq_total_ms": total_ms,
        "ollama_total_ms": None,
        "ollama_carregamento_ms": None,
        "tokens_prompt": _ler_inteiro_opcional(uso, "prompt_tokens"),
        "tokens_gerados": _ler_inteiro_opcional(uso, "completion_tokens"),
        "tempo_geracao_ms": None,
        "tokens_por_segundo": None,
    }

    return texto, desempenho, contexto


def _gerar_resposta_ollama(
    messages: list[dict],
    contexto: dict,
    modelo: str = MODEL,
) -> tuple[str, dict, dict]:
    resposta = ollama.chat(
        model=modelo,
        messages=messages,
        options={
            "temperature": 0.2,
            "num_predict": MAX_OUTPUT_TOKENS,
        },
    )

    texto = _validar_texto_resposta(resposta["message"]["content"])
    total_duration = _ler_inteiro_opcional(resposta, "total_duration")
    load_duration = _ler_inteiro_opcional(resposta, "load_duration")
    prompt_eval_count = _ler_inteiro_opcional(resposta, "prompt_eval_count")
    eval_count = _ler_inteiro_opcional(resposta, "eval_count")
    eval_duration = _ler_inteiro_opcional(resposta, "eval_duration")

    tokens_por_segundo = None
    if eval_count is not None and eval_duration is not None and eval_duration > 0:
        tokens_por_segundo = round(eval_count * 1_000_000_000 / eval_duration, 2)

    desempenho = {
        "provedor": "ollama",
        "modelo": modelo,
        "groq_total_ms": None,
        "ollama_total_ms": _nanos_para_ms(total_duration),
        "ollama_carregamento_ms": _nanos_para_ms(load_duration),
        "tokens_prompt": prompt_eval_count,
        "tokens_gerados": eval_count,
        "tempo_geracao_ms": _nanos_para_ms(eval_duration),
        "tokens_por_segundo": tokens_por_segundo,
    }

    return texto, desempenho, contexto


def listar_modelos_ollama() -> list[str]:
    resposta = ollama.list()
    modelos = _ler_campo(resposta, "models") or []
    nomes = {
        nome.strip()
        for item in modelos
        if isinstance((nome := _ler_campo(item, "model")), str)
        and nome.strip()
    }

    return sorted(nomes, key=str.casefold)


def _validar_texto_resposta(conteudo: Any) -> str:
    if not isinstance(conteudo, str) or not conteudo.strip():
        raise ValueError("O provedor retornou uma resposta vazia ou inválida")

    return conteudo.strip()


def _desempenho_sem_consulta() -> dict:
    return {
        "provedor": "sem_consulta",
        "modelo": None,
        "groq_total_ms": None,
        "ollama_total_ms": None,
        "ollama_carregamento_ms": None,
        "tokens_prompt": None,
        "tokens_gerados": None,
        "tempo_geracao_ms": None,
        "tokens_por_segundo": None,
    }


def _ler_inteiro_opcional(resposta: Any, campo: str) -> int | None:
    valor = _ler_campo(resposta, campo)

    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return None

    return int(valor)


def _ler_campo(resposta: Any, campo: str) -> Any:
    if isinstance(resposta, dict):
        return resposta.get(campo)

    return getattr(resposta, campo, None)


def _nanos_para_ms(duracao: int | None) -> float | None:
    if duracao is None:
        return None

    return round(duracao / 1_000_000, 3)
