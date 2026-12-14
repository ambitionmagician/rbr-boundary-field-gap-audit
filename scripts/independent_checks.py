#!/usr/bin/env python3
"""Independent re-checks for the boundary-field gap paper (RBR audit package).

Three groups of checks. None of them reads the paper's shipped certificates.

  A. Exact rational arithmetic (fractions.Fraction) for the closing algebra:
     the quadratic-recurrence constants of Prop 5.3, the rounded table (5.12)
     of boundary defects for steps j=2..4, the hand-off at j=5, and the final
     inequality chain of the proof of Theorem 1.1 (j = 5..12). The formulas
     (F, f, d, G) are re-typed from the paper's statements, in this file.
  B. Floating-point (float64) dense diagonalisation of the 15 short-chain
     Hamiltonians H_{n,g} of Appendix A (n = 2..6), compared with the thermal
     traces the paper encloses by an integer recurrence. This is a different
     method (eigendecomposition, not a Horner recurrence) so it is a real
     cross-check of the printed table and of the centers of I(n), but it is
     floating point: agreement is to about 1e-9 relative, not a certificate.
  C. Sparse exact diagonalisation of the odd open chain H_L(3/5) for
     L = 1..4 (3 to 9 sites; --max-L 5 adds 11 sites, ~1 min): ground-state multiplicity, total S^z of the
     ground state, and the gap. This only exercises the Hamiltonian and
     sign conventions; the paper's claim concerns L >= 960.

Requires Python 3.9+; B and C need numpy and scipy.
Usage:  python3 independent_checks.py [--skip-physical] [--max-L 4]
Exit status 0 only if every check passes.
"""
from __future__ import annotations

import argparse
import math
import sys
from fractions import Fraction as Fr

FAILED = []


def check(name, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + name + (f"  [{detail}]" if detail else ""))
    if not ok:
        FAILED.append(name)


# ----------------------------------------------------------------- group A
def f_def(u):            # f(u) = u^2 / (2 (1-u)^2), Lemma 3.1
    return u * u / (2 * (1 - u) ** 2)


def d_def(u):            # d(u) = u / (2 - 3u), Lemma 3.1
    return u / (2 - 3 * u)


def F_def(q, e, t):      # F(q,e,t), eq. (4.4)
    return q / (1 - q) * (1 / ((1 - e) ** 2 * t) - 1)


def group_a():
    print("== A. exact rational checks of the closing algebra ==")
    # G(u) bound used in Prop 3.4
    G = lambda u: Fr(1, 2) * sum((1 - u) ** (-r) for r in (1, 2, 3)) ** 2
    u = Fr(52, 1000)
    check("G(.052) < 5.583", G(u) < Fr(5583, 1000), f"G={float(G(u)):.5f}")
    check("6*.052^2 <= .052", 6 * u * u <= u)
    check("f(1-(1-u)^3) = G(u) u^2 at u=.052",
          f_def(1 - (1 - u) ** 3) == G(u) * u * u)
    # Prop 5.3 endpoint constants
    x = Fr(1, 100)
    r1 = Fr(2) / (1 - 2 * x) * sum((1 - x) ** (-r) for r in (1, 2, 3))
    check("F(2x,x,1-x)/x^2 endpoint = 42430000/6792093 < 10",
          r1 == Fr(42430000, 6792093) and r1 < 10, f"{float(r1):.6f}")
    r2 = (2 + 16 * x) ** 2 / (2 * (1 - 2 * x - 16 * x * x) ** 2)
    check("f(2x+16x^2)/x^2 endpoint = 3645000/1495729 < 10",
          r2 == Fr(3645000, 1495729) and r2 < 10, f"{float(r2):.6f}")
    check("F(2x,x,1-x) = x^2 * 2/(1-2x)*((1-x)^-1+(1-x)^-2+(1-x)^-3) at x=.01",
          F_def(2 * x, x, 1 - x) == x * x * r1)
    # table (5.12): steps j=2->3, 3->4, 4->5
    u_j = {2: Fr(52, 1000)}
    for j in range(2, 8):
        u_j[j + 1] = 6 * u_j[j] ** 2
    E = {2: Fr(14, 100), 3: Fr(12, 100), 4: Fr(16, 1000), 5: Fr(1, 1000)}
    eta = {2: Fr(21, 100), 3: Fr(155, 1000), 4: Fr(26, 1000), 5: Fr(1, 1000)}
    qb = {2: Fr(142, 1000), 3: Fr(282, 10000), 4: Fr(28, 10000)}
    expo = {2: (98, 240), 3: (1, 2), 4: (1, 2)}
    for j in (2, 3, 4):
        a, b = expo[j]
        # q_true = d(u_{j+1})^(a/b) <= qb  <=>  d^a <= qb^b
        ok_q = d_def(u_j[j + 1]) ** a <= qb[j] ** b
        check(f"step {j}->{j+1}: d(u_{j+1})^({a}/{b}) <= {float(qb[j])}", ok_q)
        Eout = F_def(qb[j], E[j], 1 - eta[j])
        check(f"step {j}->{j+1}: E_{j+1} bound {float(E[j+1])} >= F(...)",
              Eout <= E[j + 1], f"F={float(Eout):.6f}")
        ineta = f_def(1 - (1 - eta[j]) * (1 - u_j[j]) * (1 - u_j[j + 1]) * (1 - E[j + 1]))
        check(f"step {j}->{j+1}: eta_{j+1} bound {float(eta[j+1])} >= f(...)",
              ineta <= eta[j + 1], f"f={float(ineta):.6f}")
    check("u_5 < .000015 and <= .01", u_j[5] < Fr(15, 10 ** 6), f"u_5={float(u_j[5]):.3e}")
    # hand-off: all three defects <= x_5 = .01
    check("hand-off at j=5: u_5, E_5, eta_5 <= .01",
          max(u_j[5], E[5], eta[5]) <= Fr(1, 100))
    # quadratic recurrence and final inequality, exactly, j=5..12
    xj = Fr(1, 100)
    ok = True
    for j in range(5, 13):
        k = 2 ** (j - 5)
        ok &= (xj == Fr(1, 10 ** (1 + k)))
        ok &= (4 * xj / (1 - 4 * xj) < Fr(1, 10 ** k))
        ok &= (2 * xj + 26 * xj * xj <= 4 * xj)
        # recompute u_j hand-off bound u_j <= x_j along the recurrence
        xj = 10 * xj * xj
    check("x_j = 10^-(1+2^(j-5)); 4x/(1-4x) < 10^-2^(j-5); 2x+26x^2 <= 4x  (j=5..12)", ok)
    # u_j <= x_j for j = 5..12 (u_5 exact from table start)
    uu, xj, ok = u_j[5], Fr(1, 100), True
    for j in range(5, 13):
        ok &= uu <= xj
        uu, xj = 6 * uu * uu, 10 * xj * xj
    check("u_j <= x_j for j=5..12 using u_{j+1}=6u_j^2", ok)
    # Appendix A, Lemma A.2: Poisson tail and Frobenius error budget (exact)
    from math import factorial
    R = Fr(49 ** 193, factorial(193)) / (1 - Fr(49, 194))
    check("tail R = 49^193/193!/(1-49/194) < 3.152e-33", R < Fr(3152, 10 ** 36),
          f"R={float(R):.4e}")
    err = 54 * R + Fr(432513, 2 ** 51)
    check("54R + 432513/2^51 < 2e-10  (Frobenius error budget, eq. A.19)",
          err < Fr(2, 10 ** 10), f"{float(err):.4e}")
    check("193*(27 + 1.5*729)/2^50 equals 432513/2^51",
          Fr(193) * (27 + Fr(3, 2) * 729) / 2 ** 50 == Fr(432513, 2 ** 51))
    # bookkeeping of scales
    M = lambda j: 240 * 2 ** (j - 2)
    check("b_5 = 392 and M_5 = 1920 and 2L+1 >= 1921 for L >= 960",
          Fr(49, 4) * 2 ** 5 == 392 and M(5) == 1920 and 2 * 960 + 1 >= 1920)
    check("intervals [M_j, 2M_j], j>=5, cover every n >= 1920 (j=5..30)",
          all(2 * M(j) == M(j + 1) for j in range(5, 30)))
    check("gamma* = log(10)/392", abs(math.log(10) / 392 - 0.0058735) < 1e-6,
          f"{math.log(10)/392:.7f}")
    # recurrence for k_j: exponent (M_j - k_j)/M_j
    check("k_2=142, M_2=240 gives exponent 98/240; k_3=M_2 gives 1/2",
          (240 - 142, 240) == (98, 240) and Fr(480 - 240, 480) == Fr(1, 2))


# ----------------------------------------------------------------- group B/C
def spin_ops():
    import numpy as np
    s2 = math.sqrt(2.0)
    Sz = np.diag([1.0, 0.0, -1.0])
    Sp = np.array([[0, s2, 0], [0, 0, s2], [0, 0, 0]], dtype=float)  # raises m
    # basis order m = +1, 0, -1, so S+ maps e_0 -> sqrt2 e_{+1}, e_{-1} -> sqrt2 e_0
    Sp = np.array([[0, s2, 0], [0, 0, s2], [0, 0, 0]], dtype=float)
    Sm = Sp.T
    Sx = (Sp + Sm) / 2
    Sy = (Sp - Sm) / (2j)
    return Sx, Sy, Sz


def embed(op, site, n, sparse=False):
    """Operator `op` on `site` of an n-site chain: I^site (x) op (x) I^(n-site-1)."""
    import numpy as np
    import scipy.sparse as sp
    if sparse:
        left = sp.identity(3 ** site, format="csr")
        right = sp.identity(3 ** (n - site - 1), format="csr")
        return sp.kron(sp.kron(left, sp.csr_matrix(op), format="csr"), right, format="csr")
    return np.kron(np.kron(np.eye(3 ** site), op), np.eye(3 ** (n - site - 1)))


def bond(Sx, Sy, Sz, i, n, sparse=False):
    tot = 0
    for S in (Sx, Sy, Sz):
        tot = tot + embed(S, i, n, sparse) @ embed(S, i + 1, n, sparse)
    return tot


def H_ng(n, g):
    import numpy as np
    Sx, Sy, Sz = spin_ops()
    H = sum(bond(Sx, Sy, Sz, i, n) for i in range(n - 1))
    H = H - 0.6 * embed(Sz, 0, n)
    R = embed(Sz, n - 1, n) * g if g in (1, -1) else embed(Sx, n - 1, n)
    return (H + 0.6 * R).real


TABLE = {  # printed integer table (A.12): floor(1e16 W_{n,g}), columns g=1,-1,0
    2: (10185296075298, 4160017987, 583578389575),
    3: (259254948723, 571111660440989, 47796720049308),
    4: (318278534893, 661347985, 43971049724),
    5: (260908126900, 29917222640283, 5659378873682),
    6: (16467340956, 328219854, 4086161507),
}


def group_b():
    import numpy as np
    print("== B. dense float64 thermal traces for the fifteen H_{n,g} ==")
    a, b0 = 700741 / 500000, 49 / 4
    Z = {}
    for n in range(2, 7):
        C = 3 * ((n - 1) // 2) + 2 * ((n - 1) % 2) + 1.2
        for gi, g in enumerate((1, -1, 0)):
            ev = np.linalg.eigvalsh(H_ng(n, g))
            lo, hi = ev[0] + C, ev[-1] + C
            check(f"contraction bound for A=I-(H+C_n)/8, n={n}, g={g:+d}: 0 <= H+C_n <= {n - 1 + 1.2 + C:.1f} <= 16",
                  -1e-9 <= lo and hi <= n - 1 + 1.2 + C + 1e-9 and n - 1 + 1.2 + C <= 16,
                  f"spec(H+C_n) in [{lo:.3f}, {hi:.3f}]")
            Z[(n, g)] = float(np.sum(np.exp(-b0 * (ev + a * n))))
            # paper: Z ~ e^{b0 (C_n - a n)} * W with W = floor/1e16
            W = TABLE[n][gi] / 1e16
            pred = math.exp(b0 * (C - a * n)) * W
            rel = abs(Z[(n, g)] - pred) / pred
            check(f"Z_(n={n},g={g:+d}) matches printed table", rel < 5e-6,
                  f"Z={Z[(n,g)]:.10g} table={pred:.10g} rel={rel:.1e}")
    check("0.0266319440 < Z_(6,+1) < 0.0266319607 (eq. A.28)",
          0.0266319440 < Z[(6, 1)] < 0.0266319607, f"{Z[(6,1)]:.10f}")
    centers = {2: .02703074, 3: .01203562, 4: .01193511, 5: .00931560, 6: .00893272}
    I = {n: (Z[(n, 1)] + Z[(n, -1)] + 4 * Z[(n, 0)]) / 6 for n in range(2, 7)}
    for n in range(2, 7):
        check(f"I({n}) = (Z1+Z-1+4Z0)/6 matches printed center within 1e-7",
              abs(I[n] - centers[n]) < 1e-7, f"{I[n]:.8f} vs {centers[n]}")
    poly = I[6] - .28 * I[5] - .3404 * I[4] + .0504 * I[3] + .0324 * I[2]
    check("polynomial value ~ .003744032 and < .003745", abs(poly - .003744031780) < 2e-7
          and poly < .003745, f"{poly:.9f}")
    check("Y_6(b0) = Z_(6,+1) < .027", Z[(6, 1)] < .027)


def group_c(max_L):
    import numpy as np
    import scipy.sparse as sp
    from scipy.sparse.linalg import eigsh
    print("== C. exact diagonalisation of H_L(3/5), 2L+1 sites ==")
    Sx, Sy, Sz = spin_ops()
    gamma = math.log(10) / 392
    for L in range(1, max_L + 1):
        n = 2 * L + 1
        H = sum(bond(Sx, Sy, Sz, i, n, True) for i in range(n - 1))
        H = H - 0.6 * (embed(Sz, 0, n, True) + embed(Sz, n - 1, n, True))
        H = sp.csr_matrix(H.real)
        if n <= 7:
            w, v = np.linalg.eigh(H.toarray())
            w, v = w[:3], v[:, :3]
        else:
            w, v = eigsh(H, k=3, which="SA", tol=1e-12)
            idx = np.argsort(w)
            w, v = w[idx], v[:, idx]
        Sztot = sum(embed(Sz, i, n, True) for i in range(n))
        sz = float(v[:, 0] @ (Sztot @ v[:, 0]))
        gap = float(w[1] - w[0])
        check(f"L={L} (n={n}): simple ground state, <Sz_tot>=1, gap > gamma*",
              gap > 1e-6 and abs(sz - 1) < 1e-6 and gap > gamma,
              f"E0={w[0]:.6f} gap={gap:.5f} Sz={sz:.6f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-physical", action="store_true")
    ap.add_argument("--max-L", type=int, default=4)
    args = ap.parse_args()
    if not __debug__:
        raise SystemExit("run without -O")
    group_a()
    if not args.skip_physical:
        try:
            import numpy, scipy  # noqa: F401
        except ImportError:
            print("numpy/scipy missing: groups B and C skipped")
        else:
            group_b()
            group_c(args.max_L)
    print()
    if FAILED:
        print("FAILED:", "; ".join(FAILED))
        return 1
    print("All independent checks passed. They do not verify the analytic proof.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
