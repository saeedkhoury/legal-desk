"""One-time test of corpus annotations on a separate, subsequently authored sample."""

import csv
import json
from collections import Counter
from functools import cache
from time import perf_counter

import numpy as np

from backend.kb.bge import BGEReranker
from backend.kb.bge_files import verified_folder
from backend.kb.contextual import retrieve_contextual
from backend.kb.rerank import retrieve_reranked
from backend.kb.resolver import resolve
from tools import bge_evaluation as first
from tools import case_comparison as paired
from tools import retrieval_eval as ev

DATA = first.DIR / "context-hebrew.tsv"
LOCK = first.DIR / "context-lock.json"
RESULT = first.DIR / "context-result.json"


def freeze():
    files = (
        "tools/context_evaluation.py",
        "backend/kb/contextual.py",
        "backend/kb/scope.json",
        "evals/context-protocol.md",
        "evals/bge-hebrew.tsv",
    )
    return {**first.freeze(), **{p: ev.sha256((ev.ROOT / p).read_bytes()) for p in files}}


def load(index):
    rows = []
    counts = Counter()
    with DATA.open(encoding="utf8") as stream:
        for case, doc, num, query in csv.reader(stream, delimiter="\t"):
            collection = "case:" + case
            corpus = [c for c, _ in index.rows(collection)]
            if not any("א" <= char <= "ת" for char in query):
                raise ValueError("Missing Hebrew query")
            group = []
            target = None
            if (doc, num) != ("-", "0"):
                (target,) = [
                    c for c in corpus if c.signed and c.doc_id == doc and c.clause == int(num)
                ]
                group = [c for c in corpus if c.lineage_key == target.lineage_key]
                if resolve(collection, group, corpus).leading.governing != target:
                    raise ValueError("Incorrect governing passage")
            counts[case, doc, num] += 1
            rows.append(
                {
                    "collection": collection,
                    "document_query": query,
                    "kind": "positive" if target else "negative",
                    "governing": target.chunk_id if target else None,
                    "relevant": [c.chunk_id for c in group],
                }
            )
    if (
        len(counts) != 10
        or len(rows) != 96
        or any(n != (16 if doc == "-" else 8) for (_, doc, _), n in counts.items())
    ):
        raise ValueError("Unexpected sample")
    return rows


def novel(rows):
    with first.DATA.open(encoding="utf8") as stream:
        prior = {paired.key("case:" + c, q) for c, _, _, q in csv.reader(stream, delimiter="\t")}
    return [
        r
        for r in first.novel(rows)
        if paired.key(r["collection"], r["document_query"]) not in prior
    ]


def main():
    if RESULT.exists() or freeze() != json.loads(LOCK.read_text()):
        raise SystemExit("Already run or changed implementation")
    digest = ev.sha256(DATA.read_bytes())
    if digest != (first.DIR / "context-data.sha256").read_text().strip():
        raise SystemExit("Changed sample")
    index = ev.build(ev.LocalEmbedder(ev.CASE_SETTINGS.model), False)
    frozen = json.loads(ev.FROZEN.read_text())
    if (
        index.fingerprint != frozen["index_fingerprint"]
        or ev.model_files(index.embedder) != frozen["model_files"]
    ):
        raise SystemExit("Changed encoder or index")
    model = BGEReranker(verified_folder())
    rows = load(index)
    unique = novel(rows)
    results = {"status": "started", "lock": ev.sha256(LOCK.read_bytes()), "data": digest}
    ev.write(RESULT, results, "x")
    for name, fn in (
        ("default", paired.baseline),
        ("bge", retrieve_reranked),
        ("context", retrieve_contextual),
    ):
        times = []

        @cache
        def run(idx, collection, q, method=fn, elapsed=times):
            start = perf_counter()
            result = (
                method(idx, collection, q)
                if method is paired.baseline
                else method(idx, collection, q, model)
            )
            elapsed.append((perf_counter() - start) * 1000)
            return result

        results[name] = {
            "all": paired.score(index, rows, run),
            "fresh": paired.score(index, unique, run),
            "retrieval_ms": [round(float(v), 1) for v in np.percentile(times, [50, 95, 100])],
        }
    results.update(status="complete", lineage=ev.lineage(index))
    ev.write(RESULT, results)
    print(json.dumps(results))


if __name__ == "__main__":
    main()
