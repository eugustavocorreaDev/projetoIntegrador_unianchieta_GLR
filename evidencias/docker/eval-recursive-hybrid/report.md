# Relatório de avaliação — 20261130-081446

- Conjunto de teste: `eval/datasets/perguntas_teste.json` (64 perguntas)
- Corpus: `data/raw_docs` · embeddings `nomic-embed-text` · LLM `qwen2.5:3b` · reranker `ms-marco-MultiBERT-L-12`
- chunk_size=800 · chunk_overlap=120 · candidates_k=20
- Comando: `python -m eval.run_eval --strategies recursive --modes hybrid --k 5`
- Modos: llm_mode=ollama · embed_mode=ollama · qdrant_mode=server

## Recuperação

Baseline: chunking `fixed` + busca `vector`. Um trecho é relevante quando contém o trecho-fonte esperado. `avg_chunk_chars` mostra o tamanho médio dos chunks de cada estratégia: com o mesmo k, chunks menores entregam menos texto ao LLM. O intervalo de 95% (Wilson) indica a incerteza com o número de perguntas usado.

| strategy | mode | mode_effective | baseline | n | avg_chunk_chars | recall@5 | hits@5 | recall@5_ci95 | mrr | mean_latency_ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| recursive | hybrid | hybrid | False | 50 | 399.2 | 0.92 | 46 | [0.81, 0.97] | 0.783 | 61.2 |

## Calibração do limite de relevância (conjunto de desenvolvimento `eval/datasets/perguntas_dev.json`)

| strategy | mode | n_answerable | n_unanswerable | mean_signal_answerable | mean_signal_unanswerable | best_threshold | accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| recursive | hybrid | 30 | 12 | 0.7429 | 0.6987 | 0.6481 | 0.7619 |

Calibrado fora do conjunto de teste. Use `best_threshold` como `MIN_VECTOR_SCORE` e rode a avaliação do conjunto de teste uma única vez com esse valor.
