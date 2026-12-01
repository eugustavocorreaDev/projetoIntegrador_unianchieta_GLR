# Isolamento do efeito: verificação (código) × respostas do modelo

Feita em 30/11/2026, depois de reexecutar a avaliação oficial no código final (`65bdd18`).

## Por que existe

A avaliação de 15/11 (código `3207b6b`) e a de 30/11 (código `65bdd18`) diferem em **duas** coisas ao mesmo tempo:

1. a verificação de citações mudou em 24/11 (termos críticos, reparo de citação e atribuição por trecho);
2. as respostas brutas do `qwen2.5:3b` mudaram: só 33 das 64 são idênticas, apesar de temperatura 0 e semente fixa. O Ollama atualizou de 0.40.16 para 0.40.18 no intervalo, mas essa causa **não foi confirmada**. O modelo (mesmo digest), o prompt e o conjunto de teste são os mesmos.

Sem separar as duas, não dá para dizer quanto da melhora vem do código.

## Método

`isolar_efeito.py` não chama o LLM. Ele recupera os top-5 trechos de cada pergunta (a recuperação é determinística: o Recall@k das duas rodadas é idêntico) e aplica a verificação **antiga** (carregada do commit `3207b6b`) e a **atual** às respostas brutas de cada rodada (`generation_per_question.csv`, coluna `raw_answer`).

Para reproduzir, é preciso o índice da avaliação e o Ollama aberto (para o embedding das perguntas): `python -m eval.run_eval --reindex` cria o índice em `QDRANT_PATH`, e depois `python evidencias/avaliacao/isolamento-modelo-verificacao/isolar_efeito.py` regrava `resultado.json`.

## Resultado (50 perguntas com resposta e 14 sem)

| Respostas brutas do modelo | Verificação de 15/11 | Verificação atual |
| --- | --- | --- |
| Rodada de 15/11 | 31/50 respondidas; recusas 13/14 (u07 aceita) | **37/50**; recusas **14/14** |
| Rodada de 30/11 | 36/50 respondidas; recusas 13/14 (u07 aceita) | **37/50**; recusas **14/14** |

Em nenhuma das quatro células houve resposta com fonte errada.

## Leitura

- **Efeito do código:** com as mesmas respostas, a verificação atual responde mais (+6 na rodada de 15/11, +1 na de 30/11) e barra o u07 nas duas.
- **Efeito do modelo/Ollama:** com a verificação antiga, as respostas de 30/11 rendem +5 respondidas. Parte da melhora entre 15/11 e 30/11 **não é mérito do código**.
- **Estabilidade:** com a verificação atual, as duas rodadas dão o mesmo 37/50, enquanto com a antiga o resultado oscilou de 31 para 36. A regra nova é menos sensível à variação do modelo.

## Limitações

- O u07 motivou a regra de termos críticos; barrá-lo não é uma estimativa independente (caso de falha 3).
- A análise reaplica as regras às respostas existentes. Não mede como o modelo se comportaria numa terceira execução.
- A causa da mudança nas respostas brutas é uma hipótese (atualização do Ollama).
