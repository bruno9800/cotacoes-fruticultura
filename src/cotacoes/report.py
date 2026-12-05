"""Cálculos e montagem do relatório em Markdown.

O formato é o mesmo dos relatórios completos de exemplo: resumo
detalhado, achados por mercado com séries e tabelas, variação
consolidada, tendência de oferta e demanda, fatores por categoria,
comparação entre os três mercados, o que não foi possível verificar
e fontes detalhadas. Nenhum valor é inventado: quando não há
evidência, a seção correspondente diz isso.
"""

from __future__ import annotations


def pct_change(new: float, old: float) -> float | None:
    if old in (0, None) or new is None:
        return None
    return (new / old - 1) * 100


def fmt_pct(value: float | None) -> str:
    if value is None:
        return "—"
    return f"{value:+.1f}%".replace(".", ",")


def fmt_br(value: float, decimals: int = 2) -> str:
    return f"{value:.{decimals}f}".replace(".", ",")


def box_equivalents(price_per_kg: float, weights: list[float]) -> str:
    parts = [f"R$ {fmt_br(price_per_kg * w)}/caixa de {w:g} kg" for w in weights]
    return "; ".join(parts)


def _market_block(key: str, market: dict, evidence: dict) -> str:
    data = evidence.get(key, {}) or {}
    lines: list[str] = []
    # Detalhe completo, quando a evidência traz: série, tabelas e contexto.
    detail = evidence.get(f"{key}_detail")
    if detail:
        lines.append(detail.strip())
        lines.append("")
    if not data:
        lines.append("Sem evidência coletada para este mercado nesta rodada — ver “Não foi possível verificar”.")
        return "\n".join(lines)
    price = data.get("price")
    if price is not None:
        lines.append(f"**Preço mais recente: {data.get('currency', 'R$')} {fmt_br(price)}/{data.get('unit', 'kg')}** — {data.get('date', 'data não informada')}.")
        if data.get("previous_price") is not None:
            lines.append(f"Variação na semana: {fmt_pct(pct_change(price, data['previous_price']))} (anterior: {data.get('currency', 'R$')} {fmt_br(data['previous_price'])}).")
        if data.get("box_weights"):
            lines.append(f"Equivalentes calculados por caixa: {box_equivalents(price, data['box_weights'])}.")
    labels = {"note": "Observação", "range": "Faixa", "volume": "Volume", "revenue": "Receita", "destinations": "Destinos"}
    for field in ("note", "range", "volume", "revenue", "destinations"):
        if data.get(field):
            lines.append(f"{labels[field]}: {data[field]}")
    if data.get("source"):
        lines.append(f"Fonte: {data['source']}.")
    if market.get("series_note"):
        lines.append(f"Atenção metodológica: {market['series_note']}")
    return "\n".join(lines)


def _factors_section(evidence: dict) -> list[str]:
    factors = evidence.get("factors")
    if not factors:
        return []
    lines = ["## Fatores que influenciam os preços", ""]
    if isinstance(factors, dict):
        for category, items in factors.items():
            lines.append(f"### {category}")
            lines.append("")
            lines += [f"- {item}" for item in items]
            lines.append("")
    else:
        lines += [f"- {item}" for item in factors]
        lines.append("")
    return lines


def render_report(product: dict, reference_date: str, evidence: dict, ai_text: str | None = None) -> str:
    name = product["name"]
    markets = product.get("markets", {})
    lines = [
        f"# Cotação de {name} — referência {reference_date}",
        "",
        "## Resumo",
        "",
    ]
    if evidence.get("summary"):
        lines.append(evidence["summary"].strip())
        lines.append("")
    else:
        lines.append(f"Data de referência: **{reference_date}**. Sem cotação oficial publicada para o dia exato, o relatório usa o dado mais recente disponível, com a data explícita.")
        lines.append("")
    for key in ("vale", "ceagesp", "export"):
        data = evidence.get(key, {}) or {}
        price = data.get("price")
        label = markets.get(key, {}).get("label", key)
        if price is not None:
            lines.append(f"- **{label}: {data.get('currency', 'R$')} {fmt_br(price)}/{data.get('unit', 'kg')}** — {data.get('date', '')}.")
        else:
            lines.append(f"- **{label}:** sem valor numérico verificado nesta rodada.")
    lines += ["", "## Achados", ""]
    titles = {"vale": "1. Vale do Rio São Francisco (Petrolina-PE / Juazeiro-BA) — produtor e atacado",
              "ceagesp": "2. São Paulo — CEAGESP e atacado",
              "export": "3. Mercado externo / exportação — FOB, destinos, volumes e valores"}
    for key in ("vale", "ceagesp", "export"):
        if key in markets:
            lines.append(f"### {titles.get(key, key)}")
            lines.append("")
            lines.append(_market_block(key, markets[key], evidence))
            lines.append("")
    if evidence.get("variation_table"):
        lines += ["## Variação semanal e mensal (consolidado)", "", evidence["variation_table"].strip(), ""]
    if evidence.get("trend"):
        lines += ["## Tendência de oferta e demanda", ""]
        lines += [f"- {item}" for item in evidence["trend"]]
        lines.append("")
    if ai_text:
        lines += ["## Leitura (síntese com IA)", "", ai_text.strip(), ""]
    lines += _factors_section(evidence)
    lines += ["## Comparação entre os três mercados", ""]
    lines.append("| Mercado | Preço mais recente | Data | Unidade | Leitura |")
    lines.append("|---|---|---|---|---|")
    for key in ("vale", "ceagesp", "export"):
        data = evidence.get(key, {}) or {}
        price = data.get("price")
        price_txt = f"{data.get('currency', 'R$')} {fmt_br(price)}" if price is not None else "—"
        reading = (evidence.get("comparison", {}) or {}).get(key, "—")
        lines.append(f"| {markets.get(key, {}).get('label', key)} | {price_txt} | {data.get('date', '—')} | {data.get('unit', 'kg')} | {reading} |")
    lines.append("")
    if evidence.get("comparison_reading"):
        lines.append(evidence["comparison_reading"].strip())
        lines.append("")
    lines += ["## Não foi possível verificar", ""]
    missing = evidence.get("could_not_verify") or ["Cotação do dia exato — nenhuma fonte publicou cotação para a data de referência até o momento da pesquisa."]
    lines += [f"- {item}" for item in missing]
    lines.append("")
    lines += ["## Fontes", ""]
    detailed = evidence.get("sources")
    if detailed:
        for source in detailed:
            note = f" — {source['note']}" if source.get("note") else ""
            lines.append(f"- {source['name']}: {source['url']}{note}")
    else:
        for key, market in markets.items():
            for source in market.get("sources", []):
                lines.append(f"- {source['name']}: {source['url']}")
    lines.append("")
    # Conclusão geral: síntese curta + confirmação do preço final de cada mercado.
    lines += ["## Conclusão", ""]
    if evidence.get("conclusion"):
        lines.append(evidence["conclusion"].strip())
        lines.append("")
    else:
        lines.append("Síntese: sem conclusão detalhada nas evidências desta rodada — ver os preços confirmados abaixo.")
        lines.append("")
    lines.append("**Confirmação de preço final:**")
    lines.append("")
    final_prices = evidence.get("final_prices") or {}
    for key in ("vale", "ceagesp", "export"):
        data = evidence.get(key, {}) or {}
        price = data.get("price")
        label = markets.get(key, {}).get("label", key)
        verdict = final_prices.get(key, "")
        if price is not None:
            lines.append(f"- **{label}: {data.get('currency', 'R$')} {fmt_br(price)}/{data.get('unit', 'kg')}** — {data.get('date', '')}. {verdict}".strip())
        elif verdict:
            lines.append(f"- **{label}:** {verdict}")
        else:
            lines.append(f"- **{label}:** sem preço final confirmado nesta rodada.")
    lines.append("")
    return "\n".join(lines)
