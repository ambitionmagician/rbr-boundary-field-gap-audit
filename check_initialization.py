#!/usr/bin/env python3
"""Re-check the finite initialization block (equations 5.1, 5.3, 5.4, 5.8).

The four certified lengths are 34, 78, 142 and 240.  Every decimal printed in
the paper is read as an exact rational.  Transcendental factors are enclosed
with rational_bounds.
"""

from __future__ import annotations

from decimal import Decimal, getcontext
from fractions import Fraction

from rational_bounds import (
    exp_bounds, width, _add, _mul, _scale, _pow_int, _recip,
)

getcontext().prec = 60

ALPHA = Fraction(2021, 5000)          # .4042
A_SHIFT = Fraction(700741, 500000)    # a
U = Fraction(100139, 100000)          # 1.00139
ELL = Fraction(999, 1000)             # .999
SEED = Fraction(27, 1000)             # .027
RATIO = Fraction(437, 500)            # .874
B0 = Fraction(49, 4)
LENGTHS = (34, 78, 142, 240)
TOL = Fraction(1, 10 ** 40)


def dec(fr: Fraction, digits: int = 15) -> str:
    q = Decimal(fr.numerator) / Decimal(fr.denominator)
    return format(q, ".%df" % digits)


def mid(iv):
    return (iv[0] + iv[1]) / 2


def wd(iv):
    return "%.1e" % float(width(iv))


def epsilon_iv(m: int):
    e = exp_bounds(B0 * ALPHA, TOL)
    val = _scale(e, SEED)
    val = _scale(val, U ** m)
    val = _scale(val, RATIO ** (m - 6))
    val = _scale(val, Fraction(1) / (ELL ** 6))
    return val


def R_iv(m: int):
    e132 = exp_bounds(Fraction(132, 1000), TOL)
    lead = _scale(e132, U ** m)
    eps = epsilon_iv(m)
    return _add(_add(lead, eps), (Fraction(-1), Fraction(-1)))


def A_iv(m: int, j: int):
    r = R_iv(m)
    rp = _pow_int(r, 2 ** j)
    one_plus = _add((Fraction(1), Fraction(1)), rp)
    inv = _recip(one_plus)
    return _mul(inv, inv)


def _rec(rid, title, status, computed, stated, margin, note):
    return {"id": rid, "title": title, "status": status, "computed": computed,
            "stated": stated, "margin": margin, "note": note}


def run():
    checks = []
    rows = []
    eps_ok = True
    R_ok = True
    for m in LENGTHS:
        eps = epsilon_iv(m)
        R = R_iv(m)
        eps_ok = eps_ok and eps[1] < 1
        R_ok = R_ok and R[1] < 1
        rows.append("m=%d eps=%s(w%s) R=%s(w%s) A0=%s(w%s) A1=%s(w%s) A2=%s(w%s) A3=%s(w%s)" % (
            m, dec(mid(eps), 10), wd(eps), dec(mid(R), 10), wd(R),
            dec(mid(A_iv(m, 0)), 10), wd(A_iv(m, 0)),
            dec(mid(A_iv(m, 1)), 10), wd(A_iv(m, 1)),
            dec(mid(A_iv(m, 2)), 10), wd(A_iv(m, 2)),
            dec(mid(A_iv(m, 3)), 10), wd(A_iv(m, 3))))
    checks.append(_rec(
        "init_table", "epsilon and R at the four certified lengths",
        "PASS" if (eps_ok and R_ok) else "FAIL",
        " | ".join(rows), "epsilon(m)<1 and R(m)<1",
        "max epsilon=%s, max R=%s" % (
            dec(max(mid(epsilon_iv(m)) for m in LENGTHS), 10),
            dec(max(mid(R_iv(m)) for m in LENGTHS), 10)),
        "Enclosures are rigorous; displayed values are midpoints."))

    inc_ok = True
    for m in LENGTHS:
        for j in range(3):
            if not (A_iv(m, j + 1)[0] > A_iv(m, j)[1]):
                inc_ok = False
    checks.append(_rec(
        "init_monotone", "A_j(m) increases in j and approaches 1",
        "PASS" if inc_ok else "FAIL",
        "; ".join("m=%d 1-A3=%s" % (m, dec(1 - mid(A_iv(m, 3)), 12)) for m in LENGTHS),
        "A_j increasing in j", "strict interval separation",
        "Each A_{j+1} lower endpoint exceeds the A_j upper endpoint."))

    crit = A_iv(240, 2)
    stated = Fraction(79, 100)
    slack_lo = crit[0] - stated
    pct = slack_lo / stated * 100
    checks.append(_rec(
        "init_critical", "A_2(240) versus 1 - eta_2 = 0.79",
        "PASS" if slack_lo > 0 else "FAIL",
        "A_2(240) in [%s, %s]" % (dec(crit[0], 15), dec(crit[1], 15)),
        "0.79", "slack >= %s (%.4f%% of 0.79)" % (dec(slack_lo, 15), float(pct)),
        "Tightest initialization inequality; margin uses the rigorous lower endpoint."))

    a2_142 = A_iv(142, 2)
    a1_142 = A_iv(142, 1)
    checks.append(_rec(
        "init_142", "A_2(142) versus stated E_2 = 0.14",
        "PASS" if a2_142[0] > Fraction(14, 100) else "FAIL",
        "A_2(142) in [%s, %s]; A_1(142) in [%s, %s]" % (
            dec(a2_142[0], 12), dec(a2_142[1], 12),
            dec(a1_142[0], 12), dec(a1_142[1], 12)),
        "E_2 = 0.14; paper (5.8) uses A_1(142) > 0.7533",
        "A_2(142) - 0.14 >= %s; A_1(142) - 0.7533 >= %s" % (
            dec(a2_142[0] - Fraction(14, 100), 12),
            dec(a1_142[0] - Fraction(7533, 10000), 12)),
        "The j=2 value is far above 0.14; the value actually used in (5.6) is A_1(142), compared with 0.7533."))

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
