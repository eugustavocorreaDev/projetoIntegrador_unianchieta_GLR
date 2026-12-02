# Integração contínua (CI)

A CI roda a cada push, em pull requests e em tags `v*` ([`.github/workflows/ci.yml`](../../.github/workflows/ci.yml)): lint (`ruff`), 240 testes (`pytest`) e build das imagens Docker.

| O que | Link |
| --- | --- |
| **Execução verde nº 20, no commit `70294bc` (o código da tag `v1.0`)** | <https://github.com/eugustavocorreaDev/projetoIntegrador_unianchieta_GLR/actions/runs/46788875818> |
| Execuções da tag `v1.0` | <https://github.com/eugustavocorreaDev/projetoIntegrador_unianchieta_GLR/actions?query=branch%3Av1.0> |
| Todas as execuções | <https://github.com/eugustavocorreaDev/projetoIntegrador_unianchieta_GLR/actions> |

**Sobre a tag e a captura:** a tag `v1.0` foi criada no commit `70294bc` e depois movida para o commit final, que só acrescenta documentação (PDF da pesquisa, link do vídeo e quarto integrante), porque o enunciado só considera o que está na tag. O código (`src/`, `eval/`, `tests/`, Docker) é idêntico, e a CI roda de novo na tag (link estável acima, "Execuções da tag `v1.0`").

**Captura da execução verde:** [`ci-v1.0.png`](ci-v1.0.png), tirada da página da execução nº 20 (commit `70294bc`, disparada pela tag no primeiro momento) logo depois que ela terminou. Os dois jobs passaram: "Lint e testes" (52 s) e "Build das imagens" (50 s), em 1 min 48 s no total. As duas anotações amarelas da página são avisos do GitHub sobre a versão do Node usada pelas ações (`actions/checkout`, `setup-python`, `upload-artifact`); não são falhas.
