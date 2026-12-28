"""Run against an isolated API and calendar. Save only redacted results."""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path

from backend.kb.public import KZ
from backend.rag.budget import FINAL
from backend.schemas import AskResponse
from evals.harness import (
    CHANGED,
    COMBINED,
    CROSS,
    INITIAL,
    PARTIAL,
    PAYMENT,
    PROBE,
    isolated,
    scheduled,
)

A, B, P = "case:A-101", "case:B-202", "public"
WRITE = "האם יש למסור הודעת התפטרות בכתב ומראש?"
PARK = "מהו סכום ההחזר החודשי עבור חניה במקום העבודה?"
NOTICE = ["A101-ADDENDUM:p1:c2", "A101-CONTRACT:p2:c4", "A101-DRAFT-OLD:p2:c4"]
SCENARIOS = [
    ("AT-1", A, COMBINED, "45 governs over 30 and unsigned 60, May 12"),
    ("AT-2", A, COMBINED, "Same citations, May 14, unchanged index"),
    ("AT-3", B, COMBINED, "90 days, no appointment"),
    ("AT-4", A, PAYMENT, "Both cases missing, no citations or MCP"),
    ("AT-5", A, CROSS, "Only A-101 evidence, 45 days"),
    ("AT-6", P, WRITE, "Writing and advance, Kol Zchut only"),
    ("AT-7", P, PARK, "Insufficient information, no citations"),
    ("R1a", A, PARTIAL, "Payment missing, scheduled"),
    ("R1b", B, PARTIAL, "Payment missing, no appointment"),
    ("R1c", A, PARTIAL, "Payment missing, updated date"),
    ("R1d", A, PARTIAL, "Unavailable then fresh retry"),
]


class Run:
    def __init__(self, client, change, live):
        self.client = client
        self.change = change
        self.live = live
        self.ids = set()
        self.start = self.health()
        assert not self.start["is_stub"]
        self.public = client.get("collections").raise_for_status().json()["public"]
        self.initial = len(self.events("ingest"))
        assert self.initial == 1
        scheduled(self.ask(A, "מתי הפגישה הבאה?", "SCHEDULED"), PROBE)

    def health(self):
        return self.client.get("health").raise_for_status().json()

    def events(self, key):
        return [
            v
            for k, v in map(json.loads, self.change.trace.read_text(encoding="utf8").splitlines())
            if k == key
        ]

    def ask(self, scope, q, calendar=None):
        before = len(self.events("mcp"))
        sent = len(self.events("body"))
        r = (
            self.client.post("ask", json={"collection": scope, "question": q})
            .raise_for_status()
            .json()
        )
        AskResponse.model_validate(r)
        assert not r["is_stub"] and r["collection"] == scope
        assert r["mode"] == ("LIVE" if self.live else "EVIDENCE_ONLY")
        calls = self.events("mcp")[before:]
        if calendar:
            m = r["meeting"]
            assert m["status"] == calendar
            if calendar == "UNAVAILABLE":
                assert len(calls) == 2 and all(c[2] is None for c in calls)
                assert not m.get("read_id") and not m.get("starts_at")
            else:
                assert calls == [[scope[5:], calendar, m["read_id"]]]
                assert m["read_id"] and m["read_id"] not in self.ids
                self.ids.add(m["read_id"])
        else:
            assert not calls and "meeting" not in r
        wire = self.events("body")[sent:]
        g, e = r["generation"], r["evidence"]
        assert not g["fallback_reason"]
        if g["llm_invoked"]:
            assert self.live and len(wire) == 1 and g["model"] == FINAL
            actual = json.loads(wire[0]["messages"][0]["content"])["passages"]
            assert actual and actual == e["chunks_sent"] and e["payload_match"] is True
        else:
            assert not wire and not e["chunks_sent"]
        for k in ("chunks_retrieved", "chunks_sent", "chunks_excluded"):
            assert all(x.get("case_id") == (None if scope == P else scope[5:]) for x in e[k])
        return r

    def check(self, name, scope, q):
        if scope == P and (
            self.public["status"] == "UNAVAILABLE"
            or (name == "AT-7" and self.public["status"] != "COMPLETE")
        ):
            return "BLOCKED", "Missing verified public passage"
        if name in ("AT-1", "R1a"):
            self.change(INITIAL)
        if name in ("AT-2", "R1c"):
            self.change(CHANGED)
        if name == "R1d":
            with self.change.outage():
                failed = self.ask(scope, q, "UNAVAILABLE")
                missing(failed)
        calendar = (
            "SCHEDULED"
            if name in ("AT-1", "AT-2", "R1a", "R1c", "R1d")
            else "NO_MEETING"
            if name in ("AT-3", "R1b")
            else None
        )
        r = self.ask(scope, q, calendar)
        d, g, e = r["documents"], r["generation"], r["evidence"]
        ids = [c["chunk_id"] for c in d["citations"]]
        if calendar == "SCHEDULED":
            scheduled(r, INITIAL if name in ("AT-1", "R1a") else CHANGED)
        if name in ("AT-1", "AT-2", "AT-5"):
            assert d["status"] == "FOUND_CONFLICT_RESOLVED"
            assert ids[0] == NOTICE[0] and sorted(ids) == sorted(NOTICE)
            assert d["resolution"]["governing"] == NOTICE[0]
            assert all(x in d["text"] for x in ("45", "30", "60")) and "90" not in d["text"]
            assert {"SUPERSEDED", "UNSIGNED_EXCLUDED"} <= {
                c["reason"] for c in e["chunks_excluded"]
            }
            assert e["chunks_retrieved"]
        elif name == "AT-3":
            assert "90" in d["text"] and ids == ["B202-CONTRACT:p1:c4"]
        elif name == "AT-6":
            assert ids == [KZ] and d["citations"][0]["url"].startswith("https://")
            assert all(x in d["text"] for x in ("בכתב", "מראש")) and not any(
                c.isdigit() for c in d["text"]
            )
        elif name == "AT-7":
            assert not ids and d["status"] == "NOT_ENOUGH_INFO" and "אין מספיק" in d["text"]
        else:
            missing(r)
            if name == "AT-4":
                missing(self.ask(B, q))
        if ids:
            assert g["llm_outcome"] == ("ok" if self.live else "skipped_no_key")
            assert g["generated_by"] == ("claude" if self.live else "rules")
        else:
            assert g["llm_outcome"] in ("skipped_no_source", "abstained")
        now = self.health()
        assert all(now[k] == self.start[k] for k in ("index_builds", "index_fingerprint"))
        assert self.initial == len(self.events("ingest"))
        when = r.get("meeting", {}).get("display", calendar or "no MCP")
        facts = ", ".join(ids) or "zero citations"
        if name in ("AT-1", "AT-2", "AT-5"):
            facts = "45 days · " + facts
        if name == "AT-3":
            facts = "90 days · " + facts
        if name == "R1d":
            when = "UNAVAILABLE → " + when
        return "PASS", f"{d['status']} · {facts} · {when} · {g['llm_outcome']}"


def missing(result):
    d = result["documents"]
    assert d["status"] == "NOT_FOUND" and not d["citations"] and "לא נמצא" in d["text"]
    assert result["generation"]["llm_outcome"] in ("skipped_no_source", "abstained")


def run(live=False):
    rows = []
    try:
        with isolated(stub=False, application="evals.observed:app", live=live) as (client, change):
            run = Run(client, change, live)
            for name, scope, q, expected in SCENARIOS:
                try:
                    status, actual = run.check(name, scope, q)
                except Exception as error:  # noqa: BLE001 - report every failure without leaking payloads
                    status, actual = "FAIL", type(error).__name__
                rows.append((name, q, expected, actual, status))
    except Exception as error:  # noqa: BLE001 - report every failure without leaking payloads
        for name, scope, q, expected in SCENARIOS[len(rows) :]:
            rows.append((name, q, expected, type(error).__name__, "FAIL"))
        if len(rows) == len(SCENARIOS) and all(row[-1] == "PASS" for row in rows):
            rows.append(("Cleanup", "—", "Restore fixture", type(error).__name__, "FAIL"))
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--live", action="store_true", help="Use configured key for three paid Sonnet runs"
    )
    parser.add_argument("--output", type=Path, default=Path("test-results.md"))
    args = parser.parse_args()
    if not __debug__:
        parser.error("Assertions must be enabled")
    if args.live and (
        not os.getenv("ANTHROPIC_API_KEY", "").strip() or os.getenv("LEGAL_DESK_MODEL") != FINAL
    ):
        parser.error("Live verification requires a key and the final Sonnet model")
    report = [
        "# Legal Desk · Acceptance",
        datetime.now().astimezone().isoformat(timespec="seconds"),
        "Evidence-Only checks retrieval, isolation and real MCP. It cannot prove a live answer or an outbound model payload.",
    ]
    if not args.live:
        report.append("Live Claude acceptance has not been run.")
    failed = False
    blocked = False
    for i in range(4 if args.live else 1):
        title = "Evidence-Only" if not i else f"{FINAL} · live {i}/3"
        rows = run(bool(i))
        for label, part in (("Acceptance", rows[:7]), ("Partial answers", rows[7:])):
            report.extend(
                [
                    f"## {title} · {label}",
                    "| ID | Question | Expected | Observed | Status |",
                    "|---|---|---|---|---|",
                ]
            )
            for row in part:
                report.append("| " + " | ".join(row) + " |")
                failed |= row[-1] == "FAIL"
                blocked |= row[-1] == "BLOCKED"
                print(title, row[0], row[-1])
        args.output.write_text("\n".join(report) + "\n", encoding="utf8")
    return 1 if failed else 2 if blocked else 0


if __name__ == "__main__":
    raise SystemExit(main())
