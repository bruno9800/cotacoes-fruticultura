# Cotações da Fruticultura

Relatórios completos de cotação de produtos da fruticultura, com data de referência em **4 de dezembro de 2026**. Cada relatório cobre três mercados: Vale do Rio São Francisco (produtor/atacado), São Paulo — CEAGESP (atacado) e exportação (FOB, destinos, volumes e valores).

## Relatórios

### Manga Tommy Atkins — [`manga-tommy/report.md`](manga-tommy/report.md)

- **Vale do São Francisco, ao produtor:** R$ 1,27/kg na semana 48/2026 (Cepea/ESALQ via Observatório da Manga da Embrapa), +3,3% vs semana 47, −26,6% vs mesma semana de 2025.
- **São Paulo, CEAGESP (atacado):** ~R$ 3,32/kg no fechamento de outubro/2026; na semana 49 (30/11–04/12) a Tommy foi listada apenas como “tendência favorável de compra”, sem preço numérico.
- **Exportação:** FOB médio de outubro/2026 US$ 1,31/kg, volume 49,9 mil t, receita ~US$ 65 milhões. Destinos jan–out/2026: Holanda 46%, EUA 16%, Espanha 16%.

### Uva Vitória (BRS Vitória) — [`uva-vitoria/report.md`](uva-vitoria/report.md)

- **Vale do São Francisco, ao produtor:** negra sem semente embalada (≈ Vitória) R$ 11,95/kg na semana 48/2026 (+5,94% na semana); sem embalagem R$ 6,50/kg (+8,33%).
- **São Paulo, CEAGESP (atacado), boletim 02/12/2026:** Vitória classe A R$ 13,45/kg (comum, faixa 12,50–14,42); classe B R$ 10,90/kg (comum).
- **Exportação:** não há FOB específico da Vitória nas fontes consultadas; uva de mesa em geral, FOB médio de outubro/2026 US$ 2,43/kg, 16.582 t, ~US$ 40,3 milhões; Europa 73% do volume.

## Estrutura

```
.
├── README.md
├── manga-tommy/
│   ├── report.md
│   └── notes/          # notas de trabalho por fonte
└── uva-vitoria/
    ├── report.md
    └── notes/          # notas de trabalho por fonte
```

## Fontes

Cepea/ESALQ, Embrapa (Observatório da Manga e Observatório da Uva), CEAGESP, Comex Stat/MDIC, Abrafrutas, Conab, HF Brasil e notícias do setor. As fontes completas, com links, estão no final de cada `report.md`.

## Atenção

- Não há cotação oficial publicada para o dia exato de 04/12/2026 em nenhum dos três mercados; cada relatório usa o dado mais recente disponível, com a data explícita.
- Valores por caixa, salvo indicação em contrário, são equivalentes calculados (preço por kg × peso da caixa), não cotações publicadas.
- No relatório da uva, os valores do Vale são apresentados como “negra sem semente (≈ Vitória)”, porque as séries Cepea/Embrapa são divulgadas por categoria; os valores rotulados “Vitória” são os da CEAGESP e do HF Brasil.
