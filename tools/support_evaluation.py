"""One paired test of clause support, reporting each case independently."""

import csv
import json
from collections import Counter
from functools import cache

from backend.kb.bge import BGEReranker
from backend.kb.bge_files import verified_folder
from backend.kb.guarded import retrieve_guarded
from backend.kb.resolver import resolve
from backend.kb.verified import retrieve_verified
from tools import bge_evaluation as first
from tools import case_comparison as paired
from tools import guard_evaluation as previous
from tools import retrieval_eval as ev

DATA = first.DIR / "support-hebrew.tsv"
LOCK = first.DIR / "support-lock.json"
RESULT = first.DIR / "support-result.json"


def freeze():
    files = (
        "tools/support_evaluation.py",
        "backend/kb/verified.py",
        "backend/kb/facets.py",
        "evals/support-protocol.md",
        "evals/guard-hebrew.tsv",
        *[str(p.relative_to(ev.ROOT)) for p in (ev.ROOT / "data/mock/cases").glob("*/*.md")],
    )
    return {**previous.freeze(), **{p: ev.sha256((ev.ROOT / p).read_bytes()) for p in files}}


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
        or len(rows) != 128
        or any(n != (24 if doc == "-" else 10) for (_, doc, _), n in counts.items())
    ):
        raise ValueError("Unexpected sample")
    return rows


def novel(rows):
    with previous.DATA.open(encoding="utf8") as stream:
        prior = {paired.key("case:" + c, q) for c, _, _, q in csv.reader(stream, delimiter="\t")}
    return [
        r
        for r in previous.novel(rows)
        if paired.key(r["collection"], r["document_query"]) not in prior
    ]


def main():
    if RESULT.exists() or freeze() != json.loads(LOCK.read_text()):
        raise SystemExit("Already run or changed implementation")
    digest = ev.sha256(DATA.read_bytes())
    if digest != (first.DIR / "support-data.sha256").read_text().strip():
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
    cases = {r["collection"] for r in unique}
    counts = Counter((r["collection"], r["kind"]) for r in unique)
    if len(cases) != 2 or any(
        counts[c, "positive"] < 30 or counts[c, "negative"] < 18 for c in cases
    ):
        raise SystemExit("Insufficient fresh questions")
    results = {"status": "started", "lock": ev.sha256(LOCK.read_bytes()), "data": digest}
    ev.write(RESULT, results, "x")

    class SharedModel:
        @staticmethod
        @cache
        def predict(query, passages):
            return model.scores(query, list(passages))

        def scores(self, query, passages):
            return self.predict(query, tuple(passages))

    shared = SharedModel()
    for name, fn in (("guarded", retrieve_guarded), ("verified", retrieve_verified)):

        @cache
        def run(idx, collection, q, method=fn):
            return method(idx, collection, q, shared)

        results[name] = {
            "all": paired.score(index, rows, run),
            "fresh": paired.score(index, unique, run),
            "by_case": {
                c: paired.score(index, [r for r in unique if r["collection"] == c], run)
                for c in sorted(cases)
            },
            "false_admission_lines": [
                n
                for n, r in enumerate(rows, 1)
                if r in unique
                and r["kind"] == "negative"
                and run(index, r["collection"], r["document_query"])[1]
            ],
        }
    results.update(status="complete", lineage=ev.lineage(index))
    ev.write(RESULT, results)
    print(json.dumps(results))


if __name__ == "__main__":
    main()
