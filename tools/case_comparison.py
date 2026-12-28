"""Paired evaluation on calibration or a separately locked Hebrew challenge."""

import argparse
import csv
import json
import re
from collections import Counter
from functools import cache

from backend.kb.hybrid_gate import retrieve_case
from backend.kb.intent_search import retrieve_case as rules
from backend.kb.relevance import CASE_SETTINGS, retrieve
from backend.kb.resolver import resolve
from tools import retrieval_eval as ev

DATA = ev.ROOT / "evals/final.tsv"
LOCK = ev.ROOT / "evals/final-lock.json"
RESULT = ev.ROOT / "evals/final-result.json"
FILES = (
    *ev.CODE,
    "evals/unseen.tsv",
    "evals/blind-v2.tsv",
    "backend/kb/hybrid_gate.py",
    "backend/kb/intent_search.py",
    "backend/main.py",
    "tools/case_comparison.py",
    "evals/final.tsv",
    "evals/retrieval-settings.json",
    "evals/retrieval-holdout.json",
    "evals/cases.jsonl",
)


def lock():
    return {p: ev.sha256((ev.ROOT / p).read_bytes()) for p in FILES}


def challenge(index):
    rows = []
    with DATA.open(encoding="utf8") as stream:
        for case, doc, clause, question in csv.reader(stream, delimiter="\t"):
            collection = "case:" + case
            corpus = [c for c, _ in index.rows(collection)]
            targets = [
                c for c in corpus if c.doc_id == doc and c.clause == int(clause) and c.signed
            ]
            if (doc, clause) == ("-", "0"):
                relevant = []
                governing = None
            else:
                (target,) = targets
                relevant = [c.chunk_id for c in corpus if c.lineage_key == target.lineage_key]
                governing = target.chunk_id
                lead = resolve(
                    collection, [c for c in corpus if c.chunk_id in relevant], corpus
                ).leading
                if not lead or lead.governing != target:
                    raise ValueError("Target is not governing")
            rows.append(
                {
                    "collection": collection,
                    "document_query": question,
                    "governing": governing,
                    "relevant": relevant,
                    "kind": "positive" if relevant else "negative",
                }
            )
    counts = Counter((r["collection"], r["governing"]) for r in rows)
    if (
        len(rows) != 72
        or len(counts) != 10
        or any(n != (6 if target else 12) for (_, target), n in counts.items())
    ):
        raise ValueError("Unexpected challenge distribution")
    return rows


def score(index, rows, fn):
    entry = []
    kept = []
    negative = []
    leading = []
    per_case = {}
    for r in rows:
        collection = r["collection"]
        hits, selected, _ = fn(index, collection, r["document_query"])
        if len(hits) > 3 or any(h.chunk.collection != collection for h in hits):
            raise ValueError("Invalid candidate scope or depth")
        if any(s.origin == "search" and s.chunk not in [h.chunk for h in hits] for s in selected):
            raise ValueError("Unranked seed")
        corpus = [c for c, _ in index.rows(collection)]
        lead = resolve(collection, [s.chunk for s in selected], corpus).leading
        seeds = ev.ids(s.chunk for s in selected if s.origin == "search")
        if r["kind"] in ("negative", "partial"):
            negative.append(bool(seeds))
        elif r["kind"] in ("positive", "conflict"):
            relevant = set(r["relevant"])
            entry.append(bool(relevant & ev.ids(h.chunk for h in hits)))
            kept.append(bool(relevant & seeds))
            per_case.setdefault(collection, []).append(kept[-1])
            leading.append(
                bool(lead and lead.governing and lead.governing.chunk_id == r["governing"])
            )
    return {
        "entry": ev.tally(entry),
        "exit": ev.tally(kept),
        "exit_by_case": {k: ev.tally(v) for k, v in per_case.items()},
        "leading": ev.tally(leading),
        "negatives_passed": ev.tally(negative),
    }


def baseline(index, collection, q):
    return retrieve(index, collection, q, CASE_SETTINGS)


def key(collection, query):
    return collection, tuple(re.findall(r"\w+", query.casefold()))


def novel_rows(rows):
    # Use the archived dataset only for equality checks, never for scoring.
    seen = {
        key(r["collection"], r["document_query"])
        for r in map(json.loads, ev.CASES.read_text(encoding="utf8").splitlines())
    }
    for name in ("blind-v2.tsv", "unseen.tsv"):
        with (DATA.parent / name).open(encoding="utf8") as stream:
            seen.update(
                key("case:" + case, q) for case, _, _, q in csv.reader(stream, delimiter="\t")
            )
    novel = []
    for row in rows:
        identity = key(row["collection"], row["document_query"])
        if identity not in seen:
            novel.append(row)
        seen.add(identity)
    return novel


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("split", choices=["calibration", "challenge"])
    args = parser.parse_args()
    if args.split == "challenge" and (RESULT.exists() or lock() != json.loads(LOCK.read_text())):
        raise SystemExit("Changed inputs or already scored")
    index = ev.build(ev.LocalEmbedder(CASE_SETTINGS.model), CASE_SETTINGS.header)
    if args.split == "challenge":
        frozen = json.loads(ev.FROZEN.read_text())
        if (
            ev.model_files(index.embedder) != frozen["model_files"]
            or index.fingerprint != frozen["index_fingerprint"]
        ):
            raise SystemExit("Wrong model or corpus")
        rows = challenge(index)
        ev.write(RESULT, {"status": "started"}, "x")
    else:
        rows = ev.load_calibration()
    methods = {
        "baseline": cache(baseline),
        "rules": cache(rules),
        "candidate": cache(retrieve_case),
    }
    results = {name: score(index, rows, fn) for name, fn in methods.items()}
    results["lineage"] = ev.lineage(index)
    if args.split == "challenge":
        novel = novel_rows(rows)
        results["novel"] = {name: score(index, novel, fn) for name, fn in methods.items()}
        ev.write(RESULT, dict(status="complete", lock=ev.sha256(LOCK.read_bytes()), **results))
    print(json.dumps(results))


if __name__ == "__main__":
    main()
