"""Testes da interface com o AppTest do Streamlit, com a API simulada (sem rede)."""

import random
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
import httpx  # noqa: E402
import streamlit as st  # noqa: E402
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = str(Path(__file__).resolve().parents[1] / "src" / "ui" / "app.py")

HEALTH = {"status": "ok", "qdrant": True, "ollama": True, "collections": {"recursive": 30}}
CHUNK = {
    "rank": 1,
    "chunk_id": "c1",
    "source": "testes.md",
    "section": "Testes > Sobrescrevendo dependências",
    "text": "Use o dicionário app.dependency_overrides.",
    "score": 0.91,
    "vector_score": 0.7,
    "bm25_score": 5.0,
    "rerank_score": 0.91,
    "stages": ["vector", "bm25", "rrf", "rerank"],
}
DOCS = [
    {
        "source": "testes.md",
        "title": "Testes",
        "chars": 1200,
        "sections": 4,
        "chunks": {"fixed": 2, "recursive": 4},
    },
    {
        "source": "seguranca.md",
        "title": "Segurança",
        "chars": 900,
        "sections": 3,
        "chunks": {"fixed": 2, "recursive": 3},
    },
]
DOC_DETAIL = {
    "source": "testes.md",
    "title": "Testes",
    "path": "data/raw_docs/testes.md",
    "text": "# Testes\n\nUse o dicionário app.dependency_overrides.",
    "sections": ["Testes"],
    "strategy": "recursive",
    "chunks": [{"index": 0, "section": "Testes", "text": CHUNK["text"], "chars": 42}],
}
QUESTIONS = [
    {
        "id": "q01",
        "question": "Como sobrescrever uma dependência?",
        "answerable": True,
        "expected_source": "testes.md",
        "expected_snippets": ["dependency_overrides"],
    },
    {
        "id": "q02",
        "question": "Como proteger uma rota?",
        "answerable": True,
        "expected_source": "seguranca.md",
        "expected_snippets": ["OAuth2PasswordBearer"],
    },
    {"id": "u01", "question": "Como configurar GraphQL?", "answerable": False},
]


def _answer(refused: bool) -> dict:
    return {
        "answer": "Não encontrei essa informação na documentação indexada."
        if refused
        else "Use `app.dependency_overrides` [1].",
        "refused": refused,
        "refusal_reason": "ungrounded_answer" if refused else None,
        "citations": []
        if refused
        else [
            {
                "id": 1,
                "source": "testes.md",
                "section": CHUNK["section"],
                "chunk_id": "c1",
                "excerpt": CHUNK["text"],
            }
        ],
        "retrieved": [CHUNK],
        "strategy": "recursive",
        "mode": "hybrid",
        "mode_effective": "hybrid",
        "latency_ms": 1234.0,
        "timings_ms": {"retrieval": 100.0, "generation": 1100.0},
    }


def _retrieval_rows(ids: list[str]) -> list[dict]:
    by_id = {q["id"]: q for q in QUESTIONS}
    return [
        {
            "id": qid,
            "question": by_id[qid]["question"],
            "expected_source": by_id[qid]["expected_source"],
            "rank": 1 if qid == "q01" else None,
            "hit": qid == "q01",
            "retrieved_sources": ["testes.md"],
            "strategy": "recursive",
            "mode_effective": "hybrid_rerank",
            "latency_ms": 10.0,
        }
        for qid in ids
    ]


@pytest.fixture
def fake_api(monkeypatch):
    """API simulada: responde cada endpoint pelo caminho e guarda o que foi enviado."""
    state = {
        "answer": _answer(False),
        "fail": False,
        "health": HEALTH,
        "posts": [],
        "no_questions": False,
    }

    def fake_get(url, **kwargs):
        path = url.removeprefix("http://localhost:8000")
        if path == "/health":
            body = state["health"]
        elif path == "/documents":
            body = DOCS
        elif path.startswith("/documents/"):
            body = DOC_DETAIL
        elif path == "/validation/questions":
            if state["no_questions"]:
                err = {"detail": "indisponível"}
                return httpx.Response(500, json=err, request=httpx.Request("GET", url))
            body = QUESTIONS
        else:
            return httpx.Response(404, json={"detail": "?"}, request=httpx.Request("GET", url))
        return httpx.Response(200, json=body, request=httpx.Request("GET", url))

    def fake_post(url, json=None, **kwargs):
        state["posts"].append((url, json))
        if state["fail"]:
            raise httpx.ConnectError("recusado")
        if url.endswith("/validation/retrieval"):
            body = {"rows": _retrieval_rows(json["ids"])}
        elif json and json.get("question") == "Como configurar GraphQL?":
            body = _answer(True)
        else:
            body = state["answer"]
        return httpx.Response(200, json=body, request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx, "get", fake_get)
    monkeypatch.setattr(httpx, "post", fake_post)
    st.cache_data.clear()  # as chamadas GET são cacheadas entre execuções no mesmo processo
    return state


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    return at


def _ask(question: str) -> AppTest:
    at = _app()
    at.chat_input[0].set_value(question).run()  # equivale a digitar e teclar Enter
    return at


def _html(at: AppTest) -> str:
    return "\n".join(m.value for m in at.markdown)


def _button(at: AppTest, text: str):
    return next(b for b in at.button if text in b.label)


def test_enter_in_chat_input_sends_the_question(fake_api):
    at = _ask("Como sobrescrever uma dependência?")
    assert not at.exception
    url, payload = fake_api["posts"][-1]
    assert url.endswith("/ask")
    assert payload["question"] == "Como sobrescrever uma dependência?"
    assert "image_base64" not in payload
    assert '<div class="rag-user">Como sobrescrever uma dependência?</div>' in _html(at)
    assert [m.name for m in at.chat_message] == ["user", "assistant"]


def test_conversation_keeps_history_like_a_chat(fake_api):
    at = _ask("Primeira pergunta sobre dependências")
    at.chat_input[0].set_value("Segunda pergunta sobre dependências").run()
    # O AppTest mantém elementos da execução interrompida pelo st.rerun(); o navegador os
    # descarta. Uma nova execução, sem entrada, mostra a tela como o usuário a vê.
    at.run()
    assert [m.name for m in at.chat_message] == ["user", "assistant"] * 2
    page = _html(at)
    assert page.index("Primeira pergunta") < page.index("Segunda pergunta")
    # Só a resposta mais recente lista todos os trechos; as antigas mostram as fontes citadas
    assert page.count("Todos os trechos enviados ao modelo") == 1
    assert page.count("Fontes citadas") == 2
    assert not any("GraphQL" in b.label for b in at.button)  # exemplos somem depois da 1ª


def test_new_chat_clears_the_conversation(fake_api):
    at = _ask("Uma pergunta qualquer")
    _button(at, "Nova conversa").click()
    at.run()
    assert at.chat_message == [] or len(at.chat_message) == 0
    assert any("GraphQL" in b.label for b in at.button)  # exemplos voltam


def test_renders_answer_with_citation_badges_and_sources(fake_api):
    at = _ask("Como sobrescrever uma dependência?")
    page = _html(at)
    assert "Resposta fundamentada" in page
    assert '<span class="cite">1</span>' in page
    assert "<code>app.dependency_overrides</code>" in page
    assert "data/raw_docs/testes.md" in page  # mostra onde o arquivo citado está
    assert any("[1] testes.md" in e.label for e in at.expander)


def test_renders_refusal_and_explains_nearest_chunks(fake_api):
    fake_api["answer"] = _answer(True)
    at = _ask("Como faz um ovo frito?")
    assert not at.exception
    page = _html(at)
    assert "Recusa anti-alucinação acionada" in page
    assert "descartada" in page  # explica o motivo ungrounded_answer
    assert "Trechos mais próximos encontrados" in page
    assert "Todos os trechos enviados ao modelo" not in page


def test_shows_error_when_api_is_down(fake_api):
    fake_api["fail"] = True
    at = _ask("Pergunta qualquer")
    assert not at.exception
    assert at.error and "Não foi possível falar com a API" in at.error[0].value


def test_example_button_sends_question_directly(fake_api):
    at = _app()
    _button(at, "GraphQL").click()
    at.run()
    assert fake_api["posts"][-1][1]["question"] == "Como configurar GraphQL no FastAPI?"


def test_short_question_shows_warning_and_is_not_sent(fake_api):
    at = _ask("oi")
    assert at.warning and "pelo menos 3" in at.warning[0].value
    assert fake_api["posts"] == []


def test_only_search_toggle_calls_search(fake_api):
    at = _app()
    at.toggle[0].set_value(True).run()
    at.chat_input[0].set_value("dependency_overrides").run()
    assert fake_api["posts"][-1][0].endswith("/search")


def test_model_output_is_html_escaped(fake_api):
    fake_api["answer"] = {**_answer(False), "answer": "<script>alert(1)</script> ok [1]"}
    at = _ask("teste de escape")
    assert "<script>" not in _html(at)
    assert "&lt;script&gt;" in _html(at)


def test_interface_has_no_file_upload(fake_api):
    # A interface é para perguntas de texto e prontas: não há anexo de arquivo nem de print
    at = _ask("Como faço X?")
    assert not at.get("file_uploader")
    page = _html(at)
    assert "Anexar" not in page and "print" not in page.lower().replace("fingerprint", "")
    assert "image_base64" not in fake_api["posts"][-1][1]


def test_demo_banner_only_in_mock_mode(fake_api):
    at = _app()
    assert "Modo de Visualização (Mock)" not in _html(at)

    fake_api["health"] = {**HEALTH, "llm_mode": "mock", "embed_mode": "hash"}
    st.cache_data.clear()
    at = _app()
    assert "Modo de Visualização (Mock)" in _html(at)
    assert "scripts\\instalar.ps1" in _html(at)


def test_documents_tab_lists_files_and_opens_one(fake_api):
    at = _app()
    assert not at.exception
    metrics = {m.label: m.value for m in at.metric}
    assert metrics["Documentos"] == "2"
    assert metrics["Chunks (recursivo)"] == "7"
    assert "data/raw_docs/testes.md" in _html(at)  # caminho do documento aberto
    at.radio[0].set_value("Chunks").run()
    assert any("#0 · Testes" in e.label for e in at.expander)
    at.radio[0].set_value("Perguntas de teste").run()
    _button(at, "Testar a recuperação destas perguntas").click()
    at.run()
    assert any("1/1" in s.value for s in at.success)


def test_validation_tab_measures_recall(fake_api):
    at = _app()
    _button(at, "Rodar as 2 perguntas com resposta").click()
    at.run()
    assert not at.exception
    metrics = {m.label: m.value for m in at.metric}
    assert metrics["Recall@5"] == "50%"
    assert metrics["Acertos"] == "1/2"
    url, payload = next(p for p in fake_api["posts"] if p[0].endswith("/validation/retrieval"))
    assert payload["ids"] == ["q01", "q02"] and payload["top_k"] == 5
    assert payload["mode"] == "hybrid"  # padrão recomendado pela medição (ADR 002)


def test_validation_tab_checks_answers_and_refusals(fake_api):
    at = _app()
    _button(at, "perguntas com o LLM").click()
    at.run()
    assert not at.exception
    metrics = {m.label: m.value for m in at.metric}
    # q01 respondida citando testes.md; q02 respondida, mas sem citar seguranca.md
    assert metrics["Respostas fundamentadas"] == "1/2 (50%)"
    assert metrics["Recusas corretas"] == "1/1 (100%)"


def test_open_source_fonts_only():
    import sys

    sys.path.insert(0, str(Path(APP).parent))
    from styles import CSS

    assert "Plus+Jakarta+Sans" in CSS and "'Plus Jakarta Sans'" in CSS
    assert "Arial" in CSS
    assert "Nexa" not in CSS


def test_answer_lists_and_bold_are_rendered(fake_api):
    fake_api["answer"] = {
        **_answer(False),
        "answer": (
            "Resumo direto [1].\n\n- **Passo um**: faça X [1]\n- Passo dois [1]\n\n"
            "1. Primeiro [1]"
        ),
    }
    page = _html(_ask("Como faço X?"))
    assert "<ul><li><b>Passo um</b>: faça X" in page
    assert "<ol><li>Primeiro" in page
    assert "<p>Resumo direto" in page


def test_code_block_with_blank_line_stays_inside_one_html_block(fake_api):
    # O Streamlit interpreta o HTML como Markdown, e uma linha em branco encerra o bloco HTML.
    # Se o <pre> tiver uma linha em branco, o resto do código sai do cartão e perde a formatação
    # (visto na resposta sobre dependency_overrides).
    fake_api["answer"] = {
        **_answer(False),
        "answer": "Use assim [1]:\n\n```python\na = 1\n\nb = 2\n```\n\nDepois limpe [1].",
    }
    at = _ask("Como faço X?")
    card = next(m.value for m in at.markdown if "<pre>" in m.value)
    assert "\n" not in card
    assert "<pre>a = 1&#10;&#10;b = 2&#10;</pre>" in card


def test_source_excerpt_with_blank_line_stays_inside_one_html_block(fake_api):
    chunk = {**CHUNK, "text": "Primeiro parágrafo.\n\n# Título dentro do trecho\n\n- item"}
    fake_api["answer"] = {**_answer(False), "retrieved": [chunk]}
    at = _ask("Como faço X?")
    excerpts = [m.value for m in at.markdown if 'class="rag-excerpt"' in m.value]
    assert excerpts and all("\n" not in e for e in excerpts)
    assert "Primeiro parágrafo.&#10;&#10;# Título dentro do trecho" in excerpts[0]


def _draw(at):
    _button(at, "Sortear").click()
    at.run()
    at.run()  # o AppTest para no st.rerun(); a nova execução mostra a tela como o navegador mostra


def _only_asks(fake_api):
    return [p[1]["question"] for p in fake_api["posts"] if p[0].endswith("/ask")]


def test_draw_unanswerable_question_shows_expected_refusal(fake_api):
    at = _app()
    at.selectbox(key="draw_kind").select("unanswerable").run()
    _draw(at)
    assert _only_asks(fake_api) == ["Como configurar GraphQL?"]
    page = _html(at)
    assert "sorteada · u01" in page and "Pergunta sorteada (u01)" in page
    assert 'class="rag-verdict ok"' in page and "Esperado: recusar" in page


def test_draw_answerable_question_checks_the_cited_file(fake_api, monkeypatch):
    monkeypatch.setattr(random, "choice", lambda seq: next(q for q in seq if q["id"] == "q01"))
    at = _app()
    at.selectbox(key="draw_kind").select("answerable").run()
    _draw(at)
    page = _html(at)
    assert 'class="rag-verdict ok"' in page and "citando testes.md" in page


def test_draw_warns_when_the_answer_cites_another_file(fake_api, monkeypatch):
    monkeypatch.setattr(random, "choice", lambda seq: next(q for q in seq if q["id"] == "q02"))
    at = _app()
    at.selectbox(key="draw_kind").select("answerable").run()
    _draw(at)
    page = _html(at)
    assert 'class="rag-verdict warn"' in page and "seguranca.md" in page and "testes.md" in page


def test_draw_flags_a_false_refusal(fake_api, monkeypatch):
    fake_api["answer"] = _answer(True)
    monkeypatch.setattr(random, "choice", lambda seq: next(q for q in seq if q["id"] == "q01"))
    at = _app()
    at.selectbox(key="draw_kind").select("answerable").run()
    _draw(at)
    assert 'class="rag-verdict bad"' in _html(at) and "falsa recusa" in _html(at)


def test_draw_does_not_repeat_questions(fake_api):
    at = _app()
    at.selectbox(key="draw_kind").select("answerable").run()
    _draw(at)
    _draw(at)
    asked = _only_asks(fake_api)
    assert len(asked) == 2 and asked[0] != asked[1]
    assert any("Sortear outra pergunta" in b.label for b in at.button)


def test_typed_question_after_a_draw_is_not_marked_as_drawn(fake_api):
    at = _app()
    at.selectbox(key="draw_kind").select("unanswerable").run()
    _draw(at)
    at.chat_input[0].set_value("Pergunta digitada por mim").run()
    at.run()
    page = _html(at)
    assert page.count("sorteada ·") == 1  # só a primeira troca foi sorteada
    assert "Pergunta digitada por mim" in page


def test_draw_in_search_only_mode_explains_what_to_expect(fake_api):
    at = _app()
    at.toggle[0].set_value(True).run()
    at.selectbox(key="draw_kind").select("answerable").run()
    _draw(at)
    assert any(
        "Pergunta sorteada" in c.value and "veja se ele aparece" in c.value for c in at.caption
    )
    assert 'class="rag-verdict' not in _html(at)


def test_draw_is_disabled_when_the_test_questions_are_unavailable(fake_api):
    fake_api["no_questions"] = True
    st.cache_data.clear()
    at = _app()
    assert _button(at, "Sortear").disabled
    assert any("Não consegui carregar as perguntas de teste" in c.value for c in at.caption)


def test_sidebar_explains_every_option(fake_api):
    at = _app()
    captions = " ".join(c.value for c in at.caption)
    assert "respeitando os títulos" in captions and "30 pedaços na base" in captions
    assert "Recall@5 de 92%" in captions
    assert "Quantos trechos a IA lê" in captions
    assert "sem a IA escrever a resposta" in captions
    assert "Quantos trechos (pedaços de documento)" in at.slider[0].help
    assert "sem pedir à IA" in at.toggle[0].help
    assert "pedaços (chunks)" in _html(at)

    at.selectbox(key="cfg_strategy").select("fixed").run()
    assert "sem olhar a estrutura" in " ".join(c.value for c in at.caption)
    at.selectbox(key="cfg_mode").select("hybrid_rerank").run()
    assert "piorou" in " ".join(c.value for c in at.caption)


def test_how_it_works_is_open_only_before_the_first_question(fake_api):
    at = _app()
    box = next(e for e in at.expander if "Como funciona" in e.label)
    assert box.proto.expanded
    assert "Sortear pergunta" in _html(at) and "recusa" in _html(at)
    at = _ask("Primeira pergunta de teste")
    at.run()
    box = next(e for e in at.expander if "Como funciona" in e.label)
    assert not box.proto.expanded
