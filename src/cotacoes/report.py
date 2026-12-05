"""Cálculos e montagem do relatório em Markdown.

O formato segue o dos relatórios de exemplo: resumo com a cotação
mais recente de cada mercado, variação semanal/mensal, tendência,
fatores, comparação entre os três mercados, o que não foi possível
verificar e as fontes. Nenhum valor é inventado: quando não há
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
    label = market.get("label", key)
    lines = [f"### {label}", ""]
    if not data:
        lines.append("Sem evidência coletada para este mercado nesta rodada — ver “Não foi possível verificar”.")
        return "\n".join(lines)
    price = data.get("price")
    if price is not None:
        lines.append(f"**Preço mais recente: {data.get('currency', 'R$')} {fmt_br(price)}/{data.get('unit', 'kg')}** — {data.get('date', 'data não informada')}.")
        if data.get("previous_price") is not None:
            lines.append(f"Variação na semana: {fmt_pct(pct_change(price, data['previous_price']))} (anterior: {fmt_br(data['previous_price'])}).")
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


def render_report(product: dict, reference_date: str, evidence: dict, ai_text: str | None = None) -> str:
    name = product["name"]
    markets = product.get("markets", {})
    lines = [
        f"# Cotação de {name} — referência {reference_date}",
        "",
        "## Resumo",
        "",
        f"Data de referência: **{reference_date}**. Sem cotação oficial publicada para o dia exato, o relatório usa o dado mais recente disponível, com a data explícita.",
        "",
    ]
    for key in ("vale", "ceagesp", "export"):
        data = evidence.get(key, {}) or {}
        price = data.get("price")
        label = markets.get(key, {}).get("label", key)
        if price is not None:
            lines.append(f"- **{label}: {data.get('currency', 'R$')} {fmt_br(price)}/{data.get('unit', 'kg')}** — {data.get('date', '')}.")
        else:
            lines.append(f"- **{label}:** sem valor numérico verificado nesta rodada.")
    lines += ["", "## Mercados", ""]
    for key in ("vale", "ceagesp", "export"):
        if key in markets:
            lines.append(_market_block(key, markets[key], evidence))
            lines.append("")
    if ai_text:
        lines += ["## Leitura (síntese com IA)", "", ai_text.strip(), ""]
    elif evidence.get("factors"):
        lines += ["## Fatores que influenciam os preços", ""]
        lines += [f"- {f}" for f in evidence["factors"]]
        lines.append("")
    lines += ["## Comparação entre os três mercados", ""]
    lines.append("| Mercado | Preço mais recente | Data | Unidade |")
    lines.append("|---|---|---|---|")
    for key in ("vale", "ceagesp", "export"):
        data = evidence.get(key, {}) or {}
        price = data.get("price")
        price_txt = f"{data.get('currency', 'R$')} {fmt_br(price)}" if price is not None else "—"
        lines.append(f"| {markets.get(key, {}).get('label', key)} | {price_txt} | {data.get('date', '—')} | {data.get('unit', 'kg')} |")
    lines.append("")
    lines += ["## Não foi possível verificar", ""]
    missing = evidence.get("could_not_verify") or ["Cotação do dia exato — nenhuma fonte publicou cotação para a data de referência até o momento da pesquisa."]
    lines += [f"- {item}" for item in missing]
    lines.append("")
    lines += ["## Fontes", ""]
    for key, market in markets.items():
        for source in market.get("sources", []):
            lines.append(f"- {source['name']}: {source['url']}")
    lines.append("")
    return "\n".join(lines)
