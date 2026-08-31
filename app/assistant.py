import re
import time
import unicodedata
from typing import Any

from groq import Groq

from .config import (
    GROQ_API_KEY,
    GROQ_MODEL,
    MAX_OUTPUT_TOKENS,
    SYSTEM_PROMPT,
)
from .episodic_memory import episodic_context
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
    episodios: list[dict] | None = None,
) -> tuple[str, dict, dict]:
    episodios = episodios or []
    texto_memorias = texto_das_memorias(memorias) if memorias else ""
    texto_episodios = episodic_context(episodios)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
    ]

    if memorias:
        messages.append({"role": "system", "content": texto_memorias})
    if texto_episodios:
        messages.append({"role": "system", "content": texto_episodios})

    messages.extend(historico)
    messages.append({"role": "user", "content": pergunta})
    caracteres_historico = sum(
        len(mensagem["content"])
        for mensagem in historico
    )
    contexto = {
        "caracteres_sistema": len(SYSTEM_PROMPT),
        "caracteres_memorias": len(texto_memorias),
        "caracteres_episodios": len(texto_episodios),
        "caracteres_historico": caracteres_historico,
        "mensagens_historico": len(historico),
        "caracteres_pergunta": len(pergunta),
        "caracteres_total_enviado": (
            len(SYSTEM_PROMPT)
            + len(texto_memorias)
            + len(texto_episodios)
            + caracteres_historico
            + len(pergunta)
        ),
    }

    if pergunta_exige_dados_em_tempo_real(pergunta):
        desempenho = {
            "provedor": "sem_consulta",
            "modelo": None,
            "groq_total_ms": None,
            "tokens_prompt": None,
            "tokens_gerados": None,
            "tempo_geracao_ms": None,
            "tokens_por_segundo": None,
        }

        return RESPOSTA_SEM_DADOS_ATUAIS, desempenho, contexto

    try:
        if not GROQ_API_KEY:
            raise RuntimeError("GROQ_API_KEY não configurada")

        return _gerar_resposta_groq(messages, contexto)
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
        temperature=0.65,
        max_completion_tokens=MAX_OUTPUT_TOKENS,
        reasoning_effort="low",
    )
    total_ms = round((time.perf_counter_ns() - inicio) / 1_000_000, 3)
    escolha = resposta.choices[0]
    texto = _validar_texto_resposta(escolha.message.content)
    uso = getattr(resposta, "usage", None)

    desempenho = {
        "provedor": "groq",
        "modelo": GROQ_MODEL,
        "groq_total_ms": total_ms,
        "tokens_prompt": _ler_inteiro_opcional(uso, "prompt_tokens"),
        "tokens_gerados": _ler_inteiro_opcional(uso, "completion_tokens"),
        "tempo_geracao_ms": None,
        "tokens_por_segundo": None,
        "finish_reason": _ler_texto_opcional(escolha, "finish_reason"),
    }

    return texto, desempenho, contexto


def _validar_texto_resposta(conteudo: Any) -> str:
    if not isinstance(conteudo, str) or not conteudo.strip():
        raise ValueError("O provedor retornou uma resposta vazia ou inválida")

    return conteudo.strip()


def _desempenho_sem_consulta() -> dict:
    return {
        "provedor": "sem_consulta",
        "modelo": None,
        "groq_total_ms": None,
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


def _ler_texto_opcional(resposta: Any, campo: str) -> str | None:
    valor = _ler_campo(resposta, campo)

    if not isinstance(valor, str) or not valor.strip():
        return None

    return valor.strip()


def _ler_campo(resposta: Any, campo: str) -> Any:
    if isinstance(resposta, dict):
        return resposta.get(campo)

    return getattr(resposta, campo, None)
