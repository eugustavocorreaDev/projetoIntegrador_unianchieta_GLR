"""Sorteio de perguntas do conjunto de teste para a interface, e a conferência do resultado.

Fica separado do Streamlit para ser testável. As perguntas vêm da API (`/validation/questions`),
que lê o conjunto de teste do projeto só para leitura: sortear daqui não altera o arquivo nem a
avaliação oficial.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Sequence

DRAW_KINDS = {
    "all": "Qualquer pergunta",
    "answerable": "Só as que têm resposta na base",
    "unanswerable": "Só as fora da base (o sistema deve recusar)",
}


def in_pool(question: dict, kind: str) -> bool:
    if kind == "answerable":
        return bool(question.get("answerable"))
    if kind == "unanswerable":
        return not question.get("answerable")
    return True


def pick(
    questions: Sequence[dict],
    kind: str,
    asked: list[str],
    choose: Callable[[Sequence[dict]], dict] | None = None,
) -> dict | None:
    """Sorteia uma pergunta do grupo escolhido que ainda não saiu.

    `asked` guarda os ids já sorteados e é atualizado aqui. Quando todas as perguntas do grupo
    já saíram, o grupo recomeça. Devolve None se o grupo está vazio.
    """
    pool = [q for q in questions if in_pool(q, kind)]
    if not pool:
        return None
    fresh = [q for q in pool if q["id"] not in asked]
    if not fresh:
        pool_ids = {q["id"] for q in pool}
        asked[:] = [i for i in asked if i not in pool_ids]
        fresh = pool
    chosen = (choose or random.choice)(fresh)
    asked.append(chosen["id"])
    return chosen


def verdict(drawn: dict, data: dict) -> tuple[str, str]:
    """Compara o que o conjunto de teste espera com o que o sistema fez.

    Devolve (nível, texto), com nível "ok", "warn" ou "bad".
    """
    refused = bool(data.get("refused"))
    cited = sorted({c["source"] for c in data.get("citations") or []})
    if drawn.get("answerable"):
        source = drawn.get("expected_source") or "o arquivo esperado"
        expected = f"Esperado: responder citando {source}."
        if refused:
            return "bad", f"{expected} O sistema recusou (falsa recusa)."
        if source in cited:
            return "ok", f"{expected} O sistema respondeu e citou esse arquivo."
        others = ", ".join(cited) or "nenhum"
        return "warn", f"{expected} O sistema respondeu, mas citou outro arquivo ({others})."
    expected = "Esperado: recusar, porque a base não cobre esse assunto."
    if refused:
        return "ok", f"{expected} O sistema recusou."
    return "bad", f"{expected} O sistema respondeu (possível alucinação)."


def search_note(drawn: dict) -> str:
    """O que esperar quando a pergunta sorteada é feita no modo "só recuperar"."""
    if drawn.get("answerable"):
        source = drawn.get("expected_source") or "um arquivo da base"
        return f"a resposta está em {source}: veja se ele aparece entre os trechos abaixo."
    return "esse assunto não está na base: nenhum trecho abaixo deve responder à pergunta."
