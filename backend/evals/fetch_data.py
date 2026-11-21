"""
evals/fetch_data.py — download the public benchmark data used by the evals into evals/data/.

    python -m evals.fetch_data

  SQuAD v2.0 dev        rajpurkar.github.io  (answerable + unanswerable questions)
"""
from __future__ import annotations

from pathlib import Path

import httpx

DATA = Path(__file__).resolve().parent / "data"
SQUAD_URL = "https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json"


def fetch_squad(client: httpx.Client) -> Path:
    out = DATA / "squad_v2_dev.json"
    if not out.exists():
        out.write_bytes(client.get(SQUAD_URL).content)
    return out


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    with httpx.Client(timeout=60, follow_redirects=True) as c:
        print("squad  ->", fetch_squad(c))


if __name__ == "__main__":
    main()
