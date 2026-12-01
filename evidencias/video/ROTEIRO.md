# Roteiro do vídeo de demonstração (3 a 5 minutos)

> **ATENÇÃO: o vídeo exige gravação humana. Este arquivo é só o roteiro; nenhum vídeo foi gravado.** A evidência 1 (`evidencias/README.md`) continua **pendente** até alguém gravar, conferir e salvar o arquivo em `evidencias/video/demo-v1.0.mp4` (ou o link em `evidencias/video/LINK.md`).

O roteiro segue o fluxo **real**, validado em 30/11/2026 no Docker (`evidencias/docker/README.md`): subir com um comando, perguntar, ver a recusa, trocar o modo de busca, abrir as abas Documentos e Validação e mostrar a CI verde. Os tempos abaixo foram medidos nessa execução, em CPU, sem GPU.

## 1. Tempos reais (para planejar a edição)

| Etapa | Tempo medido | O que fazer na edição |
| --- | --- | --- |
| `docker compose up --build -d` **do zero** (baixa imagens e modelos) | **5 min 43 s** com internet rápida; em rede lenta, pode passar de 30 min | **Não gravar do zero**: ver a seção 2 |
| `docker compose up --build -d` com imagens, volumes e modelos em cache | **20 s** | Mostrar inteira |
| `GET /health` | menos de 1 s | Mostrar |
| Pergunta respondida ("Como compartilho fixtures...") | 27,6 s na 1ª vez (modelo carregando) e 17 a 19 s depois | **Cortar a espera** (acelerar 4x ou corte seco com "(espera cortada)" na tela) |
| Pergunta recusada ("O que é HTML?") | 13 a 14 s | Cortar a espera |
| Pergunta com reranking | 11 s de resposta; a busca com reranking leva 2,3 s, contra 55 ms da híbrida | Cortar a espera |
| Pergunta com print (opcional) | 82 s (a leitura da imagem leva 57 s) | Não incluir no vídeo |
| Aba Validação, parte 1 (50 perguntas, sem LLM) | alguns segundos | Mostrar |

Em CPU, **cada resposta com o LLM leva de 15 s a 45 s**. Corte essas esperas na edição, mas **avise no vídeo** que o tempo foi cortado, para não parecer que a resposta é instantânea.

## 2. Preparação (fazer antes de apertar "gravar")

### Ambiente

- [ ] Rodar **uma vez, antes**, `docker compose up --build -d` e esperar terminar: isso baixa as imagens e os modelos (~2,3 GB de modelos e alguns GB de imagens). Depois, `docker compose down` **sem `-v`** (o `-v` apaga os modelos e o índice, e a subida do vídeo voltaria a levar dezenas de minutos).
- [ ] Se o Ollama também estiver instalado e aberto no Windows (porta 11434), defina `$env:OLLAMA_PORT="11435"` na sessão do PowerShell **antes** da subida, ou feche o Ollama do Windows.
- [ ] Fechar os outros programas (principalmente navegadores com muitas abas e programas pesados): o modelo de 3B usa cerca de 2,5 GB de RAM e disputa a CPU com qualquer outro processo, o que aumenta as esperas.
- [ ] Conferir que as portas 8000, 8501, 6333 e 11434 (ou 11435) estão livres.
- [ ] Conferir que `docker compose ps` não mostra nada rodando ao começar.

### Privacidade (nada disso pode aparecer no vídeo)

- [ ] **Não abrir nem mostrar o `.env`**, nem o editor com ele aberto. Ele não tem chaves, mas é arquivo local.
- [ ] No terminal, usar um prompt neutro para não mostrar o nome do usuário do Windows nem o caminho da pasta pessoal: no PowerShell, `function prompt { "PS> " }`, depois `cd` até a raiz do repositório e limpar a tela (`cls`).
- [ ] Gravar com um perfil limpo do navegador (janela anônima ou perfil novo), sem favoritos, sem extensões e sem a conta pessoal do GitHub visível no canto da tela.
- [ ] Não digitar dados pessoais nas perguntas.
- [ ] Notificações do Windows e de aplicativos desligadas (modo "Não perturbe").

### Gravação

- [ ] **OBS Studio** (gratuito): cena com "Captura de tela" da tela inteira, saída 1920x1080, 30 fps, MP4 (H.264), áudio do microfone. Gravar 10 s de teste e ouvir.
- [ ] Resolução da tela em 1920x1080, zoom do navegador em 100% a 125%, fonte do terminal em 16 pt ou maior.
- [ ] Abas do navegador prontas: `http://localhost:8501` (abrir depois da subida) e a página de Actions do repositório (<https://github.com/eugustavocorreaDev/projetoIntegrador_unianchieta_GLR/actions>).
- [ ] Os três integrantes devem aparecer ou falar (a defesa oral é individual). Sugestão de divisão, conforme os papéis do README: **Gustavo** abre, sobe o Docker e fecha com limitações; **Rafael** conduz a interface; **Larissa** apresenta Documentos, Validação e a CI.
- [ ] Ensaiar uma vez inteira, cronometrando. Alvo: **4 min 30 s** depois da edição; nunca menos de 3 min nem mais de 5 min.

## 3. Roteiro com marcação de tempo

Tempos do **vídeo final** (já sem as esperas cortadas).

### 0:00 a 0:20 · Abertura

- **Mostrar:** a página do repositório no GitHub (README) ou um slide com o título.
- **Falar:** "Somos Gustavo, Larissa e Rafael, da UniAnchieta. Este é o Projeto Integrador, Tema 4: um assistente que responde dúvidas sobre uma documentação técnica sempre citando a fonte e que recusa quando a resposta não está nela. Tudo roda localmente e sem custo: FastAPI, Streamlit, Qdrant e Ollama."

### 0:20 a 1:05 · Subir tudo com um comando

- **Mostrar:** o terminal, na raiz do repositório, com o prompt neutro.
- **Digitar:**

  ```powershell
  docker compose up --build -d
  docker compose ps
  Invoke-RestMethod http://localhost:8000/health
  ```

  (Em Linux ou macOS: `curl http://localhost:8000/health`. Sem o `-d`, o comando também funciona, mas mostra os logs de todos os serviços e demora para devolver o terminal.)
- **O que deve aparecer:** a subida em cerca de 20 s; no `docker compose ps`, `ollama` e `qdrant` rodando, `ollama-pull` e `ingest` em `Exited (0)`, `api` em `(healthy)` e `frontend` no ar; no `/health`, `status: ok`, `llm_mode: ollama`, `qdrant_mode: server` e as coleções `fixed: 94` e `recursive: 136`.
- **Falar:** "Um comando sobe seis serviços: o Ollama, o Qdrant, o download dos modelos, a ingestão, a API e a interface. **Esta é uma subida com tudo em cache: leva uns 20 segundos. Na primeira vez, o Docker baixa as imagens e os modelos, cerca de 5 a 6 minutos com internet rápida na nossa máquina, e mais em redes lentas.** A API confirma que as duas coleções estão indexadas: 94 chunks no chunking de tamanho fixo e 136 no recursivo."

### 1:05 a 1:20 · Abrir a interface

- **Mostrar:** `http://localhost:8501`, barra lateral com **Status** (API, Qdrant e Ollama verdes, 94 e 136 chunks) e os controles de Estratégia, Recuperação e top-k.
- **Falar:** "A interface tem três abas: Perguntar, Documentos e Validação. A barra lateral mostra que os serviços estão no ar."

### 1:20 a 2:00 · Pergunta respondida, com citação

- **Digitar no campo de chat e teclar Enter:** `Como compartilho fixtures entre vários arquivos de teste?`
- **Mostrar:** o balão da pergunta, a resposta com os selos azuis de citação, **Fontes citadas** (`pytest-fixtures.md`), os chips de latência e, abrindo uma fonte, o trecho exato.
- **Espera real:** 17 a 28 s. Cortar, com o aviso "(espera cortada)".
- **Falar:** "Cada afirmação traz o número da fonte. A fonte citada é o `pytest-fixtures.md`, e dá para abrir o trecho exato. Uma verificação em código confere se as citações existem e se sustentam a frase; sem isso, a resposta vira recusa."

### 2:00 a 2:30 · Pergunta recusada

- **Digitar:** `O que é HTML?`
- **Mostrar:** o cartão amarelo **Recusa anti-alucinação acionada**, a mensagem "Não encontrei essa informação na documentação indexada." e os "Trechos mais próximos encontrados".
- **Espera real:** 13 a 14 s. Cortar.
- **Falar:** "HTML é conhecimento geral, mas não está na documentação indexada, então o sistema recusa de propósito. Para uma documentação técnica, uma resposta errada e confiante é pior do que nenhuma resposta."

### 2:30 a 3:10 · Trocar o modo de busca: o reranker é pior

- **Fazer:** na barra lateral, trocar **Recuperação** para **Híbrida + reranking** e perguntar `Quais nomes de arquivo o pytest reconhece como arquivos de teste?`. Se quiser mostrar o contraste completo, faça a mesma pergunta antes no modo **Híbrida (recomendada)**: ela responde citando `pytest-fundamentos.md`; com o reranking, o sistema recusa.
- **Mostrar:** os dois resultados na mesma tela (captura equivalente: `evidencias/prints/05-comparacao-estrategias.png`) e os chips: a busca híbrida levou 55 ms, e com reranking, 2.306 ms.
- **Espera real:** 11 a 20 s por pergunta. Cortar.
- **Atenção:** a recuperação é determinística, mas a geração varia entre execuções. Na validação de 30/11, a híbrida respondeu e o reranking recusou; se na gravação o reranking responder, aponte nos trechos recuperados que a ordem piorou (a seção "Como o pytest encontra os testes", de `pytest-fundamentos.md`, que a híbrida põe em 1º lugar, não aparece entre os cinco primeiros) e a lentidão da busca, em vez de afirmar que ele sempre recusa.
- **Falar:** "Esperávamos que o reranking melhorasse a busca. Medimos o contrário: o Recall@5 caiu de 92% para 56% a 58%, e a busca passou de 43 ms para 2,3 s em média. Por isso o padrão é a busca híbrida, sem reranking. Está registrado como decisão de arquitetura, a ADR 002."

### 3:10 a 3:40 · Aba Documentos

- **Mostrar:** a aba **Documentos**: 20 documentos, 131 seções, 94 e 136 chunks; abrir um documento e a visão **Chunks**.
- **Falar:** "Esta é toda a base de conhecimento: 20 documentos que escrevemos para o projeto, sobre FastAPI, Pydantic, pytest e Docker. O assistente só sabe isto. Aqui dá ver como cada estratégia dividiu o texto."

### 3:40 a 4:10 · Aba Validação, com o Recall@5

- **Fazer:** abrir a aba **Validação** e clicar em **Rodar as 50 perguntas com resposta** (parte 1, sem LLM).
- **Mostrar:** Recall@5 de **92%**, acertos **46/50**, MRR **0,78**, e a tabela com ✅ por pergunta.
- **Falar:** "A aba roda o conjunto de teste ao vivo. Em 46 das 50 perguntas, o trecho certo está entre os cinco primeiros. É o mesmo número da avaliação oficial: Recall@5 de 92%, contra 80% do baseline de tamanho fixo com busca só vetorial. Com 50 perguntas, os intervalos de confiança dessas duas estimativas se sobrepõem, então não afirmamos diferença comprovada."

### 4:10 a 4:30 · CI verde no GitHub

- **Mostrar:** a página de Actions do repositório, com a execução mais recente **verde**: "Lint e testes" e "Build das imagens". Depois da tag `v1.0`, mostrar a execução da tag.
- **Falar:** "A integração contínua roda o lint, 207 testes e o build das imagens a cada push."

### 4:30 a 5:00 · Limitações e encerramento

- **Mostrar:** o README do repositório, seção **Resultados**, ou um slide com a lista da seção 4.
- **Falar:** as limitações da seção 4 (escolha de 3 a 4) e o encerramento: "Obrigado."

## 4. Limitações a mencionar (honestidade vale nota)

Mencione pelo menos estas, em uma frase cada:

1. **Base própria e pequena:** 20 documentos escritos para o projeto (com apoio de IA e revisados pelo grupo), 136 chunks. Os resultados não se generalizam para uma documentação grande.
2. **Poucas perguntas:** com 50 perguntas, os intervalos de confiança do padrão (81 a 97%) e do baseline (67 a 89%) se sobrepõem. A diferença não é conclusiva.
3. **Os 100% de recusas corretas (14/14) incluem uma pergunta, a u07, que motivou uma regra da verificação.** Para ela, o resultado não é independente.
4. **26% de falsas recusas:** o modelo de 3B recusa ou esquece de citar em perguntas que têm resposta.
5. **A geração varia entre execuções:** 31 das 64 respostas brutas mudaram entre 15/11 e 30/11, com temperatura 0 e semente fixa. A causa (atualização do Ollama) não foi confirmada.
6. **A verificação de citações é lexical:** uma paráfrase errada que reaproveita as palavras do trecho passa.
7. **Em CPU, cada resposta leva de 15 s a 45 s**, sem streaming, e a avaliação oficial com geração foi rodada no caminho Windows; no Docker foi reproduzida só a recuperação.

## 5. Depois de gravar

- [ ] Assistir inteiro: nada de `.env`, caminho da pasta pessoal, e-mail ou conta pessoal na tela; áudio claro; esperas cortadas avisadas.
- [ ] Conferir a duração (3 a 5 minutos) e se o fluxo mostra: subida, interface, pergunta com citação, recusa, troca de modo, Documentos, Validação com Recall@5 e CI verde.
- [ ] Exportar em MP4 (H.264, 1080p). Se o arquivo passar de 100 MB (limite do GitHub), publicar como "não listado" no YouTube ou no Google Drive e colocar o link em `evidencias/video/LINK.md`. Caso contrário, salvar como `evidencias/video/demo-v1.0.mp4`.
- [ ] Atualizar a linha 1 da tabela de `evidencias/README.md` para "Feito" e preencher a coluna de tempos do índice de afirmações (seção 2 do mesmo arquivo).
- [ ] Guardar também um trecho de `logs/app.log` da sessão gravada em `evidencias/logs/` (a evidência 4 pede coerência com o vídeo), conferindo que ele não tem dados pessoais.
