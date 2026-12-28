"""One paired evaluation. Calibration never opens the new questions."""

import argparse
import csv
import json
from collections import Counter
from functools import cache
from time import perf_counter

import numpy as np

from backend.kb.bge import BGEReranker
from backend.kb.bge_files import verified_folder
from backend.kb.rerank import retrieve_reranked
from backend.kb.resolver import resolve
from tools import case_comparison as paired
from tools import retrieval_eval as ev

DIR = ev.ROOT / "evals"
DATA = DIR / "bge-hebrew.tsv"
RESULT = DIR / "bge-result.json"
LOCK = DIR / "bge-lock.json"
FILES = (
    *paired.FILES,
    "backend/kb/bge.py",
    "backend/kb/bge_files.py",
    "backend/kb/rerank.py",
    "tools/bge_evaluation.py",
    "evals/bge-protocol.md",
    "uv.lock",
)


def freeze():
    return {p: ev.sha256((ev.ROOT / p).read_bytes()) for p in FILES}


def load(index):
    rows = []
    counts = Counter()
    with DATA.open(encoding="utf8") as stream:
        for case, doc, n, q in csv.reader(stream, delimiter="\t"):
            if not q.strip() or not any("א" <= c <= "ת" for c in q):
                raise ValueError("Expected Hebrew question")
            collection = "case:" + case
            corpus = [c for c, _ in index.rows(collection)]
            counts[case, doc, n] += 1
            governing = None
            relevant = []
            if (doc, n) != ("-", "0"):
                (target,) = [
                    c for c in corpus if c.doc_id == doc and c.clause == int(n) and c.signed
                ]
                group = [c for c in corpus if c.lineage_key == target.lineage_key]
                if resolve(collection, group, corpus).leading.governing != target:
                    raise ValueError("Wrong governing passage")
                governing = target.chunk_id
                relevant = [c.chunk_id for c in group]
            rows.append(
                {
                    "collection": collection,
                    "document_query": q,
                    "kind": "positive" if relevant else "negative",
                    "governing": governing,
                    "relevant": relevant,
                }
            )
    if (
        len(counts) != 10
        or len(rows) != 96
        or any(k != (16 if doc == "-" else 8) for (_, doc, _), k in counts.items())
    ):
        raise ValueError("Invalid distribution")
    return rows


def novel(rows):
    with paired.DATA.open(encoding="utf8") as stream:
        last = {
            paired.key("case:" + case, q) for case, _, _, q in csv.reader(stream, delimiter="\t")
        }
    return [
        r
        for r in paired.novel_rows(rows)
        if paired.key(r["collection"], r["document_query"]) not in last
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["calibration", "challenge"])
    args = parser.parse_args()
    fresh = args.mode == "challenge"
    if fresh and (RESULT.exists() or freeze() != json.loads(LOCK.read_text())):
        raise SystemExit("Already run or inputs changed")
    index = ev.build(ev.LocalEmbedder(ev.CASE_SETTINGS.model), False)
    original = json.loads(ev.FROZEN.read_text())
    if (
        index.fingerprint != original["index_fingerprint"]
        or ev.model_files(index.embedder) != original["model_files"]
    ):
        raise SystemExit("Unexpected model or index")
    model = BGEReranker(verified_folder())
    timings = []

    @cache
    def candidate(idx, collection, q):
        start = perf_counter()
        output = retrieve_reranked(idx, collection, q, model)
        timings.append((perf_counter() - start) * 1000)
        return output

    methods = {"baseline": cache(paired.baseline), "reranked": candidate}
    if fresh:
        digest = ev.sha256(DATA.read_bytes())
        if digest != (DIR / "bge-data.sha256").read_text().strip():
            raise SystemExit("Question set changed")
        rows = load(index)
        unique = novel(rows)
        ev.write(RESULT, {"status": "started", "data": digest}, "x")
    else:
        rows = ev.load_calibration()
    report = {name: paired.score(index, rows, fn) for name, fn in methods.items()}
    report["lineage"] = ev.lineage(index)
    report["retrieval_ms"] = [round(float(v), 1) for v in np.percentile(timings, [50, 95, 100])]
    if fresh:
        report["fresh"] = {name: paired.score(index, unique, fn) for name, fn in methods.items()}
        report.update(status="complete", data=digest, lock=ev.sha256(LOCK.read_bytes()))
        ev.write(RESULT, report)
    print(json.dumps(report))


if __name__ == "__main__":
    main()
