"""Run the T-12 retrieval experiment (architecture §7).

calibrate   sweep gates on calibration rows only
freeze      record the running settings and seal them with a hash
holdout     one aggregate assessment of the sealed settings, never repeated
"""

import argparse
import hashlib
import json
import platform
import time
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np

from backend.kb.index import CaseIndex, LocalEmbedder
from backend.kb.ingestion import ingest
from backend.kb.relevance import CASE_SETTINGS, Settings, retrieve
from backend.kb.resolver import resolve
from backend.kb.search import expand, search

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "evals" / "cases.jsonl"
CORPUS = ROOT / "data" / "mock" / "cases"
FROZEN = ROOT / "evals" / "retrieval-settings.json"
HOLDOUT = ROOT / "evals" / "retrieval-holdout.json"
DATASET_SHA256 = "e587579f17beeb78dbcea83d1ff89137962d969dfe612a777004e7ebd344129d"
CODE = (
    "backend/kb/index.py",
    "backend/kb/ingestion.py",
    "backend/kb/relevance.py",
    "backend/kb/resolver.py",
    "backend/kb/search.py",
    "tools/retrieval_eval.py",
)
WEIGHTS = (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _read(split, path=CASES):
    data = path.read_bytes()
    if sha256(data) != DATASET_SHA256:
        raise ValueError("Unexpected dataset hash")
    return [
        r for line in data.decode("utf8").splitlines() if (r := json.loads(line))["split"] == split
    ]


def load_calibration(path=CASES):
    """The only rows that tuning code may see."""
    return _read("calibration", path)


def build(embedder, header):
    index = CaseIndex(embedder, header=header)
    index.build(ingest(CORPUS))
    return index


def ids(chunks):
    return {c.chunk_id for c in chunks}


def tally(outcomes):
    outcomes = list(outcomes)
    return [sum(outcomes), len(outcomes)]


def lineage(index):
    """From every single clause, expansion must restore exactly its whole group."""
    outcomes = []
    for collection in ("case:A-101", "case:B-202"):
        corpus = [c for c, _ in index.rows(collection)]
        for chunk in corpus:
            group = {c for c in corpus if c.lineage_key == chunk.lineage_key}
            outcomes.append(set(expand(corpus, [chunk])) == group)
    return tally(outcomes)


def measure(index, rows, settings):
    """Aggregates only. Nothing here identifies a row."""
    entry, kept, passed, status, governing = [], [], [], [], []
    per_case = {}
    for r in rows:
        hits, selected, _ = retrieve(index, r["collection"], r["document_query"], settings)
        corpus = [c for c, _ in index.rows(r["collection"])]
        resolution = resolve(r["collection"], [s.chunk for s in selected], corpus)
        status.append(resolution.status == r["expected_status"])
        seeds = ids(h.chunk for h in hits if settings.passes(h))
        if r["kind"] in ("negative", "partial"):
            passed.append(bool(seeds))
        elif r["kind"] in ("positive", "conflict"):
            relevant = set(r["relevant"])
            entry.append(bool(relevant & ids(h.chunk for h in hits)))
            kept.append(bool(relevant & seeds))
            per_case.setdefault(r["collection"], []).append(kept[-1])
            lead = resolution.leading
            governing.append(
                bool(lead and lead.governing and lead.governing.chunk_id == r["governing"])
            )
    return {
        "entry": tally(entry),
        "exit": tally(kept),
        "exit_by_case": {c: tally(v) for c, v in sorted(per_case.items())},
        "negatives_passed": tally(passed),
        "leading_topic_governs": tally(governing),
        "expected_status": tally(status),
    }


def latency(embedder, rows):
    embedder.encode(["חימום"])
    times = []
    for r in rows:
        start = time.perf_counter()
        embedder.encode([r["document_query"]])
        times.append((time.perf_counter() - start) * 1000)
    return {
        "median_ms": round(float(np.median(times)), 1),
        "p95_ms": round(float(np.percentile(times, 95)), 1),
        "max_ms": round(max(times), 1),
    }


def sweep(index, rows, base):
    """Place each threshold midway between the best negative and the weakest answer above it."""
    found = [
        (r, search(index, r["collection"], r["document_query"], k=base.k, mode=base.mode))
        for r in rows
    ]
    results = []
    # In lexical mode the meaning score is zero, so the weight changes nothing.
    for weight in (1.0,) if base.mode == "lexical" else WEIGHTS:
        negative, answers = [], []
        for r, hits in found:
            scored = [(h.dense + weight * h.lexical, h.chunk.chunk_id) for h in hits]
            if r["kind"] in ("negative", "partial"):
                negative += [s for s, _ in scored]
            elif r["kind"] in ("positive", "conflict"):
                answers.append(max((s for s, c in scored if c in r["relevant"]), default=-np.inf))
        top = max(negative)
        above = [s for s in answers if s > top]
        margin = min(above) - top if above else 0.0
        gate = replace(base, lexical_weight=weight, threshold=round(float(top + margin / 2), 4))
        results.append((len(above), float(margin), gate))
    return results


def wording_floor(index, rows, gate):
    """Half the wording overlap of the weakest answer the gate keeps."""
    kept = []
    for r in rows:
        if r["kind"] in ("positive", "conflict"):
            hits = search(index, r["collection"], r["document_query"], k=gate.k, mode=gate.mode)
            passing = [
                h.lexical for h in hits if h.chunk.chunk_id in r["relevant"] and gate.passes(h)
            ]
            kept += [max(passing)] if passing else []
    return round(min(kept) / 2, 4)


def ceiling(index, rows, mode, k=3):
    """Answers no gate can keep without a negative if it rises with both scores."""
    negative, answers = [], []
    for r in rows:
        hits = search(index, r["collection"], r["document_query"], k=k, mode=mode)
        if r["kind"] in ("negative", "partial"):
            negative += [(h.dense, h.lexical) for h in hits]
        elif r["kind"] in ("positive", "conflict"):
            answers.append(
                [(h.dense, h.lexical) for h in hits if h.chunk.chunk_id in r["relevant"]]
            )
    return tally(
        any(not any(n[0] >= a[0] and n[1] >= a[1] for n in negative) for a in options)
        for options in answers
    )


def calibrate(model):
    rows = load_calibration()
    embedder = LocalEmbedder(model)
    print(json.dumps({"model": model, "embedding": latency(embedder, rows)}))
    for header in (False, True):
        index = build(embedder, header)
        for mode in ("dense", "hybrid", "lexical"):
            base = Settings(model, header, mode, 3, 0.0, 0.0, 0.0)
            count, margin, gate = max(sweep(index, rows, base), key=lambda x: x[:2])
            result = measure(index, rows, gate)
            assert result["exit"][0] == count and result["negatives_passed"][0] == 0
            line = {
                "header": header,
                "mode": mode,
                "entry": result["entry"],
                "exit": result["exit"],
                "leading": result["leading_topic_governs"],
                "status": result["expected_status"],
                "weight": gate.lexical_weight,
                "threshold": gate.threshold,
                "margin": round(margin, 4),
            }
            if mode != "lexical":
                line["ceiling"] = ceiling(index, rows, mode)
                line["floor"] = wording_floor(index, rows, gate)
            print(json.dumps(line))


def seal(record):
    body = {k: v for k, v in record.items() if k != "freeze_sha256"}
    return sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode())


def model_files(embedder):
    folder = Path(embedder.model.model._model_dir)
    return {
        p.relative_to(folder).as_posix(): sha256(p.read_bytes())
        for p in sorted(folder.rglob("*"))
        if p.is_file() and p.suffix in (".onnx", ".json")
    }


def write(path, record, mode="w"):
    with path.open(mode, encoding="utf8", newline="\n") as stream:
        stream.write(json.dumps(record, ensure_ascii=False, indent=2) + "\n")


def freeze():
    if HOLDOUT.exists():
        raise SystemExit("The holdout already ran. Settings cannot be frozen again.")
    rows = load_calibration()
    embedder = LocalEmbedder(CASE_SETTINGS.model)
    index = build(embedder, CASE_SETTINGS.header)
    record = {
        "settings": asdict(CASE_SETTINGS),
        "dataset_sha256": DATASET_SHA256,
        "index_fingerprint": index.fingerprint,
        "model_files": model_files(embedder),
        "code_sha256": {name: sha256((ROOT / name).read_bytes()) for name in CODE},
        "calibration": measure(index, rows, CASE_SETTINGS),
        "lineage": lineage(index),
    }
    record["freeze_sha256"] = seal(record)
    write(FROZEN, record)
    print(record["freeze_sha256"])


def run_holdout():
    if HOLDOUT.exists():
        raise SystemExit("The holdout already ran. It cannot be repeated.")
    frozen = json.loads(FROZEN.read_text(encoding="utf8"))
    if (
        frozen["freeze_sha256"] != seal(frozen)
        or frozen["settings"] != asdict(CASE_SETTINGS)
        or frozen["dataset_sha256"] != DATASET_SHA256
        or frozen["code_sha256"] != {n: sha256((ROOT / n).read_bytes()) for n in CODE}
    ):
        raise SystemExit("Frozen settings, data or code changed.")
    embedder = LocalEmbedder(CASE_SETTINGS.model)
    index = build(embedder, CASE_SETTINGS.header)
    if frozen["model_files"] != model_files(embedder) or (
        frozen["index_fingerprint"] != index.fingerprint
    ):
        raise SystemExit("Frozen model or index changed.")
    # Claim the single run before reading any holdout row, so a crash cannot allow a second look.
    result = {"freeze_sha256": frozen["freeze_sha256"], "status": "started"}
    write(HOLDOUT, result, "x")
    rows = _read("holdout")
    result |= {
        "status": "complete",
        "machine": f"{platform.system()} {platform.machine()}, Python {platform.python_version()}",
        "rows": len(rows),
        "metrics": measure(index, rows, CASE_SETTINGS),
        "lineage": lineage(index),
        "embedding": latency(embedder, rows),
    }
    write(HOLDOUT, result)
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["calibrate", "freeze", "holdout"])
    parser.add_argument("--model", default=CASE_SETTINGS.model)
    args = parser.parse_args()
    if args.command == "calibrate":
        calibrate(args.model)
    elif args.command == "freeze":
        freeze()
    else:
        run_holdout()


if __name__ == "__main__":
    main()
