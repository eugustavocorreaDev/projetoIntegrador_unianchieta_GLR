# Trabalho de pesquisa em padrão ABNT

> **Status: versão final, fechada em 01/12/2026.** O texto foi redigido com apoio do Claude Code a partir do repositório (`README.md`, `docs/` e `evidencias/`) e declara isso no Apêndice A.4. Não há mais campos em aberto nem nota de rascunho. O que foi e o que não foi conferido nas referências está em "Conferência das referências", abaixo. **Os autores devem ler o texto inteiro antes de assinar a entrega:** referência inexistente ou inventada é falta grave (enunciado, seção "Trabalho de pesquisa").

| Arquivo | O que é |
| --- | --- |
| `pesquisa.html` | **Fonte** do trabalho (HTML + CSS de impressão). É o arquivo que se edita |
| `pesquisa-abnt.pdf` | PDF gerado a partir do HTML (31 páginas) |
| `gerar_pdf.py` | Gera o PDF e preenche os números de página do sumário e das listas |
| `README.md` | Este arquivo |

O enunciado pede o PDF em `docs/pesquisa-abnt.pdf`, que é uma cópia idêntica de `pesquisa-abnt.pdf` desta pasta. Depois de regerar o PDF, **copie-o de novo** para esse caminho.

## Como regerar o PDF

Requisitos: Python 3.11 ou mais novo e o Microsoft Edge ou o Google Chrome. O `pypdf` serve só para ler o PDF e descobrir a página de cada seção; instale num ambiente temporário, **fora do repositório**:

```powershell
py -3.11 -m venv $env:TEMP\pdf-venv
& $env:TEMP\pdf-venv\Scripts\python.exe -m pip install pypdf
& $env:TEMP\pdf-venv\Scripts\python.exe docs\pesquisa-abnt\gerar_pdf.py
```

O script imprime o PDF com o navegador em modo headless (`--headless --no-pdf-header-footer --print-to-pdf`), lê o texto de cada página, acha a página de cada título e legenda, grava os números no `pesquisa.html` e imprime de novo, até os números ficarem estáveis (duas rodadas). Se o navegador não for achado sozinho, use `--browser "C:\caminho\msedge.exe"`.

Regras para editar o `pesquisa.html`:

- Edite só o texto e não mexa nos números de página do sumário (`<span class="p" data-for="...">`): o script os reescreve. Depois de qualquer edição, **rode o script de novo**, porque as páginas podem mudar.
- Cada seção ou legenda citada no sumário tem um `id`; se criar uma seção nova, acrescente a linha no sumário com o mesmo `id` em `data-for`.
- A numeração visível usa o contador de páginas do CSS: a capa conta como página 1 e não mostra número, e o número aparece no canto superior direito a partir da Introdução (página 9 neste rascunho), como manda a NBR 14724.

## Formatação aplicada (NBR 14724)

| Item | Como está |
| --- | --- |
| Papel e margens | A4; esquerda e superior 3 cm; direita e inferior 2 cm |
| Fonte | Arial 12 (tabelas e legendas em 10) |
| Entrelinhas | 1,5. O 1,5 do Word equivale a 1,5 x a altura natural da linha do Arial; em CSS, `line-height: 1.725` |
| Citações longas (mais de 3 linhas) | Recuo de 4 cm, fonte 10, espaçamento simples, sem aspas (2 no capítulo 4: trecho da base e resposta do modelo) |
| Seções | Numeradas; primárias em caixa alta e negrito, cada uma em página nova; secundárias em negrito |
| Numeração de página | Canto superior direito, a 2 cm da borda, a partir da Introdução; capa, folha de rosto, resumos, listas e sumário contam, mas não mostram número |
| Ilustrações | 2 figuras, 2 quadros, 3 tabelas, com título acima e fonte abaixo, e lista de ilustrações e de tabelas |
| Citações no texto | Autor-data (NBR 10520): (LEWIS et al., 2020), Nogueira e Cho (2019) |
| Referências | NBR 6023, em ordem alfabética, alinhadas à esquerda, espaçamento simples |

Conferido no PDF gerado: 31 páginas; do 1 INTRODUÇÃO ao 6 CONCLUSÃO são **19 páginas textuais** (páginas 9 a 27), dentro do limite de 12 a 20 do enunciado; o texto extraído do PDF contém o título e todas as seções.

## Campos que estavam em aberto (fechados em 01/12/2026)

- **Informados pelo grupo:** cidade (Franco da Rocha), professor (Alessandro Silva Ferreira), curso (Análise e Desenvolvimento de Sistemas) e o plano do Claude Code ("plano básico", sem mais detalhes).
- **Edições das normas** (referências e citação do capítulo 3.1): NBR 6023:2025 (3ª ed., 21/05/2025), NBR 10520:2023 (2ª ed., jul. 2023) e NBR 14724:2024 (4ª ed., 16/12/2024, corrigida em 01/04/2025). Conferidas por fontes secundárias (guias de bibliotecas universitárias, o aviso do Ibict sobre a NBR 6023:2025 e o registro das normas), sem acesso ao texto pago.
- **Títulos dos sites de documentação:** os quatro títulos entre colchetes, atribuídos por quem redigiu, foram trocados pelo título real de cada página, lido em 01/12/2026 (a documentação do Ollama passou para `https://docs.ollama.com`, pois `https://ollama.com` é o site do produto).
- **Nota de rascunho da capa:** removida.
- **Apêndice A.5:** traz só o que o histórico do Git mostra (não há commits da Larissa; se ela contribuiu de outra forma, o texto deve ser ajustado).
- **Nome da instituição:** capa e folha de rosto trazem "UNIANCHIETA". O grupo deve trocar só se a instituição exigir outro formato.

## Conferência das referências

O texto usa **só** estas fontes, sem nenhuma outra. A tabela diz onde cada uma é citada e o que o texto afirma com ela; os pontos de atenção abaixo dizem o que já foi conferido e o que não foi. Quem quiser repetir a conferência deve abrir a fonte original e checar autores, título, veículo, ano, páginas, identificador e URL, e se a frase do texto é fiel a ela:

| Referência | Onde é citada | O que o texto afirma com ela |
| --- | --- | --- |
| LEWIS et al. (2020), arXiv:2005.11401 | 1.1 e 2.1 | RAG combina memória paramétrica (modelo) e não paramétrica (índice vetorial consultado por recuperador neural) |
| ROBERTSON; ZARAGOZA (2009), v. 3, n. 4, p. 333-389 | 2.2 | O BM25 deriva do arcabouço probabilístico de relevância; a descrição da pontuação |
| NUSSBAUM et al. (2024), arXiv:2402.01613 | 2.3 | O Nomic Embed é uma família de embeddings de texto de contexto longo treinados de forma reproduzível. O texto liga o `nomic-embed-text` do Ollama a essa família: confira se isso vale para a versão usada |
| CORMACK; CLARKE; BÜTTCHER (2009), SIGIR '09, p. 758-759 | 2.4 | Definição do RRF (soma de 1/(k + posição)); a constante k = 60 é escolha do projeto |
| NOGUEIRA; CHO (2019), arXiv:1901.04085 | 2.5 | Uso do BERT como classificador de relevância do par consulta-passagem para reordenar candidatos |
| QWEN TEAM (2024), arXiv:2412.15115 | 2.6 | O Qwen2.5 é uma família de modelos de linguagem descrita no relatório técnico |
| WILSON (1927), v. 22, n. 158, p. 209-212 | 2.7 | Intervalo de confiança de proporção binomial, adequado a amostras pequenas |
| FastAPI, Qdrant, Ollama e Streamlit (documentação oficial, acesso em 1 dez. 2026) | 2.3, 2.6 e 3.2 | Só a existência e a função das ferramentas. Os títulos são os reais de cada página (conferidos em 01/12/2026) |
| ABNT NBR 6023:2025, 10520:2023 e 14724:2024 | 3.1 | O texto segue essas normas. O enunciado cita também as NBR 6028 (resumo), 6027 (sumário) e 6024 (numeração), que não estão na lista: o texto não afirma segui-las pelo número |

Pontos de atenção:

- **Conferido em 30/11/2026, por leitura das fontes originais:** Lewis et al., Nogueira e Cho, Nussbaum et al. e Qwen (páginas do arXiv: título, autores e ano batem); Wilson (1927) e Cormack et al. (2009) (registro do CrossRef: título, autores, ano, volume, número e páginas batem). Ajustes feitos: o autor do relatório do Qwen é "Qwen" (42 autores), então a entrada virou `QWEN et al.`; e a página do Nomic Embed informa "Accepted to TMLR", que pode ser acrescentado se o grupo preferir citar o periódico.
- **Robertson e Zaragoza (2009):** título, autores, periódico, ano e DOI foram confirmados, mas **volume, número e páginas divergem entre as fontes**: o CrossRef e a Emerald informam v. 4, n. 1-2, p. 1-174, enquanto a citação mais difundida é v. 3, n. 4, p. 333-389. Como não deu para decidir, a entrada ficou **sem** volume e páginas, com o DOI. Confira no DBLP ou no Google Acadêmico antes de acrescentá-los.
- **Conferidos em 01/12/2026:** os sites de documentação (as cinco URLs responderam e os títulos foram lidos nas páginas) e as edições das três normas (por fontes secundárias, sem o texto pago). Em aberto, de propósito: o texto das normas não foi lido na íntegra, então o grupo não deve afirmar regras específicas delas além das que a formatação do trabalho aplica.
- As referências em arXiv e em anais estão como foram fornecidas ao redigir o texto (sem local, editora, DOI nem URL). A NBR 6023 pode exigir esses dados; acrescente-os **só** depois de conferi-los na fonte.
- O enunciado pede no mínimo 8 referências, das quais ao menos 4 são artigos científicos, documentação oficial ou normas: há 14 (7 artigos, 4 documentações e 3 normas).
- Nenhuma afirmação sobre a literatura vai além do que a lista acima sustenta. Se encontrar uma frase do capítulo 2 que a fonte não sustente, corrija ou apague.

## Conferência dos números

Todo número do capítulo 4 vem de `evidencias/`: `avaliacao/20261130-*` (recuperação e geração), `avaliacao/isolamento-modelo-verificacao/`, `falhas/casos-de-falha.md` e `docker/`. As três ressalvas obrigatórias estão no texto (resumo, 4.3, 4.4 e capítulo 5): os intervalos de confiança do padrão e do baseline se sobrepõem; os 100% de recusas incluem o u07, que motivou uma regra; e a geração varia entre execuções. Se a avaliação for repetida, atualize as tabelas e o resumo.

A tabela de afirmações do trabalho e a evidência de cada uma está em `evidencias/README.md` (seção 2); complete-a com as páginas deste PDF depois da conferência.
