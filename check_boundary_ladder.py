#!/usr/bin/env python3
"""Re-derive the boundary update inequalities (4.7) and (4.8) on the
paper's certified table (5.9).

The table is (E_2, eta_2) = (.14, .21), (E_3, eta_3) = (.12, .155),
(E_4, eta_4) = (.016, .026), (E_5, eta_5) = (.001, .001).
"""

from __future__ import annotations

from decimal import Decimal, getcontext
from fractions import Fraction

from rational_bounds import power_bounds, width, _add, _mul, _scale, _recip
from check_sequences import u_sequence, M_of, k_sequence

getcontext().prec = 60
TOL = Fraction(1, 10 ** 40)

TABLE = {
    2: (Fraction(14, 100), Fraction(21, 100)),
    3: (Fraction(12, 100), Fraction(155, 1000)),
    4: (Fraction(16, 1000), Fraction(26, 1000)),
    5: (Fraction(1, 1000), Fraction(1, 1000)),
}


def dec(fr: Fraction, digits: int = 15) -> str:
    q = Decimal(fr.numerator) / Decimal(fr.denominator)
    return format(q, ".%df" % digits)


def f(u: Fraction) -> Fraction:
    return u * u / (2 * (1 - u) * (1 - u))


def d(u: Fraction) -> Fraction:
    return u / (2 - 3 * u)


def F(q, e: Fraction, t: Fraction):
    """Interval enclosure of F(q,e,t); q may be an interval."""
    one = Fraction(1)
    qq = _mul(q, _recip(_add((one, one), _scale(q, Fraction(-1)))))
    om = (one - e, one - e)
    inner = _recip(_mul(_mul(om, om), (t, t)))
    inner = _add(inner, (Fraction(-1), Fraction(-1)))
    return _mul(qq, inner)


def _rec(rid, title, status, computed, stated, margin, note):
    return {"id": rid, "title": title, "status": status, "computed": computed,
            "stated": stated, "margin": margin, "note": note}


def run():
    checks = []
    u = u_sequence(8)
    k = k_sequence(8)
    step_rows = []
    tightest = None
    for j in (2, 3, 4):
        expo = Fraction(M_of(j) - k[j], M_of(j))
        q = power_bounds(d(u[j + 1]), expo, TOL)
        E_j, eta_j = TABLE[j]
        E_next, eta_next = TABLE[j + 1]
        bound47 = F(q, E_j, 1 - eta_j)
        slack47 = E_next - bound47[1]
        pct47 = slack47 / E_next * 100
        step_rows.append("j=%d expo=%s/%s=%s q=%s F=%s stated E=%s slack=%s (%.4f%%)" % (
            j, M_of(j) - k[j], M_of(j), dec(expo, 9), dec((q[0] + q[1]) / 2, 9),
            dec((bound47[0] + bound47[1]) / 2, 9), dec(E_next, 9),
            dec(slack47, 9), float(pct47)))
        if tightest is None or pct47 < tightest[0]:
            tightest = (pct47, "step j=%d inequality (4.7)" % j, E_next, bound47[1], slack47)

        defect = 1 - (1 - eta_j) * (1 - u[j]) * (1 - u[j + 1]) * (1 - E_next)
        bound48 = f(defect)
        slack48 = eta_next - bound48
        pct48 = slack48 / eta_next * 100
        step_rows.append("j=%d defect=%s f=%s stated eta=%s slack=%s (%.4f%%)" % (
            j, dec(defect, 9), dec(bound48, 9), dec(eta_next, 9),
            dec(slack48, 9), float(pct48)))
        if pct48 < tightest[0]:
            tightest = (pct48, "step j=%d inequality (4.8)" % j, eta_next, bound48, slack48)

    all_ok = all("slack=-" not in row for row in step_rows)
    checks.append(_rec(
        "ladder_updates", "Updates (4.7) and (4.8) at j = 2, 3, 4",
        "PASS" if all_ok else "FAIL",
        " | ".join(step_rows),
        "E: .14,.12,.016,.001; eta: .21,.155,.026,.001",
        "tightest: %s, stated %s, computed %s, slack %s" % (
            tightest[1], dec(tightest[2], 12), dec(tightest[3], 12), dec(tightest[4], 12)),
        "Slack uses the conservative upper endpoint of the computed bound."))

    exps = []
    exp_ok = True
    for j in (2, 3, 4):
        e = Fraction(M_of(j) - k[j], M_of(j))
        exps.append("j=%d %s=%s" % (j, e, dec(e, 9)))
        if j == 2 and e != Fraction(49, 120):
            exp_ok = False
        if j in (3, 4) and e != Fraction(1, 2):
            exp_ok = False
    checks.append(_rec(
        "ladder_exponents", "Exponents (M_j-k_j)/M_j are 49/120, 1/2, 1/2",
        "PASS" if exp_ok else "FAIL", "; ".join(exps), "49/120, 1/2, 1/2", "0",
        "Exact fraction comparison."))

    # Monotonicity of F by analytic partial derivatives, confirmed by a scan.
    # dF/dq = (1/(1-q)^2) * (1/((1-e)^2 t) - 1) > 0
    # dF/de = q/(1-q) * 2/((1-e)^3 t) > 0
    # dF/dt = -q/(1-q) * 1/((1-e)^2 t^2) < 0
    scan_ok = True
    for i in range(1, 20):
        q0 = Fraction(i, 20)
        e0 = Fraction(i, 25)
        t0 = Fraction(i, 20)
        base = F((q0, q0), e0, t0)[0]
        if not F((q0 + Fraction(1, 1000), q0 + Fraction(1, 1000)), e0, t0)[0] > base:
            scan_ok = False
        if not F((q0, q0), e0 + Fraction(1, 1000), t0)[0] > base:
            scan_ok = False
        if not F((q0, q0), e0, t0 + Fraction(1, 1000))[0] < base:
            scan_ok = False
    checks.append(_rec(
        "ladder_monotone", "Monotonicity of F in q, e, t",
        "PASS" if scan_ok else "FAIL",
        "dF/dq>0, dF/de>0, dF/dt<0 on (0,1)",
        "update needs F increasing in q and e, decreasing in t",
        "dense rational scan confirms analytic signs",
        "Method: exact analytic partial derivatives, confirmed by a 19-point rational scan. "
        "F decreases in t, so a lower bound on t is the correct input, which is how (4.7) uses 1-eta_j."))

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
