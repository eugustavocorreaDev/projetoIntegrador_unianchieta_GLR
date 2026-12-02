# Integração contínua (CI)

A CI roda a cada push, em pull requests e em tags `v*` ([`.github/workflows/ci.yml`](../../.github/workflows/ci.yml)): lint (`ruff`), 240 testes (`pytest`) e build das imagens Docker.

| O que | Link |
| --- | --- |
| **Execução verde na tag `v1.0` (nº 20, commit `70294bc`)** | <https://github.com/eugustavocorreaDev/projetoIntegrador_unianchieta_GLR/actions/runs/46788875818> |
| Execuções da tag `v1.0` | <https://github.com/eugustavocorreaDev/projetoIntegrador_unianchieta_GLR/actions?query=branch%3Av1.0> |
| Todas as execuções | <https://github.com/eugustavocorreaDev/projetoIntegrador_unianchieta_GLR/actions> |

**Captura da execução verde na tag:** [`ci-v1.0.png`](ci-v1.0.png), tirada da página da execução nº 20 logo depois que ela terminou. Os dois jobs passaram: "Lint e testes" (52 s) e "Build das imagens" (50 s), em 1 min 48 s no total. As duas anotações amarelas da página são avisos do GitHub sobre a versão do Node usada pelas ações (`actions/checkout`, `setup-python`, `upload-artifact`); não são falhas.
