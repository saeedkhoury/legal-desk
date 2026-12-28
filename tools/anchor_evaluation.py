"""One-run audit of a post-classification veto, using identical inputs."""

import csv
import json
from collections import Counter
from time import perf_counter

import numpy as np

from backend.kb import anchored, semantic
from backend.kb.bge import BGEReranker
from backend.kb.bge_files import verified_folder
from backend.kb.guarded import retrieve_guarded
from backend.kb.resolver import resolve
from tools import case_comparison as paired
from tools import retrieval_eval as ev
from tools import semantic_evaluation as prior

DIR = ev.ROOT / "evals"
DATA = DIR / "anchor-hebrew.tsv"
LOCK = DIR / "anchor-lock.json"
RESULT = DIR / "anchor-result.json"


def freeze():
    files = (
        "backend/kb/anchored.py",
        "tools/anchor_evaluation.py",
        "evals/anchor-protocol.md",
        "evals/semantic-hebrew.tsv",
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
    if digest != (DIR / "anchor-data.sha256").read_text().strip():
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
    fresh = novel(rows)
    output = {
        "status": "started",
        "lock": ev.sha256(LOCK.read_bytes()),
        "data": digest,
        "ollama": semantic.DIGEST,
    }
    ev.write(RESULT, output, "x")
    predictions = {"semantic": {}, "guarded": {}, "anchored": {}}
    ranking_ms = []
    decision_ms = []
    classifier_ms = []
    ranked = {}

    class SharedScores:
        def __init__(self, reranker):
            self.model = reranker

        def scores(self, query, passages):
            key = query, tuple(passages)
            if key not in cache:
                cache[key] = self.model.scores(query, passages)
            return cache[key]

    shared = SharedScores(model)
    for row in rows:
        c, q = row["collection"], row["document_query"]
        if (c, q) in ranked:
            continue
        cache = {}
        start = perf_counter()
        hits, initial, _ = semantic.retrieve_contextual(index, c, q, shared)
        ranking_ms.append((perf_counter() - start) * 1000)
        baseline = retrieve_guarded(index, c, q, shared)
        if baseline[0] != hits or len(cache) != 1:
            raise ValueError("Different raw rankings")
        ranked[c, q] = hits, initial
        predictions["guarded"][c, q] = baseline
    del shared, model

    def timed(*args):
        start = perf_counter()
        label = semantic.classify(*args)
        classifier_ms.append((perf_counter() - start) * 1000)
        return label

    print("Rankings completed", len(ranked), flush=True)
    for (c, q), (hits, initial) in ranked.items():
        start = perf_counter()
        predictions["semantic"][c, q] = semantic.decide(
            index, c, q, hits, initial, classifier=timed
        )
        predictions["anchored"][c, q] = anchored.check(index, c, q, predictions["semantic"][c, q])
        decision_ms.append((perf_counter() - start) * 1000)
        if len(decision_ms) % 16 == 0:
            print("Decisions completed", len(decision_ms), flush=True)
    for name, results in predictions.items():

        def run(idx, c, q, stored=results):
            return stored[c, q]

        output[name] = {
            "all": paired.score(index, rows, run),
            "fresh": paired.score(index, fresh, run),
            "by_case": {
                c: paired.score(index, [r for r in fresh if r["collection"] == c], run)
                for c in semantic.CATALOG
            },
            "false_admission_lines": [
                r["line"]
                for r in fresh
                if r["kind"] == "negative" and results[r["collection"], r["document_query"]][1]
            ],
        }
    output.update(
        status="complete",
        lineage=ev.lineage(index),
        classifier_calls=len(classifier_ms),
        timings_ms={
            name: [round(float(v), 1) for v in np.percentile(times, [50, 95, 100])]
            for name, times in (
                ("ranking", ranking_ms),
                ("decision", decision_ms),
                ("classifier", classifier_ms),
            )
            if times
        },
    )
    ev.write(RESULT, output)
    print(json.dumps(output["anchored"]["by_case"]))


if __name__ == "__main__":
    main()
