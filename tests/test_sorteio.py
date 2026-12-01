"""Sorteio de perguntas e conferência do resultado (src/ui/sorteio.py, sem Streamlit)."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "ui"))
from sorteio import DRAW_KINDS, in_pool, pick, search_note, verdict  # noqa: E402

from tests.conftest import DATASET  # noqa: E402

QUESTIONS = [
    {"id": "q01", "question": "a?", "answerable": True, "expected_source": "testes.md"},
    {"id": "q02", "question": "b?", "answerable": True, "expected_source": "seguranca.md"},
    {"id": "u01", "question": "c?", "answerable": False},
]


@pytest.mark.parametrize(
    ("kind", "ids"),
    [("all", {"q01", "q02", "u01"}), ("answerable", {"q01", "q02"}), ("unanswerable", {"u01"})],
)
def test_in_pool(kind, ids):
    assert {q["id"] for q in QUESTIONS if in_pool(q, kind)} == ids


def test_draw_kinds_cover_every_pool():
    assert set(DRAW_KINDS) == {"all", "answerable", "unanswerable"}


def test_pick_respects_the_chosen_group():
    for _ in range(40):
        assert pick(QUESTIONS, "answerable", [])["answerable"] is True
        assert pick(QUESTIONS, "unanswerable", [])["id"] == "u01"


def test_pick_does_not_repeat_until_the_group_is_exhausted():
    asked: list[str] = []
    first_round = [pick(QUESTIONS, "all", asked)["id"] for _ in range(3)]
    assert sorted(first_round) == ["q01", "q02", "u01"]
    # esgotado o grupo, ele recomeça (sem travar) e volta a não repetir
    second_round = [pick(QUESTIONS, "all", asked)["id"] for _ in range(3)]
    assert sorted(second_round) == ["q01", "q02", "u01"]


def test_pick_keeps_the_history_of_other_groups_when_one_restarts():
    asked = ["u01"]
    pick(QUESTIONS, "answerable", asked)
    pick(QUESTIONS, "answerable", asked)
    third = pick(QUESTIONS, "answerable", asked)  # grupo esgotado: recomeça só ele
    assert third["id"] in {"q01", "q02"}
    assert "u01" in asked


def test_pick_returns_none_for_an_empty_group():
    assert pick([QUESTIONS[2]], "answerable", []) is None
    assert pick([], "all", []) is None


def test_pick_accepts_an_injected_chooser():
    assert pick(QUESTIONS, "all", [], choose=lambda options: options[-1])["id"] == "u01"


@pytest.mark.parametrize(
    ("drawn", "data", "level", "fragment"),
    [
        # tem resposta e o sistema recusou: falsa recusa
        (QUESTIONS[0], {"refused": True, "citations": []}, "bad", "falsa recusa"),
        # tem resposta, respondeu e citou o arquivo esperado
        (
            QUESTIONS[0],
            {"refused": False, "citations": [{"source": "testes.md"}]},
            "ok",
            "citou esse",
        ),
        # tem resposta, respondeu, mas citou outro arquivo
        (
            QUESTIONS[1],
            {"refused": False, "citations": [{"source": "testes.md"}]},
            "warn",
            "testes.md",
        ),
        # fora da base e o sistema recusou: certo
        (QUESTIONS[2], {"refused": True, "citations": []}, "ok", "recusou"),
        # fora da base e o sistema respondeu: possível alucinação
        (QUESTIONS[2], {"refused": False, "citations": [{"source": "x.md"}]}, "bad", "alucinação"),
    ],
)
def test_verdict(drawn, data, level, fragment):
    got_level, text = verdict(drawn, data)
    assert got_level == level and fragment in text


def test_search_note_for_both_kinds_of_question():
    assert "seguranca.md" in search_note(QUESTIONS[1])
    assert "não está na base" in search_note(QUESTIONS[2])


def test_every_question_of_the_real_test_set_can_be_drawn_once():
    questions = json.loads(DATASET.read_text(encoding="utf-8"))["questions"]
    asked: list[str] = []
    drawn_ids = [pick(questions, "all", asked)["id"] for _ in range(len(questions))]
    assert len(set(drawn_ids)) == len(questions) == 64
    # a conferência funciona para qualquer pergunta do conjunto real: recusar o que está fora da
    # base é acerto, e "responder" uma pergunta com resposta sem citar o arquivo esperado é aviso
    for q in questions:
        level, _ = verdict(q, {"refused": not q["answerable"], "citations": []})
        assert level == ("ok" if not q["answerable"] else "warn")
