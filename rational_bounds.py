#!/usr/bin/env python3
"""Rigorous rational enclosures for exp, log and real powers.

Every public function returns a pair (lo, hi) of fractions.Fraction with
lo <= true value <= hi.  The bounds are proved by finite Taylor sums with
explicit remainder estimates, so they do not rely on floating point.

Run standalone for the self-test:
    python3 rational_bounds.py
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Tuple

Interval = Tuple[Fraction, Fraction]


def width(iv: Interval) -> Fraction:
    """Width of an enclosure."""
    return iv[1] - iv[0]


def _add(a: Interval, b: Interval) -> Interval:
    return (a[0] + b[0], a[1] + b[1])


def _sub(a: Interval, b: Interval) -> Interval:
    return (a[0] - b[1], a[1] - b[0])


def _mul(a: Interval, b: Interval) -> Interval:
    vals = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return (min(vals), max(vals))


def _scale(a: Interval, k: Fraction) -> Interval:
    if k >= 0:
        return (a[0] * k, a[1] * k)
    return (a[1] * k, a[0] * k)


def _recip(a: Interval) -> Interval:
    if a[0] <= 0 <= a[1]:
        raise ZeroDivisionError("interval contains zero")
    return (Fraction(1, 1) / a[1], Fraction(1, 1) / a[0])


def _pow_int(a: Interval, n: int) -> Interval:
    if n < 0:
        return _recip(_pow_int(a, -n))
    if n == 0:
        return (Fraction(1), Fraction(1))
    result = (Fraction(1), Fraction(1))
    base = a
    while n:
        if n & 1:
            result = _mul(result, base)
        base = _mul(base, base)
        n >>= 1
    return result


def _exp_positive(x: Fraction, tol: Fraction) -> Interval:
    """exp(x) for x >= 0 by Taylor series with Lagrange tail bound."""
    if x == 0:
        return (Fraction(1), Fraction(1))
    term = Fraction(1)
    total = Fraction(1)
    k = 0
    while True:
        k += 1
        term = term * x / k
        total += term
        # next term is term*x/(k+1); tail <= next/(1 - x/(k+2))
        if x < k + 2:
            nxt = term * x / (k + 1)
            tail = nxt / (1 - x / (k + 2))
            if tail <= tol:
                return (total, total + tail)


def exp_bounds(x: Fraction, tol: Fraction) -> Interval:
    """Rigorous enclosure of exp(x) for any rational x."""
    if tol <= 0:
        raise ValueError("tol must be positive")
    if x >= 0:
        return _exp_positive(x, tol)
    y = -x
    t = tol
    for _ in range(80):
        a, b = _exp_positive(y, t)
        lo, hi = Fraction(1) / b, Fraction(1) / a
        if hi - lo <= tol:
            return (lo, hi)
        t = t / 4
    raise RuntimeError("exp_bounds failed to converge")


def _atanh_bounds(w: Fraction, tol: Fraction) -> Interval:
    """atanh(w) for 0 <= w < 1 by odd Taylor series with geometric tail."""
    if w == 0:
        return (Fraction(0), Fraction(0))
    total = Fraction(0)
    power = w
    n = 0
    while True:
        total += power / (2 * n + 1)
        # tail after this term: sum_{m>n} w^(2m+1)/(2m+1)
        nxt_power = power * w * w
        tail = nxt_power / ((2 * n + 3) * (1 - w * w))
        if tail <= tol:
            return (total, total + tail)
        power = nxt_power
        n += 1


def _log2_bounds(tol: Fraction) -> Interval:
    """log(2) = 2 atanh(1/3)."""
    a = _atanh_bounds(Fraction(1, 3), tol / 2)
    return (2 * a[0], 2 * a[1])


def log_bounds(x: Fraction, tol: Fraction) -> Interval:
    """Rigorous enclosure of log(x) for x > 0."""
    if x <= 0:
        raise ValueError("log_bounds needs x > 0")
    if tol <= 0:
        raise ValueError("tol must be positive")
    if x == 1:
        return (Fraction(0), Fraction(0))
    z = x
    k = 0
    while z >= 2:
        z /= 2
        k += 1
    while z < 1:
        z *= 2
        k -= 1
    # z in [1, 2), w in [0, 1/3)
    w = (z - 1) / (z + 1)
    scale = max(1, abs(k))
    l2 = _log2_bounds(tol / (4 * scale))
    lz = _atanh_bounds(w, tol / 4)
    lz = (2 * lz[0], 2 * lz[1])
    part = _scale(l2, Fraction(k))
    return _add(part, lz)


def power_bounds(base: Fraction, exponent: Fraction, tol: Fraction) -> Interval:
    """Rigorous enclosure of base**exponent for base > 0."""
    if base <= 0:
        raise ValueError("power_bounds needs base > 0")
    if tol <= 0:
        raise ValueError("tol must be positive")
    t = tol
    for _ in range(80):
        lb = log_bounds(base, t / 16)
        arg = _scale(lb, exponent)
        lo = _exp_positive(arg[0], t / 8)[0] if arg[0] >= 0 else _recip(_exp_positive(-arg[0], t / 8))[0]
        hi = _exp_positive(arg[1], t / 8)[1] if arg[1] >= 0 else _recip(_exp_positive(-arg[1], t / 8))[1]
        if hi - lo <= tol:
            return (lo, hi)
        t = t / 4
    raise RuntimeError("power_bounds failed to converge")


def _dec(fr: Fraction):
    from decimal import Decimal, getcontext
    getcontext().prec = 70
    return Decimal(fr.numerator) / Decimal(fr.denominator)


def _self_test() -> bool:
    from decimal import Decimal, getcontext
    getcontext().prec = 70
    ok = True
    tol = Fraction(1, 10 ** 30)
    samples = [
        Fraction(-3), Fraction(-1), Fraction(-1, 2), Fraction(0),
        Fraction(1, 10), Fraction(1, 3), Fraction(1), Fraction(2),
        Fraction(5, 2), Fraction(4), Fraction(7), Fraction(10),
    ]
    for x in samples:
        lo, hi = exp_bounds(x, tol)
        ref = _dec(x).exp()
        inside = _dec(lo) <= ref <= _dec(hi)
        ok = ok and inside
        print("exp(%s): width=%.3e %s" % (x, float(hi - lo), "OK" if inside else "BAD"))
    for x in [Fraction(1, 100), Fraction(1, 2), Fraction(1), Fraction(2),
              Fraction(3), Fraction(10), Fraction(100), Fraction(1, 7),
              Fraction(49, 4), Fraction(1000), Fraction(2, 3), Fraction(999)]:
        lo, hi = log_bounds(x, tol)
        ref = _dec(x).ln()
        inside = _dec(lo) <= ref <= _dec(hi)
        ok = ok and inside
        print("log(%s): width=%.3e %s" % (x, float(hi - lo), "OK" if inside else "BAD"))
    for x in [Fraction(-2), Fraction(-1, 2), Fraction(1, 10), Fraction(1),
              Fraction(3, 2), Fraction(4)]:
        e = exp_bounds(x, tol)
        back = log_bounds(e[0], tol)
        back2 = log_bounds(e[1], tol)
        inside = back[0] <= x <= back2[1]
        ok = ok and inside
        print("log(exp(%s)) brackets x: %s" % (x, "OK" if inside else "BAD"))
    print("SELF_TEST", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if _self_test() else 1)
