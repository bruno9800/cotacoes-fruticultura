"""Carrega a configuração de um produto (products/<slug>.json)."""

from __future__ import annotations

import json
from pathlib import Path


def products_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "products"


def list_products() -> list[str]:
    return sorted(p.stem for p in products_dir().glob("*.json"))


def load_product(slug: str) -> dict:
    path = products_dir() / f"{slug}.json"
    if not path.exists():
        available = ", ".join(list_products()) or "(nenhum)"
        raise ValueError(f"Produto desconhecido: {slug}. Disponíveis: {available}")
    return json.loads(path.read_text(encoding="utf-8"))
