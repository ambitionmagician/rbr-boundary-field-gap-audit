#!/usr/bin/env python3
"""Appendix B integer certificates.

The printed tensor entries, endpoint rules and 162-dimensional contraction
matrices cannot be extracted from a PDF.  This module ships a schema, a
synthetic fixture that satisfies it, and an exact integer engine for the final
comparison E_0^opp(m) + a m < 0.4042.  The real paper is reported UNVERIFIED.
"""

from __future__ import annotations

import json
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path

getcontext().prec = 60

HERE = Path(__file__).resolve().parent
A_SHIFT = Fraction(700741, 500000)
ALPHA = Fraction(2021, 5000)
M_VALUES = (34, 78, 142, 240)


def dec(fr: Fraction, digits: int = 15) -> str:
    q = Decimal(fr.numerator) / Decimal(fr.denominator)
    return format(q, ".%df" % digits)


def _rec(rid, title, status, computed, stated, margin, note):
    return {"id": rid, "title": title, "status": status, "computed": computed,
            "stated": stated, "margin": margin, "note": note}


def _validate(obj) -> list:
    errs = []
    for key in ("virtual_labels", "tensor_entry_rule", "endpoint_weights",
                "contraction_matrices", "reported_integers"):
        if key not in obj:
            errs.append("missing " + key)
    if "reported_integers" in obj:
        ri = obj["reported_integers"]
        if len(ri.get("m_values", [])) != len(ri.get("E0_opp", [])):
            errs.append("m_values and E0_opp length mismatch")
    return errs


def _compare(E: Fraction, m: int) -> bool:
    """Exact integer test of E + a*m < alpha."""
    p, q = E.numerator, E.denominator
    return 500000 * p + 700741 * m * q < 202100 * q


def run():
    checks = []
    schema_path = HERE / "data" / "boundary_certificate_schema.json"
    fixture_path = HERE / "data" / "boundary_certificate_fixture.json"
    schema = json.loads(schema_path.read_text())
    fixture = json.loads(fixture_path.read_text())
    errs = _validate(fixture)
    rows = []
    all_ok = True
    for m, s in zip(fixture["reported_integers"]["m_values"],
                    fixture["reported_integers"]["E0_opp"]):
        E = Fraction(s)
        ok = _compare(E, m)
        all_ok = all_ok and ok
        margin = ALPHA - (E + A_SHIFT * m)
        rows.append("m=%d E=%s sum=%s margin=%s %s" % (
            m, s, dec(E + A_SHIFT * m, 12), dec(margin, 12), "OK" if ok else "FAIL"))
    checks.append(_rec(
        "appB_engine", "Exact integer engine on the synthetic fixture",
        "PASS" if (all_ok and not errs) else "FAIL",
        " | ".join(rows), "E_0^opp(m) + a m < 0.4042",
        "schema errors: %s" % (errs if errs else "none"),
        "The fixture is synthetic and is not the paper's data; it only exercises the engine."))

    checks.append(_rec(
        "appB_real", "Real Appendix B certificate",
        "UNVERIFIED",
        "not computed",
        "four integers E_0^opp(34), E_0^opp(78), E_0^opp(142), E_0^opp(240)",
        "missing",
        "Missing quantities: the virtual labels, the tensor entry rule, the endpoint weights, "
        "the two contraction matrices, and the four reported integers. This block supplies four "
        "of the initialization's inputs. No values were fabricated."))

    return checks


def main():
    for c in run():
        print("[%s] %s" % (c["status"], c["title"]))
        print("    computed: %s" % c["computed"])
        print("    stated:   %s" % c["stated"])
        print("    margin:   %s" % c["margin"])
        print("    note:     %s" % c["note"])


if __name__ == "__main__":
    main()
