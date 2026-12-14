#!/usr/bin/env python3
"""Re-check the scalar sequences of the preprint (equations 2.1, 3.9, 5.12).

All quantities are exact fractions.  The module exposes run(), which returns
a list of check records, and prints a readable report when run directly.
"""

from __future__ import annotations

from decimal import Decimal, getcontext
from fractions import Fraction

from rational_bounds import log_bounds, width

getcontext().prec = 60

B0 = Fraction(49, 4)


def dec(fr: Fraction, digits: int = 18) -> str:
    q = Decimal(fr.numerator) / Decimal(fr.denominator)
    return format(q, ".%df" % digits)


def _rec(rid, title, status, computed, stated, margin, note):
    return {
        "id": rid,
        "title": title,
        "status": status,
        "computed": computed,
        "stated": stated,
        "margin": margin,
        "note": note,
    }


def b_sequence(j: int) -> Fraction:
    return (2 ** j) * B0


def u_sequence(nmax: int = 8):
    u = {2: Fraction(52, 1000)}
    for j in range(2, nmax):
        u[j + 1] = 6 * u[j] * u[j]
    return u


def x_sequence(nmax: int = 25):
    x = {5: Fraction(1, 100)}
    for j in range(5, nmax):
        x[j + 1] = 10 * x[j] * x[j]
    return x


def n_of(j: int) -> int:
    return 120 * (2 ** (j - 2))


def M_of(j: int) -> int:
    return 2 * n_of(j)


def k_sequence(nmax: int = 8):
    k = {2: 142}
    for j in range(2, nmax):
        k[j + 1] = M_of(j)
    return k


def run():
    checks = []

    b5 = b_sequence(5)
    checks.append(_rec(
        "seq_b5", "b_5 equals 392", "PASS" if b5 == 392 else "FAIL",
        str(b5), "392", "0", "b_j = 2^j * 49/4, so b_5 = 32*49/4."))

    tol = Fraction(1, 10 ** 40)
    glo, ghi = log_bounds(Fraction(10), tol)
    gamma = (glo / 392, ghi / 392)
    gmid = (gamma[0] + gamma[1]) / 2
    ident = (gamma[0] == glo / b5 and gamma[1] == ghi / b5)
    checks.append(_rec(
        "seq_gamma", "gamma = log(10)/392 = log(10)/b_5", "PASS" if ident else "FAIL",
        "gamma in [%s, %s], center %s" % (dec(gamma[0], 15), dec(gamma[1], 15), dec(gmid, 12)),
        "log(10)/392", "width %.3e" % float(width(gamma)),
        "Exact identity holds because b_5 = 392; enclosure width is the only uncertainty."))

    u = u_sequence(8)
    decreasing = all(u[j + 1] < u[j] for j in range(2, 8))
    below_half = all(u[j] < Fraction(1, 2) for j in range(2, 9))
    first_small = next((j for j in range(2, 9) if u[j] < Fraction(1, 10 ** 9)), None)
    checks.append(_rec(
        "seq_u", "u_2..u_8, monotone and below 1/2",
        "PASS" if (decreasing and below_half) else "FAIL",
        "; ".join("u_%d=%s (%s)" % (j, u[j], ("%.6e" % float(u[j])) if u[j] < Fraction(1, 10 ** 6) else dec(u[j], 12)) for j in range(2, 9)),
        "u_2=0.052, u_{j+1}=6 u_j^2",
        "first j with u_j<1e-9: %s" % first_small,
        "Strictly decreasing: %s; all below 1/2: %s." % (decreasing, below_half)))

    x = x_sequence(25)
    closed_ok = True
    for j in range(5, 26):
        closed = Fraction(1, 10 ** (1 + 2 ** (j - 5)))
        if closed != x[j]:
            closed_ok = False
    four_ok = all(4 * x[j] < 1 for j in range(5, 26))
    checks.append(_rec(
        "seq_x", "x_j closed form equals recursion for j=5..25",
        "PASS" if (closed_ok and four_ok) else "FAIL",
        "x_5=%s, x_6=%s, x_7=%s" % (x[5], x[6], x[7]),
        "x_j = 10^(-1-2^(j-5))",
        "4*x_j<1 for all j: %s" % four_ok,
        "Exact equality checked for all 21 levels."))

    rows = []
    for j in range(2, 9):
        rows.append("j=%d n_j=%d M_j=%d b_j=%s" % (j, n_of(j), M_of(j), b_sequence(j)))
    checks.append(_rec(
        "seq_scales", "n_j, M_j, b_j table and M_5 = 1920",
        "PASS" if M_of(5) == 1920 else "FAIL",
        "; ".join(rows), "M_5 = 1920", "0",
        "n_j = 120*2^(j-2), M_j = 2 n_j."))

    k = k_sequence(8)
    k3_ok = k[3] == 240
    range_ok = all(0 < k[j] <= M_of(j) for j in range(2, 6))
    checks.append(_rec(
        "seq_k", "k_j ladder, k_3 = 240, 0 < k_j <= M_j for j=2..5",
        "PASS" if (k3_ok and range_ok) else "FAIL",
        "; ".join("k_%d=%d" % (j, k[j]) for j in range(2, 9)),
        "k_2=142, k_{j+1}=M_j", "k_3=%d" % k[3],
        "Range condition holds for j=2..5: %s." % range_ok))

    # Coverage: windows [M_j, 2 M_j] for j >= 5 tile [1920, inf).
    covered = True
    for n in range(1920, 20000):
        if not any(M_of(j) <= n <= 2 * M_of(j) for j in range(5, 20)):
            covered = False
            break
    odd_equiv = True
    for n in range(1921, 4000, 2):
        L = (n - 1) // 2
        if L < 960 or 2 * L + 1 != n:
            odd_equiv = False
    # Even n are never of the form 2L+1, so only odd n need checking.
    first_odd = M_of(5) + 1 if M_of(5) % 2 == 0 else M_of(5)
    last_odd = 2 * M_of(5) - 1
    checks.append(_rec(
        "seq_coverage", "windows [M_j,2M_j] cover every n >= 1920",
        "PASS" if (covered and odd_equiv) else "FAIL",
        "first odd n in j=5 window: %d, last: %d" % (first_odd, last_odd),
        "union covers n >= 1920", "0",
        "Consecutive windows share endpoints since 2 M_j = M_{j+1}; odd n>=1921 equals n=2L+1 with L>=960."))

    return checks


def main():
    checks = run()
    for c in checks:
        print("[%s] %s" % (c["status"], c["title"]))
        print("    computed: %s" % c["computed"])
        print("    stated:   %s" % c["stated"])
        print("    margin:   %s" % c["margin"])
        print("    note:     %s" % c["note"])
    print("SUMMARY", {s: sum(1 for c in checks if c["status"] == s)
                      for s in ("PASS", "FAIL", "UNVERIFIED", "CONVENTION_DEPENDENT", "ERROR")})


if __name__ == "__main__":
    main()
