# Casos de falha

São exigidos pelo menos 3 casos em que o sistema errou, com a análise da causa. Os casos vêm da execução real: a coluna `hallucination_candidates` do `summary.json`, perguntas com `relevant_rank` vazio em `retrieval_per_question.csv`, ou erros observados no uso.

Copie o bloco abaixo para cada caso.

---

## Caso N: título curto

- **Data e versão:** AAAA-MM-DD, commit `abcdef0`
- **Configuração:** estratégia `...`, modo `...`, `top_k=...`, `LLM_MODEL=...`, `MIN_VECTOR_SCORE=...`
- **Pergunta:** "..."
- **Esperado:** resposta e trecho-fonte esperados, ou recusa
- **Observado:** resposta do sistema, trechos recuperados (posição e pontuação) e a `raw_answer` do log
- **Evidência:** `evidencias/avaliacao/<pasta>/generation_per_question.csv` (linha `id`), trecho de log em `evidencias/logs/`
- **Categoria:** recuperação (trecho certo fora do top-k) · chunking (resposta partida entre chunks) · geração (alucinação, citação errada, paráfrase imprecisa) · recusa indevida · outro
- **Causa provável:** ...
- **Correção aplicada ou proposta:** ...
- **Resultado depois da correção:** métrica antes → depois, com o comando usado

---

## Caso 1: o reranker piorava a ordem dos trechos (configuração padrão)

- **Data e versão:** 2026-11-14, antes do commit da interação 7 do `PROMPTS.md`
- **Configuração:** estratégias `fixed` e `recursive`, modo `hybrid_rerank` (então padrão), `top_k=5`, `EMBED_MODEL=nomic-embed-text`, reranker `ms-marco-MultiBERT-L-12`
- **Pergunta:** as 50 perguntas com resposta do conjunto de teste
- **Esperado:** o trecho esperado entre os 5 primeiros, como acontece sem o reranker
- **Observado:** Recall@5 de 58% (`fixed`) e 60% (`recursive`), contra 98% e 96% da busca `hybrid` sem reranking. Na interface, a pergunta "COMO FAZ UM OVO FRITO?" mostrou trechos sem relação com nota de rerank 0,998
- **Evidência:** aba Validação / `POST /validation/retrieval` (tabela completa na ADR 002 de `docs/arquitetura.md`). **Pendente:** salvar a saída oficial de `eval/run_eval.py` em `evidencias/avaliacao/`
- **Categoria:** recuperação (trecho certo fora do top-k)
- **Causa provável:** o modelo do reranker reordena mal trechos técnicos em português. A hipótese de truncamento (`max_length` de 128 tokens) foi testada com 128, 256 e 512 tokens e descartada: o Recall@5 ficou entre 56% e 70% em todos os casos
- **Correção aplicada:** o modo padrão passou a ser `hybrid` (`RETRIEVAL_MODE`, `docker-compose.yml` e a barra lateral da interface). O `hybrid_rerank` continua disponível para a comparação
- **Resultado depois da correção:** Recall@5 da configuração padrão de 60% → 96% (`recursive`). Comando: aba Validação, "Rodar as 50 perguntas com resposta"

---

## Caso 2: recusa indevida de uma pergunta com print

- **Data e versão:** 2026-11-14, antes do commit da interação 7 do `PROMPTS.md`
- **Configuração:** estratégia `recursive`, modo `hybrid`, `top_k=5`, `LLM_MODEL=qwen2.5:3b`, `VISION_MODEL=qwen2.5vl:3b`
- **Pergunta:** "Por que aparece este erro e como resolvo?" com o print de um terminal mostrando `RuntimeError: Form data requires "python-multipart" to be installed.`
- **Esperado:** resposta citando `cabecalhos-cookies-formularios.md` ("Para trabalhar com formulários é necessário instalar o pacote `python-multipart`...")
- **Observado:** o modelo de visão transcreveu o print sem erros, e a busca trouxe o trecho certo na 1ª posição. Mesmo assim, o LLM respondeu "Não encontrei essa informação na documentação indexada." (`refusal_reason=llm_refusal`). Tempos: leitura da imagem 69 s, busca 6 s, geração 52 s (CPU, com outro processo pesado rodando)
- **Evidência:** evento `ask.completed` em `logs/app.log`, com `image_text` e `decision: refused:llm_refusal`
- **Categoria:** recusa indevida
- **Causa provável:** o prompt é rígido (recusar quando a resposta não estiver nos trechos), e o modelo de 3B não ligou a mensagem de erro em inglês ao trecho em português, que fala de "formulários"
- **Correção tentada (15/11/2026):** uma regra no prompt pedindo para tratar mensagens de erro em inglês como parte da pergunta. Medida com o mesmo erro enviado como texto: o modelo **continuou recusando**, e a regra foi retirada para não alterar o prompt sem ganho medido
- **Correção proposta:** um modelo maior (ex.: `qwen2.5:7b`), medido na aba Validação
- **Resultado depois da correção:** sem melhora com o modelo de 3B

---

## Caso 3: alucinação do valor padrão de workers (u07)

- **Data e versão:** 2026-11-15, avaliação oficial (`evidencias/avaliacao/20261115-172143-principal-recursive-hybrid/`)
- **Configuração:** `recursive`, `hybrid`, `top_k=5`, `LLM_MODEL=qwen2.5:3b`, `MIN_CITATION_COVERAGE=0.5`, `MIN_SUPPORT_RATIO=0.3`
- **Pergunta:** "Quantos workers o fastapi run usa por padrão?" (armadilha: a opção `--workers` é documentada, o valor padrão não)
- **Esperado:** recusa
- **Observado:** "O comando `fastapi run` usa por padrão um único processo. [1]", citando `implantacao.md`. O trecho diz que, **num cluster com Kubernetes**, o recomendado é "rodar um único processo por container". O modelo transformou uma recomendação para um caso específico em valor padrão. É a única entrada de `hallucination_candidates` no `summary.json`
- **Evidência:** `generation_per_question.csv` (linha `u07`) e o evento `ask.completed` correspondente em `evidencias/logs/execucao-completa.jsonl`
- **Categoria:** geração (alucinação com citação)
- **Causa provável:** a verificação é lexical. A frase alucinada reaproveita palavras do trecho citado ("único", "processo"), então passa na sustentação mínima de 30%
- **Correção tentada (15/11/2026):** uma regra no prompt dizendo que valor padrão só pode ser afirmado se o trecho o disser explicitamente. Medida antes e depois com a mesma pergunta: o modelo de 3B **manteve a alucinação**, e a regra foi retirada
- **Correção proposta:** verificação semântica (um LLM maior como juiz, ou NLI entre a frase e o trecho) ou um modelo de geração maior. Ambas custam latência em CPU e ficam como trabalho futuro
- **Correção aplicada (termos críticos):** a causa é a **média** da sustentação. Medido: a frase do u07 tem sustentação 0,67 e a do baseline ("usa por padrão 1 worker"), 0,50, acima do limite de 0,30, e os termos sem suporte eram justamente "padrão" e "1". `generation/grounding.py` passou a exigir que números, identificadores de código e qualificadores de escopo ("padrão", "sempre", "apenas"...) da afirmação existam no trecho citado (`missing_critical_terms`), sem LLM e sem latência extra. Um termo ausente recusa a resposta inteira. Testes: `test_invented_value_reusing_chunk_words_is_refused`, `test_one_invented_claim_refuses_the_whole_answer`
- **Resultado depois da correção:** barra o u07 nas duas configurações (teste unitário com o trecho real). No conjunto de desenvolvimento, as respostas forjadas aceitas caem de 5/8 para 1/8, ao custo de 1 resposta certa com citação errada (d07); ver `evidencias/avaliacao/calibracao-verificacao-dev/README.md`. **Avaliação oficial repetida em 30/11/2026** (código `65bdd18`, `evidencias/avaliacao/20261130-002403-principal-recursive-hybrid/`): o u07 foi recusado e `hallucination_candidates` ficou vazio. Na análise de isolamento, a verificação atual recusa o u07 também com as respostas brutas de 15/11 (14/14 recusas), e a antiga o aceita nas duas rodadas (13/14). Como a regra foi desenhada a partir deste caso, o resultado no conjunto de teste **não é uma estimativa independente** para ele: as outras 13 perguntas sem resposta já eram recusadas pela verificação antiga
- **Resultado oficial de 15/11 (antes da correção):** não corrigido; a taxa de recusas corretas oficial era 92,9% (13/14) por causa deste caso. Em 30/11, com a correção, ficou em 100% (14/14)

---

## Caso 4: falsas recusas por baixa cobertura de citações

- **Data e versão:** 2026-11-15, avaliação oficial (mesma pasta do caso 3)
- **Configuração:** a mesma do caso 3
- **Pergunta:** 16 das 50 perguntas com resposta (q02, q07, q09, q10, q11, q14, q15, q21, q23, q24, q26, q29, q30, q34, q39, q42)
- **Esperado:** resposta citando o documento esperado
- **Observado:** o modelo respondeu com conteúdo dos trechos, mas citou `[n]` em poucas frases. A cobertura ficou entre 0% e 33%, abaixo do mínimo de 50%, e a verificação descartou a resposta (`ungrounded_answer`). **Nenhuma** frase foi reprovada por falta de sustentação. Em 3 casos o modelo não usou nenhuma citação; em 1 (q02), parou a resposta antes de escrever o comando. É a maior causa da taxa de falsas recusas de 38%
- **Evidência:** `generation_per_question.csv` (coluna `citation_coverage`) e `evidencias/avaliacao/calibracao-verificacao-dev/`
- **Categoria:** recusa indevida (verificação rígida demais para um modelo de 3B)
- **Causa provável:** o modelo de 3B não segue a instrução "cite toda afirmação"
- **Correção avaliada:** seis variações da regra, calibradas **só no conjunto de desenvolvimento**, com 4 respostas forjadas de controle. Afrouxar a cobertura ganha no máximo 1 de 12 perguntas; conferir as frases sem citação contra todo o contexto passa a aceitar 3 de 4 respostas forjadas
- **Decisão de 15/11:** manter a regra atual. A troca entre cobertura de respostas (62% respondidas) e segurança (93,5% fundamentadas entre as respondidas) é deliberada
- **Nova análise (24/11/2026), dev ampliado para 30 + 12 e respostas reais:** a baixa cobertura tem três causas distintas, e nenhuma pede afrouxar o limite. (1) `[n]` sozinho na linha ficava fora da frase (bug do parser, d11); (2) citação com o número errado de trecho, com o fato num trecho do mesmo documento (d03, d05, d07); (3) frases de continuação sem `[n]`, sustentadas por um único trecho
- **Correção aplicada:** o parser anexa o `[n]` isolado à frase anterior; `_resolve` troca o `[n]` errado só por um trecho do **mesmo documento** que sustente a frase sozinho (razão ≥ `MIN_ATTRIBUTION_RATIO` = 0,6, sem termo crítico faltando) e dá citação à frase sem ela sob o mesmo critério, nunca pelo pool de todo o contexto, que foi o que aceitou forjadas. A frase atribuída não conta na regra da maioria, para não diluir uma citada e reprovada. Testes: `test_standalone_citation_line_belongs_to_the_previous_statement`, `test_wrong_citation_number_in_the_same_document_is_repaired`, `test_citation_is_never_repaired_across_documents`, `test_uncited_statement_*`, `test_attributed_statement_does_not_dilute_a_rejected_cited_one`
- **Resultado depois da correção (dev, mesmas 42 respostas reais):** fundamentadas 22/30 → 24/30; entre as respondidas 91,7% → 92,3%; recusas corretas 12/12 → 12/12. Com 30 perguntas a diferença não é significativa. As falsas recusas que sobram (d21, d30) são recusas do próprio modelo; d24 é uma recusa coerente (endereço que não está no trecho). Detalhes em `evidencias/avaliacao/calibracao-verificacao-dev/README.md`
- **Resultado oficial de 30/11/2026 (conjunto de teste, código `65bdd18`):** falsas recusas **38% → 26%** (13 de 50). Parte da melhora vem do modelo, não do código: com a verificação antiga, as respostas brutas de 30/11 já dão 36/50 respondidas, contra 31/50 nas de 15/11 (`evidencias/avaliacao/isolamento-modelo-verificacao/`). Com a verificação atual, as duas rodadas dão **37/50**, o que mostra que a regra nova é estável diante da variação do modelo. As 13 falsas recusas que sobram: q04, q11, q14, q15, q19, q30, q32, q33, q38 e q40 (`ungrounded_answer`); q28, q46 e q50 (recusa do próprio modelo)

---

## Caso 5: resposta correta descartada pelo formato "explicação + código" (corrigido)

- **Data e versão:** 2026-11-15, antes da avaliação oficial
- **Pergunta:** q22, "Como substituo uma dependência real por uma versão de teste?"
- **Observado:** o modelo citou `[1]` na linha de introdução do código ("... use o dicionário `app.dependency_overrides` [1]:"). A verificação ignorava toda linha terminada em ":", a cobertura ia a 0 e a resposta correta era descartada
- **Categoria:** recusa indevida (bug da verificação)
- **Correção aplicada:** `generation/grounding.py` passou a contar as introduções que trazem citação, e as que não trazem continuam ignoradas. Testes de regressão: `test_cited_intro_before_code_counts_as_claim` e `test_bare_intro_without_citation_is_still_ignored`
- **Resultado depois da correção:** q22 respondida citando `testes.md` na medição ao vivo (antes: `ungrounded_answer`)

---

## Caso 6: resposta que começa recusando e termina com comentário citado (baseline)

- **Data e versão:** 2026-11-30, avaliação oficial do baseline (`evidencias/avaliacao/20261130-004252-baseline-fixed-vector/`, código `65bdd18`)
- **Configuração:** `fixed`, `vector`, `top_k=5`, `LLM_MODEL=qwen2.5:3b`
- **Pergunta:** q32, "Se a rota devolver um objeto de resposta pronto, o FastAPI ainda filtra e converte os dados?" (resposta em `respostas-personalizadas.md`)
- **Esperado:** resposta citando `respostas-personalizadas.md` ("ele não aplica o `response_model` e não faz nenhuma conversão de dados"), ou, na falta do trecho, recusa
- **Observado:** a busca vetorial com chunks de tamanho fixo não trouxe o trecho certo. O modelo respondeu "Não encontrei essa informação na documentação indexada. [4] Fonte: primeiros-passos.md ... Este trecho fala sobre métodos HTTP e metadados das rotas, mas não aborda diretamente se o FastAPI filtra...". Na prática é uma recusa, mas a verificação a aceitou como **resposta parcial** (uma recusa seguida de afirmações citadas é permitida), e a interface mostraria uma "resposta" citando `primeiros-passos.md`. É a única entrada de `hallucination_candidates` do baseline
- **Evidência:** `generation_per_question.csv` do baseline (linha `q32`)
- **Categoria:** geração (resposta de aparência fundamentada sem conteúdo útil), agravada pela recuperação do baseline
- **Causa provável:** a regra de resposta parcial foi desenhada para "responde uma parte e diz que o resto não consta", e não distingue uma recusa seguida de comentário
- **Correção proposta (não aplicada):** tratar como recusa qualquer resposta que **comece** com a frase de recusa, mesmo com texto depois. Não foi aplicada para não alterar o código depois da avaliação oficial; precisa ser medida no conjunto de desenvolvimento e depois reavaliada
- **Resultado depois da correção:** pendente. A configuração padrão (`recursive + hybrid`) não teve nenhum caso desse tipo na avaliação oficial

---
