# Cotações da Fruticultura — gerador de relatórios com IA

Um projeto em Python que **gera um relatório de cotação para um produto da fruticultura** a partir de um arquivo de configuração do produto. Você informa o produto, ele busca as fontes, sintetiza os dados e monta o relatório em Markdown nos três mercados: Vale do Rio São Francisco, São Paulo (CEAGESP) e exportação.

Os relatórios prontos de 04/12/2026 que estavam aqui antes viraram exemplos de saída, em `manga-tommy/report.md` e `uva-vitoria/report.md`. O conteúdo principal agora é o gerador.

## Como funciona

1. **Produto** — um arquivo em `products/<produto>.json` descreve o produto: nome, variedade, unidade, peso da caixa, mercados e as fontes de cada mercado (Embrapa/Cepea, CEAGESP, Comex Stat/MDIC e outras).
2. **Busca** — `src/cotacoes/fetch.py` tenta buscar o texto das fontes. Fontes que exigem JavaScript, que dão timeout ou que não trazem o dado do dia são registradas em “Não foi possível verificar”, nunca inventadas.
3. **Síntese com IA (opcional)** — se `OPENAI_API_KEY` estiver definida, `src/cotacoes/llm.py` envia as evidências coletadas e o prompt de `prompts/report.md` para um modelo compatível com a API da OpenAI, que redige a leitura geral, a tendência e os fatores. Sem chave, o relatório é montado com o modelo determinístico de `src/cotacoes/report.py`, a partir das evidências.
4. **Montagem** — `src/cotacoes/report.py` calcula variações (%), equivalentes por caixa, monta a tabela comparativa entre os três mercados e a seção de fontes, sempre com data e unidade explícitas.

## Uso

```bash
# sem dependências externas para o modo com evidências
python -m cotacoes --product manga-tommy --reference-date 2026-12-04 \
  --evidence examples/evidence/manga-tommy-2026-12-04.json \
  --output out/manga-tommy-2026-12-04.md

# tentando buscar as fontes ao vivo (requer internet; falhas viram "não verificado")
python -m cotacoes --product uva-vitoria --reference-date 2026-12-04 --fetch \
  --output out/uva-vitoria-2026-12-04.md

# com síntese por IA (requer OPENAI_API_KEY e, opcionalmente, OPENAI_MODEL)
export OPENAI_API_KEY="..."
python -m cotacoes --product manga-tommy --reference-date 2026-12-04 \
  --evidence examples/evidence/manga-tommy-2026-12-04.json \
  --output out/manga-tommy-2026-12-04.md
```

Listar produtos disponíveis:

```bash
python -m cotacoes --list
```

## Adicionar um novo produto

Copie `products/manga-tommy.json` para `products/<novo-produto>.json` e ajuste nome, variedade, mercados, fontes e pesos de caixa. Depois rode:

```bash
python -m cotacoes --product <novo-produto> --reference-date 2026-12-09 --fetch \
  --output out/<novo-produto>-2026-12-09.md
```

## Estrutura

```
.
├── README.md
├── pyproject.toml
├── requirements.txt
├── products/
│   ├── manga-tommy.json      # configuração do produto
│   └── uva-vitoria.json
├── prompts/
│   └── report.md             # prompt usado na síntese com IA
├── src/cotacoes/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py                # CLI: --product, --reference-date, --fetch, --evidence
│   ├── config.py             # carrega products/*.json
│   ├── fetch.py              # busca as fontes (urllib, sem dependências)
│   ├── llm.py                # cliente OpenAI-compatível (opcional)
│   └── report.py             # cálculos e montagem do Markdown
├── examples/
│   └── evidence/             # evidências usadas nos relatórios de exemplo
├── tests/
│   └── test_report.py
├── manga-tommy/              # exemplo de saída (04/12/2026)
└── uva-vitoria/              # exemplo de saída (04/12/2026)
```

## Testes

```bash
python -m pytest tests/ -q
# sem pytest instalado:
python -m unittest discover -s tests -v
```

## Regras do relatório

- Nunca inventar um preço para a data exata: sem cotação publicada, usar o dado mais recente, com a data explícita.
- Valores por caixa são equivalentes calculados (preço por kg × peso da caixa), salvo indicação em contrário.
- Fontes com data, URL e o que foi verificado ao vivo ou apenas via índice.
- O que não foi encontrado vai para “Não foi possível verificar”, com o motivo.
