#!/usr/bin/env python3
"""Arithmetic of Lemma 3.1 and a Monte Carlo check of the squaring defect.

The algebra is exact.  The simulator is a finite diagnostic: it can fail to
contradict the lemma but cannot establish it.
"""

from __future__ import annotations

from decimal import Decimal, getcontext
from fractions import Fraction

import numpy as np

getcontext().prec = 60
TRIALS = 200000
SEED = 20260924
U_VALUES = (0.01, 0.052, 0.1, 0.2, 0.4)
LENGTHS = (2, 3, 5, 20)


def dec(fr: Fraction, digits: int = 15) -> str:
    q = Decimal(fr.numerator) / Decimal(fr.denominator)
    return format(q, ".%df" % digits)


def f(u):
    return u * u / (2 * (1 - u) * (1 - u))


def d(u):
    return u / (2 - 3 * u)


def _rec(rid, title, status, computed, stated, margin, note):
    return {"id": rid, "title": title, "status": status, "computed": computed,
            "stated": stated, "margin": margin, "note": note}


def _draw_pure(rng, n, u):
    """Probability vectors with sum of squares at least 1-u (purity >= 1-u)."""
    r = rng.uniform(0.0, u / 2.0, size=TRIALS)
    p = np.empty((TRIALS, n))
    p[:, 0] = 1.0 - r
    if n > 1:
        g = rng.exponential(1.0, size=(TRIALS, n - 1))
        g /= g.sum(axis=1, keepdims=True)
        p[:, 1:] = g * r[:, None]
    return p


def _defect_after_squaring(p):
    sq = p * p
    s = sq.sum(axis=1, keepdims=True)
    q = sq / s
    return 1.0 - q.max(axis=1)


def run():
    checks = []

    # Exact identity: f(u) - u^2/((1-u)^2+u^2) = u^2(2u-1)/(2(1-u)^2((1-u)^2+u^2)).
    grid = [Fraction(k, 100) for k in range(1, 50)]
    ident_ok = True
    for u in grid:
        lhs = f(u) - u * u / ((1 - u) ** 2 + u * u)
        rhs = u * u * (2 * u - 1) / (2 * (1 - u) ** 2 * ((1 - u) ** 2 + u * u))
        if lhs != rhs:
            ident_ok = False
    eq_half = (f(Fraction(1, 2)) == Fraction(1, 2) ** 2 / ((Fraction(1, 2)) ** 2 + (Fraction(1, 2)) ** 2))
    direction_ok = all(f(u) >= u * u / ((1 - u) ** 2 + u * u) for u in grid if u < Fraction(1, 2))
    checks.append(_rec(
        "conc_algebra", "Exact difference f(u) - u^2/((1-u)^2+u^2)",
        "PASS" if (ident_ok and eq_half and direction_ok) else "FAIL",
        "difference = u^2(2u-1)/(2(1-u)^2((1-u)^2+u^2))",
        "sign of (2u-1); equality at u=1/2",
        "f <= u^2/((1-u)^2+u^2) on (0,1/2], equality at 1/2",
        "The stated 'at least' direction does not hold: exact algebra gives f below the two-point value for u<1/2, "
        "with equality at u=1/2. This is an arithmetic finding about the stated claim, not a verdict on the proof."))

    # d consistency and f <= u/(2-2u).
    d_ok = True
    for u in grid:
        if d(u) / (1 + d(u)) != u / (2 - 2 * u):
            d_ok = False
    f_ok = True
    for u in grid:
        diff = u / (2 - 2 * u) - f(u)
        expected_sign = 1 if u < Fraction(1, 2) else (-1 if u > Fraction(1, 2) else 0)
        if (diff > 0) - (diff < 0) != expected_sign:
            f_ok = False
    checks.append(_rec(
        "conc_d_consistency", "d(u) implies x <= u/(2-2u), and f(u) <= u/(2-2u) iff u <= 1/2",
        "PASS" if (d_ok and f_ok) else "FAIL",
        "d/(1+d) = u/(2-2u); u/(2-2u)-f(u) = u(1-2u)/(2(1-u)^2)",
        "x/(1-x) <= d(u) implies x <= u/(2-2u)",
        "exact for all grid points",
        "Both identities checked as exact fractions on 49 rational points."))

    # Simulator under the lemma's purity hypothesis.
    rng = np.random.default_rng(SEED)
    worst = {}
    max_excess = -1.0
    for u in U_VALUES:
        for n in LENGTHS:
            p = _draw_pure(rng, n, u)
            defect = _defect_after_squaring(p)
            obs = float(defect.max())
            excess = obs - float(f(u))
            worst[(u, n)] = (obs, excess)
            max_excess = max(max_excess, excess)
    sim_ok = max_excess <= 1e-9
    checks.append(_rec(
        "conc_simulator", "Monte Carlo squaring defect versus f(u)",
        "PASS" if sim_ok else "FAIL",
        "; ".join("u=%.3f n=%d max=%.6f excess=%+.2e" % (u, n, worst[(u, n)][0], worst[(u, n)][1])
                  for u in U_VALUES for n in LENGTHS),
        "defect <= f(u)",
        "largest excess over f(u): %+.3e" % max_excess,
        "200000 trials per cell, fixed seed. Vectors satisfy sum p_i^2 >= 1-u, which implies max p_i >= 1-u. "
        "A Monte Carlo run cannot establish the lemma; it only fails to contradict it."))

    # Lemma 3.2 composition, one pass.
    rng2 = np.random.default_rng(SEED + 1)
    s, t = 0.95, 0.90
    pA = _draw_pure(rng2, 5, 1 - s)
    pB = _draw_pure(rng2, 5, 1 - t)
    dA = _defect_after_squaring(pA)
    dB = _defect_after_squaring(pB)
    p_plus = f(1 - s * s * t)
    boundB = f(1 - t * t * (1 - p_plus))
    violA = float(dA.max()) - p_plus
    violB = float(dB.max()) - boundB
    checks.append(_rec(
        "conc_coupled", "Lemma 3.2 coupled composition, one pass",
        "PASS" if max(violA, violB) <= 1e-9 else "FAIL",
        "max defect A=%.6f, B=%.6f" % (float(dA.max()), float(dB.max())),
        "p_+=%.6f, second bound=%.6f" % (p_plus, boundB),
        "largest violation: %+.3e" % max(violA, violB),
        "Two purity lists with s=0.95, t=0.90, squared and renormalized; bounds are the stated compositions."))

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
