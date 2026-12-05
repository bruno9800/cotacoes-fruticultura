"""Síntese com IA (opcional).

Se ``OPENAI_API_KEY`` estiver definida, envia as evidências e o prompt
de ``prompts/report.md`` para um modelo compatível com a API da OpenAI
e devolve o texto gerado. Sem a chave, devolve ``None`` e o CLI usa o
modelo determinístico de ``report.py``. O modelo nunca recebe permissão
para inventar preços: o prompt exige data e fonte para cada valor.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path


def _prompt() -> str:
    path = Path(__file__).resolve().parents[2] / "prompts" / "report.md"
    return path.read_text(encoding="utf-8") if path.exists() else ""


def synthesize(product: dict, reference_date: str, evidence: dict) -> str | None:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": _prompt()},
            {
                "role": "user",
                "content": json.dumps(
                    {"product": product, "reference_date": reference_date, "evidence": evidence},
                    ensure_ascii=False,
                ),
            },
        ],
        "temperature": 0.2,
    }
    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError):
        return None
    try:
        return payload["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        return None
