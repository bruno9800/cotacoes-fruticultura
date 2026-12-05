"""Busca as fontes de um produto. Nada aqui inventa preços.

Cada fonte é tentada com urllib e um timeout curto. O resultado diz
apenas se o texto foi obtido e quantos caracteres vieram — a extração
de valores fica com a síntese (LLM) ou com as evidências passadas
pelo usuário. Uma fonte que falha vira um item de
``could_not_verify`` no relatório final, nunca um preço.
"""

from __future__ import annotations

import re
import urllib.error
import urllib.request


def fetch_text(url: str, timeout: int = 20) -> dict:
    """Tenta baixar *url* e devolve um resumo da tentativa."""
    req = urllib.request.Request(url, headers={"User-Agent": "cotacoes-fruticultura/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="ignore")
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {"url": url, "ok": False, "error": str(exc), "chars": 0, "text": ""}
    text = re.sub(r"<[^>]+>", " ", raw)
    text = re.sub(r"\s+", " ", text).strip()
    return {"url": url, "ok": True, "error": "", "chars": len(text), "text": text[:4000]}


def fetch_product_sources(product: dict) -> list[dict]:
    """Busca todas as fontes declaradas nos mercados do produto."""
    results = []
    for market_key, market in product.get("markets", {}).items():
        for source in market.get("sources", []):
            fetched = fetch_text(source["url"])
            results.append(
                {
                    "market": market_key,
                    "name": source["name"],
                    "url": source["url"],
                    "notes": source.get("notes", ""),
                    **fetched,
                }
            )
    return results
