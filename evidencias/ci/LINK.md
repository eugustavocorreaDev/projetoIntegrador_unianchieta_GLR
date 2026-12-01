# Integração contínua (CI)

A CI roda a cada push, em pull requests e em tags `v*` ([`.github/workflows/ci.yml`](../../.github/workflows/ci.yml)): lint (`ruff`), 240 testes (`pytest`) e build das imagens Docker.

| O que | Link |
| --- | --- |
| Execuções da tag `v1.0` | <https://github.com/eugustavocorreaDev/projetoIntegrador_unianchieta_GLR/actions?query=branch%3Av1.0> |
| Todas as execuções | <https://github.com/eugustavocorreaDev/projetoIntegrador_unianchieta_GLR/actions> |

**Captura da execução verde na tag** (`ci-v1.0.png`): pendente. Só pode ser tirada depois que a execução da tag terminar; salve-a nesta pasta com esse nome.
