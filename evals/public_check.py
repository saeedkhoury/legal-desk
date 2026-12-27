"""Real public retrieval calibration. Never prints or exports passage text."""

import json
from pathlib import Path
from time import perf_counter

from backend.kb.index import LocalEmbedder
from backend.kb.public import load
from backend.kb.public_search import PublicIndex

ROOT = Path(__file__).resolve().parents[1]


def measure(index):
    groups = json.loads((ROOT / "evals/public.json").read_text(encoding="utf8"))
    worst = 0
    failures = []
    total = 0
    for key, queries in groups.items():
        for i, query in enumerate(queries):
            start = perf_counter()
            result = index.search(query)
            worst = max(worst, perf_counter() - start)
            total += 1
            if [h.chunk.chunk_id for h in result.selected] != ([] if key == "negative" else [key]):
                failures.append((key, i))
    print(f"{total - len(failures)}/{total} selected sets correct, max query {1000 * worst:.1f} ms")
    if failures:
        raise SystemExit(f"Unexpected selection at {failures}")


if __name__ == "__main__":
    state = load(ROOT / "data/public")
    if state.status != "complete":
        raise SystemExit("BLOCKED: both verified public passages required. Run dev.py sources.")
    measure(PublicIndex(state, LocalEmbedder()))
