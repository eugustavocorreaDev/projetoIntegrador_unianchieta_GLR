"""Isola o efeito da verificação (código) e do modelo (respostas brutas), sem chamar o LLM.

Aplica a verificação ANTIGA (3207b6b) e a NOVA (HEAD) às respostas brutas de 15/11 e de 30/11,
com os mesmos trechos (a recuperação é determinística: Recall idêntico nas duas execuções).
"""

import csv
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]  # raiz do repositório
os.chdir(ROOT)
os.environ.update(QDRANT_MODE="local", QDRANT_PATH=".cache/qdrant_eval", LLM_MODE="ollama",
                  EMBED_MODE="ollama", LOG_DIR="")
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from core.config import Settings  # noqa: E402
from core.pipeline import build_pipeline  # noqa: E402
from eval.run_eval import load_dataset  # noqa: E402
from generation import grounding as new_g  # noqa: E402


def load_old_grounding():
    """Carrega generation/grounding.py do commit 3207b6b como módulo separado."""
    src = subprocess.check_output(
        ["git", "show", "3207b6b:src/generation/grounding.py"], cwd=ROOT
    ).decode("utf-8")
    spec = importlib.util.spec_from_loader("grounding_old", loader=None)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["grounding_old"] = mod  # o @dataclass consulta sys.modules
    exec(compile(src, "grounding_old", "exec"), mod.__dict__)
    return mod


old_g = load_old_grounding()
settings = Settings(log_dir=None)
pipeline = build_pipeline(settings)
questions = load_dataset(ROOT / "eval/datasets/perguntas_teste.json")
AVAL = ROOT / "evidencias" / "avaliacao"
runs = {
    "15/11": AVAL / "20261115-172143-principal-recursive-hybrid" / "generation_per_question.csv",
    "30/11": AVAL / "20261130-002403-principal-recursive-hybrid" / "generation_per_question.csv",
}
raws = {k: {r["id"]: r["raw_answer"] for r in csv.DictReader(open(v, encoding="utf-8"))}
        for k, v in runs.items()}

chunks_by_q = {}
for q in questions:
    chunks, _ = pipeline.retriever.retrieve(q["question"], "recursive", "hybrid", 5)
    chunks_by_q[q["id"]] = chunks


def evaluate(grounding, raw_by_id):
    answered = grounded = wrongsrc = refused_ok = n_ans = n_un = 0
    halluc = []
    for q in questions:
        chunks = chunks_by_q[q["id"]]
        raw = raw_by_id[q["id"]]
        kwargs = {}
        if grounding is new_g:
            kwargs = {"min_attribution": settings.min_attribution_ratio}
        g = grounding.ground_answer(
            raw, chunks, min_coverage=settings.min_citation_coverage,
            min_support=settings.min_support_ratio, **kwargs)
        if q["answerable"]:
            n_ans += 1
            if not g.refused:
                answered += 1
                src = {c.source for c in g.citations}
                if q["expected_source"] in src:
                    grounded += 1
                else:
                    wrongsrc += 1
        else:
            n_un += 1
            if g.refused:
                refused_ok += 1
            else:
                halluc.append(q["id"])
    return {
        "respondidas": f"{answered}/{n_ans}", "fundamentadas(fonte)": f"{grounded}/{n_ans}",
        "fonte_errada": wrongsrc, "recusas_corretas": f"{refused_ok}/{n_un}",
        "aceitas_sem_resposta": halluc,
    }


table = {}
print(f"{'respostas do modelo':<22}{'verificação':<12}resultado")
for rname in ("15/11", "30/11"):
    for gname, g in (("antiga", old_g), ("nova", new_g)):
        res = evaluate(g, raws[rname])
        table[f"modelo {rname} × verificação {gname}"] = res
        print(f"{rname:<22}{gname:<12}{res}")
Path(__file__).with_name("resultado.json").write_text(
    json.dumps(table, ensure_ascii=False, indent=2), encoding="utf-8")
