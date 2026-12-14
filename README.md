# Boundary-field gap audit — v2 (fuller report)

Automated triage of the unrefereed OpenAI preprint *A boundary-field gap for the spin-one Heisenberg chain* (September 24, 2026), by Dr. Brent Allen Jensen, Radical Blueprinting Research.

**Not verification of correctness.**

- Zenodo v2 DOI: https://doi.org/10.5281/zenodo.25205669
- Zenodo v1 DOI: https://doi.org/10.5281/zenodo.25202084
- GitHub: https://github.com/ambitionmagician/rbr-boundary-field-gap-audit
- License: CC BY 4.0. Source preprint not redistributed.

## v1 arithmetic checks (retained)

Run: `python3 run_all.py` — writes `run_report.json`/`run_report.txt`.
Verified rerun Dec 14, 2026: PASS=21, FAIL=1, UNVERIFIED=1, CONVENTION_DEPENDENT=3, ERROR=0. The FAIL is a concentration-algebra direction finding; Appendix B real certificate remains UNVERIFIED (missing printed quantities, none fabricated).

## v2 fuller report


Radical Blueprinting Research (RBR), Dr. Brent Allen Jensen. Set name: `boundary-field-gap-spin-one-heisenberg-chain`. Audit date: 2026-12-14.

> All source papers are unrefereed preprints. This audit is automated triage, not verification of correctness.

This package is a reading map and a to-do list for a human reader. It does not say whether the preprint's proof is right or wrong.

## Contents

| File | What it is |
|---|---|
| `audit_report.docx`, `audit_report.pdf` | The audit report (RBR format, 11 pages) |
| `scripts/latex_lemma_graph.py` | Shared LaTeX lemma-graph parser (works on any LaTeX paper with labels) |
| `scripts/independent_checks.py` | Independent exact and numerical re-checks for this paper |
| `scripts/build_report.py` | Rebuilds the DOCX from the parser output |
| `lemma_graph/` | Parser output for this paper: `dependency_table.csv/.txt`, `graph.json`, `lemma_graph.png/.svg` |
| `CITATION.cff`, `zenodo.json` | Citation and Zenodo metadata (CC BY 4.0) |
| `medium_post.md` | Short public write-up |

The preprint's own LaTeX, PDF and verification programs are **not** included (licence not verified, see Limitations). Download them from the source repository and pass their paths to the scripts.

## Install

Python 3.11 or later. The parser needs only the standard library; the diagram needs matplotlib. The independent checks need NumPy and SciPy. The report builder needs python-docx.

```sh
python3 -m pip install --user numpy scipy matplotlib python-docx
```

(On systems with a managed Python, use a virtual environment, or add `--break-system-packages` at your own risk.)

## Usage

Lemma graph for any LaTeX paper (`main.tex` may `\input` other files; they are searched next to it and in `sections/`):

```sh
python3 scripts/latex_lemma_graph.py PATH/TO/main.tex --out lemma_graph --title "Short title"
```

Options: `--include-sections` also draws edges that only point at section labels; `--no-plot` skips the diagram.

Independent checks for this paper (about 1.5 minutes, mostly the 9-site diagonalisation; add `--skip-physical` for a one-second run of the exact-arithmetic part only, `--max-L 5` for an 11-site chain):

```sh
python3 -B scripts/independent_checks.py
```

Rebuild the report:

```sh
python3 scripts/build_report.py PATH/TO/paper/src .
libreoffice --headless --convert-to pdf audit_report.docx
```

## Example output

Parser (first lines, real run on the preprint's LaTeX):

```
Parsed 44 nodes (18 theorem-like), 61 edges, 129 labels.

Node               Title                              Depends on
Theorem 1.1                                           Sec 1, Sec 2.1, Proposition 5.3, Proposition 6.2
Proposition 3.4    Concentration at the doubling sca  Lemma 3.1, Lemma 3.2, Proposition 3.3
Proposition 4.2    Coupled boundary update            Lemma 3.1, Proposition 3.4, Sec 4, Lemma 4.1
```

Independent checks (excerpt):

```
PASS  step 2->3: E_3 bound 0.12 >= F(...)  [F=0.117753]
PASS  Z_(n=6,g=+1) matches printed table  [Z=0.02663195236 table=0.02663195236 rel=1.8e-11]
PASS  L=4 (n=9): simple ground state, <Sz_tot>=1, gap > gamma*  [E0=-12.276306 gap=0.58317 Sz=1.000000]
All independent checks passed. They do not verify the analytic proof.
```

The preprint's three shipped verification programs were also run as described in its verification README and all exited with status zero (details and one documentation gap in the report, Section 6).

## Limitations

- **Triage only.** Nothing here verifies the analytic proof. The finite computations cover finite certificates and closing arithmetic, not the transfer-operator argument, the companion preprint's inputs, or Tasaki's theorem.
- **Parser.** It records textual cross-references (`\ref`, `\eqref`). It cannot see uncited dependencies, does not expand macros, and treats every reference as a dependency. The report adds reader-noticed dependencies separately and labels them.
- **Floating point.** Group B of `independent_checks.py` uses float64 diagonalisation as a cross-check of the preprint's integer certificates; it is not a certificate.
- **Small chains.** Group C tests conventions on 3 to 9 sites only; the preprint's claim concerns L of at least 960.
- **Licence of the source repository: not verified.** Check github.com/openai/math before redistributing any preprint material. This audit package is licensed CC BY 4.0; the source preprint is not redistributed.
- **Unread sources.** The companion preprint and Tasaki's paper were not in the set and were not read.

## Citation of the source paper

```bibtex
@misc{OAI:A-boundary-field-gap-for-the-spin-one-Heisenberg-chain-September-24-2026,
  author = {{OpenAI}},
  title = {{A boundary-field gap for the spin-one Heisenberg chain}},
  howpublished = {OpenAI Math Release preprint
                  \href{https://github.com/openai/math/blob/main/preprints/A-boundary-field-gap-for-the-spin-one-Heisenberg-chain-September-24-2026/paper.pdf}{OAI:A-boundary-field-gap-for-the-spin-one-Heisenberg-chain-September-24-2026}},
  year = {2026}
}
```

To cite this audit package, use `CITATION.cff`.
