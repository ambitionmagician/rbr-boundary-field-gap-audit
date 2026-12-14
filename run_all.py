#!/usr/bin/env python3
"""Run every audit check, catch failures per block, and write the reports.

Outputs:
    run_report.json
    run_report.txt
"""

from __future__ import annotations

import json
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import rational_bounds
import check_sequences
import check_initialization
import check_boundary_ladder
import check_concentration
import check_appendix_a
import check_appendix_b
import latex_lemma_graph

HERE = Path(__file__).resolve().parent
STATUSES = ("PASS", "FAIL", "UNVERIFIED", "CONVENTION_DEPENDENT", "ERROR")


def _rational_check():
    ok = rational_bounds._self_test()
    return [{
        "id": "rational_selftest",
        "title": "Rational enclosure self-test",
        "status": "PASS" if ok else "FAIL",
        "computed": "exp and log enclosures bracket 70-digit references; log(exp(x)) brackets x",
        "stated": "12 exp points, 12 log points, 6 round trips",
        "margin": "width at most 1e-30",
        "note": "Exact rational arithmetic with explicit Taylor remainder bounds.",
    }]


BLOCKS = [
    ("rational", _rational_check),
    ("sequences", check_sequences.run),
    ("initialization", check_initialization.run),
    ("boundary_ladder", check_boundary_ladder.run),
    ("concentration", check_concentration.run),
    ("appendix_a", check_appendix_a.run),
    ("appendix_b", check_appendix_b.run),
    ("parser", latex_lemma_graph.run_checks),
]


def main():
    checks = []
    for name, fn in BLOCKS:
        try:
            checks.extend(fn())
        except Exception:
            checks.append({
                "id": name + "_error",
                "title": "Block %s raised an exception" % name,
                "status": "ERROR",
                "computed": traceback.format_exc().strip().splitlines()[-1],
                "stated": "block should complete",
                "margin": "n/a",
                "note": "The remaining blocks still ran.",
            })
    counts = {s: sum(1 for c in checks if c["status"] == s) for s in STATUSES}
    counts["total"] = len(checks)
    stamp = datetime.now(timezone.utc).isoformat()
    report = {"summary": dict(counts, timestamp=stamp), "checks": checks}
    (HERE / "run_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    lines = []
    lines.append("Boundary-field gap arithmetic audit")
    lines.append("Source: A boundary-field gap for the spin-one Heisenberg chain (OpenAI, 24 September 2026)")
    lines.append("Run (UTC): %s" % stamp)
    lines.append("Status counts: " + ", ".join("%s=%d" % (s, counts[s]) for s in STATUSES))
    lines.append("")
    for c in checks:
        lines.append("[%s] %s  (%s)" % (c["status"], c["title"], c["id"]))
        lines.append("  computed: %s" % c["computed"])
        lines.append("  stated:   %s" % c["stated"])
        lines.append("  margin:   %s" % c["margin"])
        lines.append("  note:     %s" % c["note"])
        lines.append("")
    (HERE / "run_report.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
