# Prova do caminho Docker (`docker compose up --build`)

Executado em **30/11/2026**, a partir do zero (sem imagens do projeto, sem volumes e sem modelos), na máquina de desenvolvimento: Windows 11, Docker Desktop (motor 29.9.3, Compose v5.7.0), VM do Docker com 16 CPUs e cerca de 16 GB de RAM, **sem GPU**. O código é o do commit `65bdd18` (a avaliação oficial); desde então só mudaram documentos, e `src/`, `tests/`, `eval/`, `docker/` e `docker-compose.yml` ficaram idênticos.

## Resultado

**Funcionou de ponta a ponta, sem nenhuma correção no `docker-compose.yml` nem nos Dockerfiles.** A primeira subida levou **5 min 43 s** (de 05h07min29s a 05h13min12s, horário local) e terminou com código 0.

| Verificação | Resultado | Arquivo |
| --- | --- | --- |
| Estado dos serviços | `ollama` e `qdrant` rodando; `ollama-pull` e `ingest` concluídos com código 0; `api` healthy; `frontend` no ar | `compose-ps.txt` |
| `GET /health` | `status: ok`, `qdrant: true`, `ollama: true`, coleções `fixed` 94 e `recursive` 136, `llm_mode: ollama`, `embed_mode: ollama`, `qdrant_mode: server` | `health.json` |
| `POST /ask` com "Como compartilho fixtures entre vários arquivos de teste?" | respondida (`refused: false`), cita `pytest-fixtures.md`, `latency_ms` 27.641 (1ª, com o modelo ainda a carregar) e 19.391 (2ª) | `ask-fixtures.json`, `resumo-checks.json`, `resumo-checks-2a-execucao.json` |
| `POST /ask` com "O que é HTML?" | recusada (`refused: true`, `refusal_reason: llm_refusal`), nenhuma fonte citada, `latency_ms` 13.060 (1ª) e 14.121 (2ª) | `ask-html.json` |
| Interface | `http://localhost:8501` responde 200 e `/_stcore/health` responde `ok` | `resumo-checks.json` |
| `GET /validation/questions` | 64 perguntas (50 com resposta e 14 sem) | `resumo-checks.json` |
| Recuperação reproduzida no container | `recursive` + `hybrid`: **Recall@5 = 0,92** (46/50, IC 95% [0,81; 0,97]), igual ao da avaliação oficial | `eval-recursive-hybrid/` |
| Leitura de prints (opcional) | sem erro 503; `image_text` contém `python-multipart`; a resposta final foi **recusa** (`llm_refusal`), o caso de falha 2 já conhecido | `ask-print.json` |
| Subida seguinte (imagens, volumes e modelos em cache) | 20 s; a ingestão pulou as duas coleções (`index.skipped_existing`) e o `/health` voltou igual | seção "Subida seguinte" |

## Comandos executados

```powershell
$env:OLLAMA_PORT = "11435"          # o Ollama do Windows já usava a porta 11434
docker compose up --build -d        # 1ª subida, do zero: 5 min 43 s
docker compose run --rm api python -m eval.run_eval --strategies recursive --modes hybrid --k 5
$env:PULL_VISION_MODEL = "true"; docker compose run --rm ollama-pull    # modelo de visão, 1 min 51 s
docker compose down                 # sem -v: os volumes ficam
```

As respostas do `/ask` foram obtidas com um script Python que chama a API real (`urllib`), sem editar nada, e salvas em JSON.

## O que cada etapa fez (1ª subida)

| Etapa | Observado |
| --- | --- |
| Imagens | `ollama/ollama:0.12.6` e `qdrant/qdrant:v1.12.4` baixadas; `rag-docs-api:local` (556 MB) e `rag-docs-frontend` (827 MB) construídas a partir de `python:3.11-slim` |
| `ollama-pull` | `nomic-embed-text` (274 MB) e `qwen2.5:3b` (1,9 GB) baixados em cerca de 1 minuto (`ollama-list.txt`) |
| `ingest` | `fixed`: 94 chunks em 29,2 s; `recursive`: 136 chunks em 25,4 s; modelo do reranker baixado e aquecido em 8,6 s (`log-ingest.txt`) |
| `api` | healthy depois da ingestão; `frontend` sobe quando a API responde ao healthcheck |

Tamanhos (`imagens.txt`): `ollama/ollama:0.12.6` 5,41 GB, `rag-docs-frontend` 827 MB, `rag-docs-api` 556 MB, `qdrant/qdrant:v1.12.4` 279 MB. Os modelos ficam no volume `rag-docs_ollama_data` (mais 3,2 GB com `qwen2.5vl:3b`). Volumes criados: `rag-docs_ollama_data`, `rag-docs_qdrant_data` e `rag-docs_flashrank_cache`.

## Tempos de resposta no Docker (CPU, sem GPU)

| Pergunta | 1ª execução (modelo carregando) | 2ª execução |
| --- | --- | --- |
| "Como compartilho fixtures..." (respondida) | 27,6 s | 19,4 s |
| "O que é HTML?" (recusada) | 13,1 s | 14,1 s |
| Pergunta com print, incluindo a leitura da imagem | 82,0 s (imagem 56,8 s, busca 1,4 s, geração 23,7 s) | não repetida |

A busca leva de 30 a 60 ms no modo `hybrid`, e a geração domina a latência. Na interface (capturas de `evidencias/prints/`), as respostas levaram de 11 s a 20 s com o modelo já carregado.

## Subida seguinte (cache quente)

`docker compose down` (3 s) e `docker compose up --build -d` de novo: **20 s** até todos os serviços no ar. As duas coleções continuaram no volume, e o log do `ingest` registra `index.skipped_existing` para `fixed` e `recursive`. É o cenário recomendado para gravar o vídeo.

## Ocorrências e como foram tratadas

Nada falhou no compose. O que apareceu, para registro:

1. **Motor do Docker parado.** O Docker Desktop estava instalado, mas desligado. Foi aberto pela linha de comando e o `docker info` respondeu em menos de 3 minutos, sem pedir aceite de termos, permissão de administrador nem atualização do WSL.
2. **Porta 11434 ocupada** pelo Ollama do Windows. Em vez de fechá-lo, a variável `OLLAMA_PORT=11435` foi definida só na sessão do PowerShell (o `.env` não foi editado), e o compose publicou o Ollama na 11435. Isso já estava previsto no compose (`${OLLAMA_PORT:-11434}`); passou a constar em `docs/instalacao.md`.
3. **`ingest` com "health: starting".** O `ingest` usa a mesma imagem da API, e o `HEALTHCHECK` da imagem consulta a porta 8000, que esse container não serve. Ele termina com código 0 em cerca de um minuto, então a observação é inofensiva e não exigiu mudança.
4. **MRR de 0,783 em vez de 0,7877.** O Recall@5 é igual (0,92), mas o MRR da avaliação oficial usou `--k 1 3 5 10`, e a execução no container usou `--k 5`. As posições dentro do top-5 são **idênticas nas 50 perguntas**; só q28 e q29, que ficam nas posições 9 e 8 na avaliação oficial, aparecem sem posição aqui porque a busca parou em 5. Não é diferença de comportamento.
5. **Texto de log com símbolos estranhos no PowerShell 5.1.** A saída nativa do Docker é UTF-8, e o console do PowerShell a lê em outra página de código. Os arquivos desta pasta foram salvos direto em UTF-8 (redirecionamento pelo `cmd`) ou pelos scripts Python, e conferidos. O log do `ollama-pull` é só barras de progresso e não foi guardado; a prova dos modelos é o `ollama-list.txt`.

## Limites desta prova

- Foi **uma** máquina, com conexão rápida (os 5 min 43 s dependem da internet). Em redes lentas, a primeira subida pode levar dezenas de minutos.
- A avaliação oficial com geração (`--generate`) **não** foi repetida no Docker. Só a recuperação foi reproduzida no container. As taxas de geração oficiais vêm da execução do caminho Windows com o Ollama real (`evidencias/avaliacao/`), e a geração varia entre execuções.
- O Docker usou o Ollama 0.12.6 (fixado no compose), e as avaliações oficiais, o Ollama instalado no Windows (família 0.40, ver `evidencias/avaliacao/isolamento-modelo-verificacao/`). Por isso o texto das respostas pode diferir, mesmo com temperatura 0 e semente fixa.
- O print do teste de visão (`print-erro.png`) foi **gerado por um script** com o texto de um erro real do FastAPI; não é captura de uma execução.

## Arquivos

| Arquivo | Conteúdo |
| --- | --- |
| `versoes.txt` | versões do Docker e do Compose, CPUs e memória da VM |
| `compose-ps.txt` | estado dos serviços depois da subida |
| `imagens.txt`, `volumes.txt`, `ollama-list.txt` | imagens, volumes e modelos |
| `health.json` | resposta do `GET /health` |
| `ask-fixtures.json`, `ask-html.json`, `ask-print.json` | respostas completas do `/ask` (com trechos recuperados e tempos) |
| `resumo-checks.json`, `resumo-checks-2a-execucao.json` | resumo das verificações (1ª e 2ª execução) |
| `eval-recursive-hybrid/` | saída do `eval.run_eval` rodado dentro do container (só recuperação) |
| `log-ingest.txt`, `log-api-ultimas-30-linhas.txt` | logs JSON da ingestão e da API |
| `print-erro.png` | imagem enviada no teste de leitura de prints |
