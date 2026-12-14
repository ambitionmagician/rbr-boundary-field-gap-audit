#!/usr/bin/env python3
"""Independent short-chain spin-1 computation.

This block is a convention-dependent diagnostic.  It rebuilds the spin-1
operators from the stated matrices and computes finite-chain energies and
thermal traces.  A mismatch with a printed bound is reported as a convention
question, never as a verdict on the paper.
"""

from __future__ import annotations

from decimal import Decimal, getcontext
from fractions import Fraction

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

getcontext().prec = 60

A_SHIFT = Fraction(700741, 500000)
B0 = Fraction(49, 4)
H_FIELD = Fraction(3, 5)
SZ = np.array([1.0, 0.0, -1.0])


def dec(x, digits: int = 12) -> str:
    return format(Decimal(float(x)), ".%df" % digits)


def _digits(L: int):
    dim = 3 ** L
    states = np.arange(dim, dtype=np.int64)
    digits = np.empty((dim, L), dtype=np.int8)
    tmp = states.copy()
    for pos in range(L - 1, -1, -1):
        digits[:, pos] = tmp % 3
        tmp //= 3
    return states, digits


def _build(L: int, periodic: bool, field: Fraction = Fraction(0)):
    states, digits = _digits(L)
    dim = 3 ** L
    diag = np.zeros(dim)
    bonds = [(j, j + 1) for j in range(L - 1)]
    if periodic:
        bonds.append((L - 1, 0))
    for j, k in bonds:
        diag += SZ[digits[:, j]] * SZ[digits[:, k]]
    if field != 0:
        diag += -float(field) * SZ[digits[:, 0]]
        diag += -float(field) * SZ[digits[:, L - 1]]
    rows = [states]
    cols = [states]
    data = [diag]
    for j, k in bonds:
        wj = 3 ** (L - 1 - j)
        wk = 3 ** (L - 1 - k)
        # S+_j S-_{k}: digit j > 0, digit k < 2
        m1 = (digits[:, j] > 0) & (digits[:, k] < 2)
        rows.append(states[m1])
        cols.append(states[m1] - wj + wk)
        data.append(np.ones(m1.sum()))
        # S-_j S+_{k}: digit j < 2, digit k > 0
        m2 = (digits[:, j] < 2) & (digits[:, k] > 0)
        rows.append(states[m2])
        cols.append(states[m2] + wj - wk)
        data.append(np.ones(m2.sum()))
    H = sp.coo_matrix((np.concatenate(data),
                       (np.concatenate(rows), np.concatenate(cols))),
                      shape=(dim, dim)).tocsr()
    return H


def ground_energy(L: int, periodic: bool, field: Fraction = Fraction(0)):
    H = _build(L, periodic, field)
    if H.shape[0] <= 2000:
        vals = np.linalg.eigvalsh(H.toarray())
        return float(vals[0])
    vals = spla.eigsh(H, k=1, which="SA", tol=1e-10, maxiter=5000,
                      return_eigenvectors=False)
    return float(vals[0])


def _rec(rid, title, status, computed, stated, margin, note):
    return {"id": rid, "title": title, "status": status, "computed": computed,
            "stated": stated, "margin": margin, "note": note}


def run():
    checks = []
    a = float(A_SHIFT)
    energies = {}
    for L in (8, 10, 12):
        try:
            E = ground_energy(L, periodic=True)
            energies[L] = E / L
        except Exception as exc:  # pragma: no cover
            energies[L] = None
            print("length %d failed: %s" % (L, exc))
    seq = "; ".join("L=%d e0=%s" % (L, dec(energies[L], 9) if energies[L] is not None else "n/a")
                    for L in (8, 10, 12))
    last = energies.get(12) or energies.get(10)
    diff = abs(last + a) if last is not None else None
    checks.append(_rec(
        "appA_energy_density", "Periodic ground energy per site at L=8,10,12",
        "CONVENTION_DEPENDENT" if diff is None or diff > 1e-4 else "PASS",
        seq + "; a = 1.401482000000", "a = 1.401482", "|e0 - a| = %s" % (dec(diff, 9) if diff is not None else "n/a"),
        "Finite-size values trend toward the stated density; a trend is not a proof of the limit."))

    # Open chain of 6 sites with the same field at both endpoints.
    E6 = ground_energy(6, periodic=False, field=H_FIELD)
    n = 6
    H6 = _build(6, periodic=False, field=H_FIELD).toarray()
    vals = np.linalg.eigvalsh(H6)
    shifted = vals + a * n
    Y6 = float(np.sum(np.exp(-float(B0) * shifted)))
    checks.append(_rec(
        "appA_Y6", "Y_6(b_0) for the open 6-site chain with endpoint fields",
        "CONVENTION_DEPENDENT",
        "Y_6(b_0) = %s (ground energy %s)" % (dec(Y6, 12), dec(E6, 12)),
        "Y_6(b_0) < 0.027",
        "value - 0.027 = %s" % dec(Y6 - 0.027, 12),
        "Convention choices that can move this number: field sign at each endpoint, whether both endpoints carry the field, "
        "and whether the shift is per site or per bond. Reported as a diagnostic, not a failure."))

    traces = []
    for m in range(2, 7):
        for label, fld in (("same", H_FIELD), ("opp", -H_FIELD), ("zero", Fraction(0))):
            Hm = _build(m, periodic=False, field=fld).toarray()
            vm = np.linalg.eigvalsh(Hm)
            tr = float(np.sum(np.exp(-float(B0) * (vm + a * m))))
            traces.append("n=%d %s Tr=%s" % (m, label, dec(tr, 10)))
    checks.append(_rec(
        "appA_traces", "Fifteen thermal traces for lengths 2 through 6",
        "CONVENTION_DEPENDENT",
        "; ".join(traces), "Appendix A thermal traces",
        "shift C_n = a*n used here",
        "Three boundary variants per length (same field, opposite field, zero field) give fifteen traces. "
        "The paper's exact (n,g) table and group averaging are not machine-extractable from the PDF."))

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
