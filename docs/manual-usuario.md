# Manual do usuário

> As capturas de tela são da execução real do sistema (pilha Docker, com o Ollama real) e ficam em `evidencias/prints/`. Só a captura do modo de demonstração (seção 8) não foi gerada.

## 1. Abrir a interface

Com o projeto no ar (`docker compose up --build`), acesse <http://localhost:8501>.

A barra lateral mostra o **Status**: API, Qdrant, Ollama e quantos chunks existem em cada coleção. Tudo verde indica que o sistema está pronto.

![Tela inicial: barra lateral com o status e as opções, aba Perguntar e campo de pergunta](../evidencias/prints/01-tela-inicial.png)

*Captura: `evidencias/prints/01-tela-inicial.png`*

A interface tem três abas:

- **💬 Perguntar:** para fazer perguntas;
- **📚 Documentos:** para ver o que o assistente sabe;
- **✅ Validação:** para medir se ele acerta.

As opções da barra lateral valem para as três.

## 2. Fazer uma pergunta (aba Perguntar)

A aba funciona como um chat:

- **Para perguntar:** digite no campo **"Escreva sua pergunta e tecle Enter"**, no fim da conversa, e tecle **Enter**. Com a conversa vazia, os botões em **Experimente** também enviam uma pergunta.
- **A conversa:** cada pergunta aparece num balão azul 🧑, e a resposta logo abaixo 📘. Em CPU, a resposta leva de 10 s a 60 s.
- **Os detalhes:** as perguntas anteriores continuam na tela com a resposta e as fontes citadas. A lista completa de trechos aparece só na resposta mais recente.
- **Nova conversa:** limpa a tela.
- **Como funciona:** o quadro **"ℹ️ Como funciona e como testar"** vem aberto na primeira visita e explica, em poucas linhas, o que o sistema é e de onde vem a resposta.
- **Sortear uma pergunta:** o botão **"🎲 Sortear pergunta"**, logo acima do campo de texto, sorteia uma pergunta do conjunto de teste do projeto (50 com resposta na base e 14 fora dela), para você não precisar adivinhar o que perguntar. Escolha ao lado o tipo: qualquer pergunta, só as que têm resposta ou só as fora da base. Depois da resposta, uma faixa **"🎯 Pergunta sorteada"** diz o que era esperado e se o sistema acertou: verde (✅) se acertou, amarela (⚠️) se respondeu citando outro arquivo, vermelha (❌) se recusou o que tinha resposta ou respondeu o que não tinha. Cada clique sorteia uma pergunta que ainda não saiu; quando todas saem, recomeça.
- **Independência:** cada pergunta é respondida de forma independente, só com a documentação. O assistente **não** usa as mensagens anteriores. Por isso, "e no Docker?" sem contexto tende a ser recusada; escreva a pergunta completa.

![Pergunta digitada no campo de chat, pronta para enviar com Enter](../evidencias/prints/02-pergunta.png)

*Captura: `evidencias/prints/02-pergunta.png`*

## 3. Ler a resposta e as fontes

- O cartão **Resposta fundamentada**, com borda azul, traz a resposta. Os números em selo azul (por exemplo, **1**) indicam de qual trecho veio cada afirmação.
- Abaixo, os chips mostram a latência total, o tempo de recuperação e de geração, o modo de busca usado e quantos trechos foram enviados ao modelo.
- Em **Fontes citadas**, cada cartão expansível mostra o arquivo de origem, a seção, a pontuação de relevância (com barra) e o trecho exato recuperado.
- Em **Todos os trechos enviados ao modelo**, aparecem todos os trechos do contexto, inclusive os não citados.

![Resposta fundamentada com selos de citação, chips de latência e fontes citadas](../evidencias/prints/03-resposta-com-citacoes.png)

*Captura: `evidencias/prints/03-resposta-com-citacoes.png`*

## 4. Quando o sistema recusa

Se a documentação não cobre a pergunta (por exemplo, "Como configurar GraphQL no FastAPI?"), aparece o cartão amarelo **Recusa anti-alucinação acionada** com a mensagem "Não encontrei essa informação na documentação indexada." e o motivo:

| Motivo exibido | O que significa |
| --- | --- |
| Nenhum trecho recuperado | A busca não achou nada parecido |
| Abaixo do limite de relevância | Os trechos achados são pouco parecidos com a pergunta |
| O modelo não encontrou a resposta | O modelo leu os trechos e recusou |
| Resposta sem citação descartada | O modelo tentou responder sem citar fonte, e a resposta foi bloqueada |

Na recusa, a lista de baixo passa a se chamar **"Trechos mais próximos encontrados"**. A busca sempre devolve os trechos mais parecidos, mesmo quando nenhum responde. Por isso, uma pontuação alta de relevância ali não quer dizer que a resposta esteja no trecho.

![Cartão amarelo de recusa anti-alucinação para a pergunta "O que é HTML?"](../evidencias/prints/04-recusa.png)

*Captura: `evidencias/prints/04-recusa.png`*

## 5. Comparar estratégias

Na barra lateral, cada opção tem uma explicação logo abaixo e um **?** com mais detalhes:

- **Estratégia de chunking:** *chunking* é como os documentos são cortados em pedaços (chunks) antes de serem indexados. **Recursiva por seções** (padrão) respeita os títulos e os parágrafos e gera pedaços coerentes (136 na base). **Tamanho fixo** (baseline) corta a cada cerca de 800 caracteres sem olhar a estrutura e serve de comparação (94 pedaços).
- **Recuperação:** como a busca escolhe os trechos. **Híbrida** (padrão) combina a busca por significado com a busca por palavras exatas e foi a que mais acertou na avaliação (Recall@5 de 92%). **Híbrida + reranking** reordena os trechos com um modelo extra e piorou (56% a 58%). **Só vetorial** busca por significado. **Só BM25** busca por palavras exatas.
- **Trechos enviados ao modelo (top-k):** de 1 a 10, quantos trechos a busca entrega à IA para escrever a resposta. Poucos (1 a 3) deixam a resposta mais focada, mas podem faltar contexto; muitos (8 a 10) trazem mais contexto, porém ficam mais lentos e aumentam a chance de a IA se confundir. O padrão é 5, o valor da avaliação.
- **Só recuperar (sem LLM):** mostra apenas os trechos que a busca encontrou, sem a IA escrever a resposta. Leva segundos em vez de dezenas de segundos e serve para ver o que a busca acha e comparar estratégias.

![A mesma pergunta com a busca híbrida (responde) e com reranking (recusa e busca mais lenta)](../evidencias/prints/05-comparacao-estrategias.png)

*Captura: `evidencias/prints/05-comparacao-estrategias.png`: a mesma pergunta com a busca híbrida e com a híbrida + reranking.*

## 6. Ver a base de conhecimento (aba Documentos)

Mostra **tudo o que o assistente sabe**: os arquivos de `data/raw_docs/`. Em cima ficam os totais de documentos, seções e chunks por estratégia. Embaixo, uma tabela com uma linha por arquivo, que pode ser filtrada pelo nome. Ao abrir um documento:

- **Texto:** o conteúdo do arquivo, como foi indexado;
- **Chunks:** os pedaços em que ele foi dividido na estratégia da barra lateral (troque a estratégia para comparar);
- **Perguntas de teste:** as perguntas do conjunto de teste que têm a resposta neste arquivo, com o botão **"Testar a recuperação destas perguntas"**.

![Aba Documentos: 20 documentos, 131 seções, 94 e 136 chunks, tabela filtrável e texto de um arquivo](../evidencias/prints/08-documentos.png)

*Captura: `evidencias/prints/08-documentos.png`*

## 7. Validar o sistema (aba Validação)

Roda o conjunto de teste (`eval/datasets/perguntas_teste.json`) contra a API, com a configuração da barra lateral:

1. **Recuperação (rápido, sem LLM):** confere, nas 50 perguntas com resposta, se o trecho esperado chegou entre os top-k. Mostra o Recall@k, os acertos, o MRR e uma tabela com ✅/❌ por pergunta.
2. **Resposta e recusa (usa o LLM):** pergunta ao modelo de verdade. As perguntas com resposta precisam ser respondidas citando o documento esperado, e as perguntas sem resposta precisam ser recusadas. Mostra a taxa de respostas fundamentadas e de recusas corretas.

As duas partes têm **Baixar CSV**. Os números do Modo de Visualização não valem como resultado. Os números oficiais do trabalho vêm de `eval/run_eval.py` (ver [avaliacao.md](avaliacao.md)).

![Aba Validação: Recall@5 de 92% (46/50) e MRR de 0,78, com a tabela por pergunta](../evidencias/prints/09-validacao.png)

*Captura: `evidencias/prints/09-validacao.png`*

## 8. Modo de Visualização (Mock)

Se a máquina não tem Ollama, o `scripts/run_local.ps1` sobe o sistema no Modo de Visualização. Uma faixa azul discreta, **Modo de Visualização (Mock)**, aparece no topo e explica como ativar o LLM real. As respostas passam a ser tópicos com as frases dos trechos recuperados, a seção de origem e a citação de cada uma, além do exemplo de código do trecho principal, em vez de texto gerado por um LLM. O cartão da resposta mostra "Trechos organizados · modo de visualização". A busca, as fontes e a recusa funcionam do mesmo jeito.

*Captura: `evidencias/prints/07-modo-demonstracao.png` (ainda não gerada: o modo de demonstração é só para desenvolvimento e não faz parte da entrega).*

## 9. Falhas tratadas

Se a API ou o Ollama estiverem fora do ar, a interface mostra uma mensagem de erro em vermelho em vez de travar, e o status da barra lateral fica vermelho. O **Histórico da sessão** lista as perguntas feitas, com ✅ para as respondidas e 🛡️ para as recusadas.

![Falha tratada: a interface mostra uma mensagem de erro e o status vermelho quando a API está fora do ar](../evidencias/prints/06-falha-api.png)

*Captura: `evidencias/prints/06-falha-api.png`, com uma segunda instância da interface apontando para uma porta fechada.*
