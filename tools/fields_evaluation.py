"""One-run audit of field routing, using identical inputs."""

import csv
import json
from collections import Counter
from functools import cache

from backend.kb import semantic
from backend.kb.bge import BGEReranker
from backend.kb.bge_files import verified_folder
from backend.kb.fields import retrieve_fields
from backend.kb.guarded import retrieve_guarded
from backend.kb.resolver import resolve
from tools import anchor_evaluation as prior
from tools import case_comparison as paired
from tools import retrieval_eval as ev

DIR = ev.ROOT / "evals"
DATA = DIR / "fields-hebrew.tsv"
LOCK = DIR / "fields-lock.json"
RESULT = DIR / "fields-result.json"


def freeze():
    files = (
        "backend/kb/fields.py",
        "tools/fields_evaluation.py",
        "evals/fields-protocol.md",
        "evals/anchor-hebrew.tsv",
    )
    return {**prior.freeze(), **{p: ev.sha256((ev.ROOT / p).read_bytes()) for p in files}}


def load(index):
    rows = []
    counts = Counter()
    with DATA.open(encoding="utf8") as stream:
        for n, (case, doc, num, q) in enumerate(csv.reader(stream, delimiter="\t"), 1):
            collection = "case:" + case
            corpus = [c for c, _ in index.rows(collection)]
            if not any("א" <= ch <= "ת" for ch in q):
                raise ValueError("Missing Hebrew")
            relevant = []
            target = None
            if (doc, num) != ("-", "0"):
                (target,) = [
                    c for c in corpus if c.doc_id == doc and c.clause == int(num) and c.signed
                ]
                group = [c for c in corpus if c.lineage_key == target.lineage_key]
                if resolve(collection, group, corpus).leading.governing != target:
                    raise ValueError("Invalid label")
                relevant = [c.chunk_id for c in group]
            counts[case, doc, num] += 1
            rows.append(
                {
                    "line": n,
                    "collection": collection,
                    "document_query": q,
                    "relevant": relevant,
                    "governing": target.chunk_id if target else None,
                    "kind": "positive" if target else "negative",
                }
            )
    if (
        len(rows) != 128
        or len(counts) != 10
        or any(n != (24 if d == "-" else 10) for (_, d, _), n in counts.items())
    ):
        raise ValueError("Unexpected sample distribution")
    return rows


def novel(rows):
    with prior.DATA.open(encoding="utf8") as stream:
        seen = {paired.key("case:" + c, q) for c, _, _, q in csv.reader(stream, delimiter="\t")}
    unique = [
        r for r in prior.novel(rows) if paired.key(r["collection"], r["document_query"]) not in seen
    ]
    counts = Counter((r["collection"], r["kind"]) for r in unique)
    for c in semantic.CATALOG:
        if counts[c, "positive"] < 30 or counts[c, "negative"] < 18:
            raise ValueError("Insufficient novel wording")
    return unique


def main():
    if RESULT.exists() or freeze() != json.loads(LOCK.read_text()):
        raise SystemExit("Already run or changed implementation")
    digest = ev.sha256(DATA.read_bytes())
    if digest != (DIR / "fields-data.sha256").read_text().strip():
        raise SystemExit("Changed data")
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
    cases = set(semantic.CATALOG)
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
    for name, fn in (("guarded", retrieve_guarded), ("fields", retrieve_fields)):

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
