# Reading a 28-page spin-chain preprint: a triage audit

*All source papers are unrefereed preprints. This audit is automated triage, not verification of correctness.*

I am working through the OpenAI Math Release preprints, one set at a time, and publishing a reading map for each. This one is "A boundary-field gap for the spin-one Heisenberg chain" (September 24, 2026). The map is not a verdict. It tells a human reader where to spend time first.

## What the preprint claims

Take a chain of an odd number of spin-one magnets, 2L+1 sites, with ordinary Heisenberg coupling between neighbours and a magnetic field of strength 3/5 on the two end sites only. The preprint claims that the energy gap above the lowest state stays above log(10)/392, about 0.0059, for every L of at least 960. That is a quantitative version of the Haldane gap, set up the way Tasaki used it to connect the gap to a topological index. A corollary then applies Tasaki's theorem to conclude index -1 for boundary-selected limit states.

## How the argument is built

The thermal partition function of the physical chain is rewritten as a moment of a compact operator acting on space-like histories. Estimates from a companion preprint on periodic rings show one eigenvalue dominates. Because the end fields break translation invariance, the proof tracks two numbers together while length and temperature double: how much of the end-to-end pairing lies outside the leading eigenvector, and how pure the physical Gibbs distribution is. Both are started from finite computer-checked data (variational energies on chains up to 240 sites, thermal traces on at most 6 sites) and then shrink doubly exponentially, which forces a gap.

## What I did

I read all the LaTeX sections, built a parser that turns the cross-references into a dependency graph (18 theorem-like items, 61 reference edges), and tabulated every imported result with the hypotheses it needs and where it is used. I also ran the three verification programs that ship with the preprint, as its README describes: all three exited cleanly, and the stored certificates matched. One note: the README's comparison snippet fails as written on a fresh machine because the certificates also record Python and platform strings that the snippet does not allow to differ. The certificate data themselves matched.

Then I wrote independent checks. They redo the closing algebra in exact rational arithmetic, recompute the fifteen short-chain thermal traces by dense diagonalisation (a different method from the preprint's integer recurrence; agreement to about nine digits), and diagonalise small chains with the same Hamiltonian to check conventions. All passed.

## Where I would look first

1. **The companion paper's inputs.** Every later estimate inherits numerical constants and a table row from a separate periodic-chain preprint that was not in this set. I did not read it.
2. **The open-chain transfer identity (Prop 2.1).** It is the only bridge between the finite physical traces and the spatial operator. No script tests it.
3. **The Tasaki import.** The topological corollary depends on specific numbered results in another paper, including an end-matter reading of a subsequential limit.

## What this does not show

Passing finite checks does not verify an analytic proof. The scripts cover finite certificates and closing arithmetic, not the induction for all scales, not the imports, and not the claim at L of 960 and above. I did not verify the licence of the source repository, so the package contains no copy of the preprint.

## Who might use the tooling

The lemma-graph parser works on any LaTeX source with labels and is released with the package. The exact-rational checker pattern could be generalised into a tool that reports each numeric side condition of a proof with its margin. There is no direct software prospect in the analytic argument itself.

The full report, scripts and metadata are in the package linked below.

Full audit — free:
Zenodo: https://doi.org/10.5281/zenodo.25205669
GitHub: https://github.com/ambitionmagician/rbr-boundary-field-gap-audit
