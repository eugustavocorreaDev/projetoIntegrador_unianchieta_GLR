# Resultados da avaliação

Todas as execuções foram feitas com o Ollama real (`llm_mode=ollama`, `embed_mode=ollama`); execuções em modo mock nunca entram aqui.

| Pasta | Código | O que é | Vale como resultado oficial? |
| --- | --- | --- | --- |
| `20261130-002403-principal-recursive-hybrid/` | `65bdd18` | Avaliação completa: 2 estratégias × 4 modos de recuperação e geração com `recursive + hybrid` | **Sim** (código final) |
| `20261130-004252-baseline-fixed-vector/` | `65bdd18` | Baseline: `fixed + vector` na recuperação e na geração | **Sim** (código final) |
| `isolamento-modelo-verificacao/` | `65bdd18` | Separa o efeito da verificação do efeito das respostas do modelo entre 15/11 e 30/11 | Análise complementar |
| `calibracao-verificacao-dev/` | `65bdd18` | Calibração da verificação no conjunto de **desenvolvimento** (nunca no de teste) | Análise complementar |
| `20261115-172143-principal-recursive-hybrid/` | `3207b6b` | Avaliação principal anterior à mudança da verificação | Não: histórico |
| `20261115-201630-baseline-fixed-vector/` | `3207b6b` | Baseline anterior à mudança da verificação | Não: histórico |

Comandos e leitura dos números: [docs/checklist-enunciado.md, seção 3](../../docs/checklist-enunciado.md#3-resultados-oficiais-de-30112026).
