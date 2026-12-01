# Relatório de avaliação — 20261130-004252

- Conjunto de teste: `eval\datasets\perguntas_teste.json` (64 perguntas)
- Corpus: `data\raw_docs` · embeddings `nomic-embed-text` · LLM `qwen2.5:3b` · reranker `ms-marco-MultiBERT-L-12`
- chunk_size=800 · chunk_overlap=120 · candidates_k=20
- Comando: `python -m eval.run_eval --generate --strategies fixed --modes vector --gen-strategy fixed --gen-mode vector`
- Modos: llm_mode=ollama · embed_mode=ollama · qdrant_mode=local

## Recuperação

Baseline: chunking `fixed` + busca `vector`. Um trecho é relevante quando contém o trecho-fonte esperado. `avg_chunk_chars` mostra o tamanho médio dos chunks de cada estratégia: com o mesmo k, chunks menores entregam menos texto ao LLM. O intervalo de 95% (Wilson) indica a incerteza com o número de perguntas usado.

| strategy | mode | mode_effective | baseline | n | avg_chunk_chars | recall@1 | recall@3 | recall@5 | recall@10 | hits@5 | recall@5_ci95 | mrr | mean_latency_ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fixed | vector | vector | True | 50 | 717.9 | 0.38 | 0.7 | 0.8 | 0.9 | 40 | [0.67, 0.89] | 0.5549 | 43.1 |

## Calibração do limite de relevância (conjunto de desenvolvimento `eval\datasets\perguntas_dev.json`)

| strategy | mode | n_answerable | n_unanswerable | mean_signal_answerable | mean_signal_unanswerable | best_threshold | accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| fixed | hybrid | 30 | 12 | 0.7436 | 0.6954 | 0.6806 | 0.7857 |

Calibrado fora do conjunto de teste. Use `best_threshold` como `MIN_VECTOR_SCORE` e rode a avaliação do conjunto de teste uma única vez com esse valor.

## Geração (fixed + vector, top_k=5)

| questions | answer_rate | grounded_rate_snippet | grounded_among_answered | grounded_rate_source | correct_refusal_rate | false_refusal_rate | ungrounded_blocked_rate | mean_citation_coverage |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 64 | 0.66 | 0.54 | 0.8182 | 0.64 | 1.0 | 0.34 | 0.125 | 0.8975 |

### Candidatos a alucinação (analisar manualmente)

| id | answerable | question | answer | cited_sources |
| --- | --- | --- | --- | --- |
| q32 | True | Se a rota devolver um objeto de resposta pronto, o FastAPI ainda filtra e converte os dados? | Não encontrei essa informação na documentação indexada. [4] Fonte: primeiros-passos.md › Primeiros passos > Documentação interativa automaticamente em outras linguagens. [4] Este trecho fala sobre métodos HTTP e metadados das rotas, mas não aborda diretamente se o FastAPI filtra e converte os dados quando a rota devolve um objeto de resposta pronto. | primeiros-passos.md |
