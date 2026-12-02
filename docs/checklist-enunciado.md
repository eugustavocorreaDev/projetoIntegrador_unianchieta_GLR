# Checklist de conformidade com o enunciado (Tema 4)

Este documento confronta cada exigência de `Projetos-IA-Programacao-Enunciados.md` com o que o repositório entrega e diz **como conferir** cada item. A auditoria automática equivalente é o subagente `.claude/agents/auditor-rag-enunciado.md`.

Situação em **30/11/2026**, depois da reexecução da avaliação oficial no código final (`65bdd18`), com o Ollama real, e da execução do `docker compose up --build` de ponta a ponta (`evidencias/docker/`).

| Legenda | Significado |
| --- | --- |
| ✅ Atendido | Pronto e verificável |
| 🟡 Parcial | Implementado; falta uma prova ou uma execução |
| ⏳ Pendente | Exige ação fora do código (gravação, escrita, histórico do Git) |

## 1. Prioridades e plano executado

As decisões de escopo foram validadas com o professor: a base própria de 20 documentos, o grupo de 3 integrantes (um quarto, Fernando Ricci Monteiro, foi registrado em 01/12/2026) e o uso do Claude Code. Os itens técnicos foram priorizados pelo peso na rubrica (critérios 2 e 3 valem 40 pontos) e pelo risco.

| # | Prioridade | Item | Situação | Onde está a prova |
| --- | --- | --- | --- | --- |
| P1 | Crítica | Avaliação oficial com geração (respostas fundamentadas e recusas corretas), **no código final** | ✅ | `evidencias/avaliacao/20261130-002403-principal-recursive-hybrid/` (a de 15/11 fica como histórico) |
| P2 | Crítica | Baseline com geração, para comparação | ✅ | `evidencias/avaliacao/20261130-004252-baseline-fixed-vector/` |
| P2b | Alta | Isolar o efeito da verificação e do modelo na mudança entre 15/11 e 30/11 | ✅ | `evidencias/avaliacao/isolamento-modelo-verificacao/` |
| P3 | Crítica | Conjunto de teste revisado e **congelado** antes da avaliação | ✅ | Versão 2.1.0, `questions_sha256` e teste `test_test_set_is_frozen` |
| P4 | Alta | Casos de falha (3 ou mais) com alucinação real e correção | ✅ | `evidencias/falhas/casos-de-falha.md` (6 casos) |
| P5 | Alta | Logs de uma execução completa | ✅ | `evidencias/logs/execucao-completa.jsonl` (128 perguntas) |
| P6 | Alta | Bug da verificação que descartava respostas "explicação + código" | ✅ | Caso de falha 5, testes de regressão em `test_grounding.py` |
| P7 | Média | Interface em estilo chat, com responsividade | ✅ | Aba Perguntar; `tests/test_ui.py` (17 testes) |
| P8 | Média | Leitura de imagens pela API no caminho Docker (recurso da API; a interface web não anexa imagens) | ✅ | Executado em 30/11: sem erro 503, `image_text` com `python-multipart`; a resposta final é a recusa do caso 2 (`evidencias/docker/ask-print.json`) |
| P9 | Média | Calibração da verificação no conjunto de desenvolvimento | ✅ | `evidencias/avaliacao/calibracao-verificacao-dev/` |
| P9b | Crítica | `docker compose up --build` do zero e fluxo principal no Docker | ✅ | `evidencias/docker/`: 5 min 43 s na 1ª subida, 20 s com cache; `/health`, `/ask` (resposta e recusa) e Recall@5 de 0,92 no container |
| P10 | — | Vídeo, capturas, tag `v1.0`, PDF ABNT, commits de todos | 🟡 | Capturas feitas (8, em `evidencias/prints/`). Roteiro do vídeo pronto (`evidencias/video/ROTEIRO.md`), vídeo **gravado em 01/12** e publicado no Google Drive (`evidencias/video/LINK.md`). PDF ABNT **fechado** em `docs/pesquisa-abnt.pdf` (01/12: edições das normas e títulos das documentações conferidos, nota de rascunho removida). Tag `v1.0` no commit final, com CI verde no commit de código (`70294bc`). Commits de todos pendentes; ver seção 5 |

## 2. Tema 4: exigências específicas

| Exigência | Situação | Como conferir |
| --- | --- | --- |
| Indexar documentação, buscar, responder com citação, interface web | ✅ | Aba **Perguntar**: cada resposta traz selos `[n]` e "Fontes citadas" |
| Documentação de código aberto (base própria validada com o professor) | ✅ | Aba **Documentos**: 20 arquivos, 94 chunks `fixed` e 136 `recursive` |
| Stack: Qdrant, Ollama, reranker, FastAPI, Streamlit | ✅ | `GET /health` e a barra lateral |
| MVP: responder com citação às 50 perguntas, com a recuperação medida | ✅ | `generation_per_question.csv` da avaliação oficial |
| Comparar estratégias de chunking | ✅ | `retrieval_summary.csv`: `fixed` × `recursive` em 4 modos e k = 1, 3, 5, 10 |
| Busca híbrida e reranking | ✅ | Seção 3: a híbrida é a melhor; o reranker piora (ADR 002) |
| Dizer que não sabe | ✅ | 100% de recusas corretas (14/14), com a ressalva do u07 (seção 3) |
| 50 perguntas com resposta e trecho-fonte, escritas antes de ajustar | ✅ | Conjunto 2.1.0, congelado por hash antes da avaliação oficial. O histórico da revisão está em `docs/dados-e-modelos.md` |
| Recall@k por estratégia, em tabela comparativa | ✅ | Seção 3 e `retrieval_summary.csv` |
| Taxa de respostas fundamentadas e de recusas corretas | ✅ | Seção 3 e `summary.json` |
| Análise das alucinações e da correção aplicada | ✅ | Casos de falha 3 (alucinação do u07), 4 (falsas recusas) e 6 (recusa seguida de comentário) |

## 3. Resultados oficiais de 30/11/2026

- **Código:** commit `65bdd18` (inclui a verificação de citações com termos críticos, reparo e atribuição, de 24/11).
- **Comando:** `python -m eval.run_eval --reindex --generate`, e para o baseline `--generate --strategies fixed --modes vector --gen-strategy fixed --gen-mode vector`.
- **Condições:** Ollama real (`nomic-embed-text` e `qwen2.5:3b`), conjunto de teste 2.1.0 (50 perguntas com resposta e 14 sem), top-5.
- **Substitui** a avaliação de 15/11 (código `3207b6b`), que continua em `evidencias/avaliacao/20261115-*` como histórico: a verificação de citações mudou depois dela, e o enunciado pede números que o professor consiga reproduzir no código entregue.

**Recuperação (Recall@k, 50 perguntas), idêntica à de 15/11 nas 8 combinações:**

| Modo | `fixed` R@1 | `fixed` R@5 | `fixed` R@10 | `recursive` R@1 | `recursive` R@5 | `recursive` R@10 | MRR `recursive` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `vector` (baseline) | 38% | 80% | 90% | 58% | 82% | 88% | 0,69 |
| `bm25` | 66% | 92% | 98% | 70% | 90% | 96% | 0,79 |
| **`hybrid` (padrão)** | 54% | **92%** | 98% | **72%** | **92%** | 96% | **0,79** |
| `hybrid_rerank` | 16% | 58% | 80% | 28% | 56% | 82% | 0,42 |

Intervalo de confiança de 95% (Wilson) do Recall@5: híbrida [0,81; 0,97]; baseline [0,67; 0,89].

**Geração (64 perguntas):**

| Métrica | Baseline `fixed + vector` | **Padrão `recursive + hybrid`** | Padrão em 15/11 (histórico) |
| --- | --- | --- | --- |
| Perguntas respondidas (das 50 com resposta) | 66% | **74%** | 62% |
| Fundamentadas no total (trecho esperado no trecho citado) | 54% (IC 40–67%) | **70%** (IC 56–81%) | 58% |
| Fundamentadas, entre as respondidas | 81,8% | **94,6%** | 93,5% |
| Recusas corretas (das 14 sem resposta) | 100% | 100% | 92,9% |
| Falsas recusas | 34% | **26%** | 38% |
| Candidatas a alucinação | 1 (q32) | **0** | 1 (u07) |

**Isolamento do efeito (sem chamar o modelo):** a mudança de 15/11 para 30/11 mistura duas coisas, o código da verificação e as respostas do modelo. Reaplicando a verificação antiga e a atual às duas rodadas de respostas brutas (`evidencias/avaliacao/isolamento-modelo-verificacao/`):

| Respostas brutas do modelo | Verificação de 15/11 | Verificação atual |
| --- | --- | --- |
| Rodada de 15/11 | 31/50 respondidas; recusas 13/14 (u07 aceita) | **37/50**; recusas **14/14** |
| Rodada de 30/11 | 36/50 respondidas; recusas 13/14 (u07 aceita) | **37/50**; recusas **14/14** |

**Leitura honesta:**
- **Reprodutibilidade:** a recuperação é determinística e saiu idêntica. A geração não: 31 das 64 respostas brutas mudaram entre as rodadas (temperatura 0 e semente fixa). O Ollama atualizou de 0.40.16 para 0.40.18 no intervalo; a causa não foi confirmada.
- **Docker:** a recuperação foi reproduzida dentro do container em 30/11 (`recursive + hybrid`, Recall@5 = 0,92, posições idênticas no top-5, `evidencias/docker/`). A geração oficial **não** foi repetida no Docker, que usa o Ollama 0.12.6.
- **A verificação atual é estável:** com as respostas das duas rodadas, ela chega às mesmas 37 respondidas de 50. Com a verificação antiga, o resultado variou de 31 para 36.
- **Padrão × baseline:** a direção é a mesma em todas as métricas, mas com 50 perguntas os intervalos de confiança se sobrepõem. Não afirmamos diferença estatisticamente comprovada.
- **Recusas 100%:** a pergunta u07 motivou a regra de termos críticos, então a recusa dela não é uma estimativa independente. As outras 13 já eram recusadas pela verificação antiga.
- **Falsas recusas (13 no padrão):** q04, q11, q14, q15, q19, q30, q32, q33, q38 e q40 por `ungrounded_answer`; q28, q46 e q50 por recusa do próprio modelo. O ponto fraco continua sendo o modelo de 3B (caso 4).
- **q32 no baseline:** o modelo começou recusando e comentou com uma citação errada, e a verificação aceitou como resposta parcial (caso 6).
- **Reranker:** o `ms-marco-MultiBERT-L-12` piora a recuperação (ADR 002, caso 1).

## 4. Rubrica (critérios 1 a 7)

| # | Critério (peso) | Situação | O que existe | O que falta |
| --- | --- | --- | --- | --- |
| 1 | Problema, arquitetura e planejamento (10) | ✅ | README com problema e métricas; `docs/arquitetura.md` com diagramas, camadas e 3 ADRs (a ADR 002 foi revisada com dados) | — |
| 2 | Funcionamento do MVP e desafio do tema (20) | ✅ | Fluxo de ponta a ponta com o Ollama real, avaliação oficial, auditoria ao vivo da interface e vídeo da execução (Google Drive) | — |
| 3 | Avaliação experimental (20) | ✅ | Conjunto de teste congelado e separado do de calibração, baseline, 2 estratégias × 4 modos, análise de erros, reexecução no código final e isolamento do efeito do modelo | — |
| 4 | Qualidade de engenharia (15) | ✅ | 240 testes, 95% de cobertura, CI verde nos 6 pushes (inclusive o build das imagens), teste de carga da API, erros tratados, sem segredos, custo zero, `docker compose up --build` executado do zero (`evidencias/docker/`), CI verde na tag `v1.0` (`evidencias/ci/`) | Nada pendente neste critério |
| 5 | Uso crítico da IA (10) | ✅ | `PROMPTS.md` com 11 interações, erros da IA, correções medidas e descartes | As 11 foram conduzidas por um integrante e as caixas de revisão humana estão desmarcadas |
| 6 | Documentação ABNT e técnica, e demonstração (15) | 🟡 | `docs/` completo e instalação assistida; trabalho ABNT em `docs/pesquisa-abnt.pdf` (31 páginas, 19 textuais, sem campos em aberto) e o vídeo no Google Drive | A leitura final do PDF pelos autores |
| 7 | Contribuição individual e defesa oral (10) | ⏳ | Papéis no README | Commits e PRs de todos os integrantes: em 01/12, o histórico tem commits de dois dos quatro integrantes (Gustavo e Rafael); Larissa e Fernando não têm commits |

## 5. Evidências obrigatórias (`evidencias/`)

| # | Evidência | Situação |
| --- | --- | --- |
| 1 | Vídeo de 3 a 5 min, do `docker compose up` ao fluxo principal | ✅ Gravado em 01/12/2026 (4 min 58 s, segundo o autor) e publicado no Google Drive; link em `evidencias/video/LINK.md`. O roteiro está em `evidencias/video/ROTEIRO.md` |
| 2 | CI verde na tag `v1.0` | ✅ Execução nº 20 verde no commit `70294bc` (lint, 240 testes e build das imagens), com link e captura em `evidencias/ci/`. A tag `v1.0` foi movida para o commit final, que só acrescenta documentação, e a CI roda de novo nela |
| 3 | Resultados da avaliação | ✅ |
| 4 | Logs de uma execução completa | ✅ |
| 5 | Capturas de tela (5 ou mais, com uma falha tratada) | ✅ 8 capturas em `evidencias/prints/` (01 a 06, 08 e 09), com a falha tratada na 06. A 07 (modo demonstração) não foi gerada |
| 6 | Casos de falha (3 ou mais) | ✅ (6 casos) |
| 7 | Histórico do Git com commits de todos e PRs revisados | ⏳ Em 01/12, há commits de dois dos quatro integrantes |
| — | Prova do `docker compose up --build` (extra, não exigida) | ✅ `evidencias/docker/` |

## 6. Como validar você mesmo

1. **Subir o sistema:** `powershell -ExecutionPolicy Bypass -File scripts\instalar.ps1` (caminho Windows; no final, ele valida o sistema com duas perguntas) ou `docker compose up --build` (caminho Docker; se o Ollama do Windows ocupar a porta 11434, defina `$env:OLLAMA_PORT="11435"` antes). A prova da execução no Docker está em `evidencias/docker/`.
2. **Aba Documentos:** os 20 arquivos e os chunks de cada um.
3. **Aba Perguntar:**
   - "Como compartilho fixtures entre arquivos de teste?" precisa citar `pytest-fixtures.md`;
   - "O que é HTML?" precisa ser recusada;
   - "Quantos workers o fastapi run usa por padrão?" era a alucinação do caso 3 e hoje deve ser recusada.
4. **Aba Validação:** a parte 1 reproduz o Recall@5 de cerca de 92%, e a parte 2 reproduz as taxas de geração (com a variação de uma execução para outra descrita na seção 3).
5. **Avaliação oficial:** `python -m eval.run_eval --reindex --generate` (cerca de 30 min em CPU). No Windows sem Docker, use `QDRANT_MODE=local` e um `QDRANT_PATH` próprio, para não disputar a trava do índice com a API.
6. **Testes:** `.\.venv\Scripts\python.exe -m pytest` deve terminar com `240 passed`.
