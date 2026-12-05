"""CLI do gerador de relatórios de cotação.

Exemplos:
    python -m cotacoes --list
    python -m cotacoes --product manga-tommy --reference-date 2026-12-04 \
        --evidence examples/evidence/manga-tommy-2026-12-04.json \
        --output out/manga-tommy-2026-12-04.md
    python -m cotacoes --product uva-vitoria --reference-date 2026-12-04 --fetch \
        --output out/uva-vitoria-2026-12-04.md
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import config, fetch, llm, report

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def _load_evidence(path: str | None) -> dict:
    if not path:
        return {}
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="cotacoes", description="Gera um relatório de cotação para um produto da fruticultura.")
    parser.add_argument("--product", help="Slug do produto, ex.: manga-tommy")
    parser.add_argument("--reference-date", help="Data de referência, ex.: 2026-12-04")
    parser.add_argument("--evidence", help="Arquivo JSON com as evidências coletadas")
    parser.add_argument("--fetch", action="store_true", help="Tentar buscar as fontes ao vivo")
    parser.add_argument("--output", help="Arquivo de saída (.md). Sem ele, imprime na tela.")
    parser.add_argument("--list", action="store_true", help="Lista os produtos disponíveis")
    args = parser.parse_args(argv)

    if args.list:
        for slug in config.list_products():
            print(slug)
        return 0
    if not args.product or not args.reference_date:
        parser.error("--product e --reference-date são obrigatórios (ou use --list).")

    product = config.load_product(args.product)
    evidence = _load_evidence(args.evidence)

    if args.fetch:
        fetched = fetch.fetch_product_sources(product)
        failed = [f"{f['name']} ({f['url']}) — {f['error'] or 'sem texto'}" for f in fetched if not f["ok"]]
        if failed:
            evidence.setdefault("could_not_verify", []).extend(failed)
        evidence.setdefault("_fetched_sources", fetched)

    ai_text = llm.synthesize(product, args.reference_date, evidence)
    text = report.render_report(product, args.reference_date, evidence, ai_text=ai_text)

    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"Relatório gerado: {out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
