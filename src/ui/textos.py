# ruff: noqa: E501
"""Textos de ajuda da interface: explicam a configuração para quem não conhece o projeto.

Ficam separados da lógica para que cada texto possa ser lido e revisado sem código ao redor.
"""

STRATEGY_HELP = {
    "recursive": "Divide cada documento respeitando os títulos e os parágrafos, em pedaços coerentes. É a estratégia padrão.",
    "fixed": "Corta o texto a cada cerca de 800 caracteres, sem olhar a estrutura. É a forma simples usada como comparação (baseline).",
}
MODE_HELP = {
    "hybrid": "Combina a busca por significado (vetorial) com a busca por palavras exatas (BM25). Foi a que mais acertou na avaliação (Recall@5 de 92%).",
    "hybrid_rerank": "A híbrida seguida de um modelo extra que reordena os trechos. Na avaliação piorou (56% a 58%): fica só para comparação.",
    "vector": "Só a busca por significado: acha textos parecidos mesmo com palavras diferentes, mas erra nomes exatos.",
    "bm25": "Só a busca por palavras exatas: ótima para nomes de funções, ruim quando a pergunta usa outras palavras.",
}
CHUNKING_HELP = (
    "Chunking é como os documentos são cortados em pedaços (chunks) antes de serem indexados. "
    "Cada pedaço vira um possível trecho de resposta."
)
RETRIEVAL_HELP = "Como a busca escolhe, na base, os trechos mais parecidos com a pergunta."
TOPK_HELP = (
    "Quantos trechos (pedaços de documento) a busca entrega à IA para ela escrever a resposta. "
    "Poucos (1 a 3): resposta mais focada, mas pode faltar contexto. Muitos (8 a 10): mais "
    "contexto, porém mais lento e com mais chance de a IA se confundir. O padrão, 5, é o valor "
    "usado na avaliação."
)
ONLY_SEARCH_HELP = (
    "Mostra só os trechos que a busca encontrou, sem pedir à IA para escrever a resposta. "
    "Leva segundos em vez de dezenas de segundos e serve para ver o que a busca acha. Nenhum "
    "cartão de resposta ou de recusa aparece."
)
HOW_IT_WORKS = """**O que é isto.** Um assistente que responde perguntas sobre uma documentação técnica (FastAPI, Pydantic, pytest e Docker) e **só** com base nela. Os 20 arquivos estão na aba 📚 Documentos.

**De onde vem a resposta.** A busca encontra os trechos dos arquivos mais parecidos com a pergunta. Uma IA que roda no seu computador (Ollama) escreve a resposta usando só esses trechos, e cada afirmação traz um selo **[1]**, **[2]**… que aponta o trecho de origem. Um código confere as citações. Se a resposta não estiver nos arquivos, o sistema **recusa** em vez de inventar.

**Como testar sem chutar perguntas.** Use **🎲 Sortear pergunta**, logo acima do campo de texto: ela sorteia uma pergunta do conjunto de teste do projeto e, depois da resposta, diz se o sistema acertou. Entre elas há perguntas fora da base de propósito, para você ver a recusa. Também vale digitar uma pergunta sua, como "O que é HTML?".

**A barra lateral.** Cada opção tem uma explicação logo abaixo; passe o mouse no **?** para ver mais detalhes. Os valores iniciais são os mesmos da avaliação oficial.

**Tempo.** Cada resposta leva de 15 a 45 segundos, porque a IA roda sem placa de vídeo."""
