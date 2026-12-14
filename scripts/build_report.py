#!/usr/bin/env python3
"""Builds audit_report.docx in the RBR house style (python-docx).

Usage: python3 build_report.py SRC_DIR OUT_DIR
  SRC_DIR  directory holding the paper's main.tex and section files
  OUT_DIR  package directory (writes audit_report.docx, reads lemma_graph/)

The dependency table is generated from the LaTeX by latex_lemma_graph.py;
everything else is the audit text. Requires python-docx.
"""
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_BREAK
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor, Twips

sys.path.insert(0, str(Path(__file__).parent))
import latex_lemma_graph as llg  # noqa: E402

NAVY, GOLD, LIGHT, MID = "19376D", "B8860B", "E8EEF6", "C9D6E8"
GOLD_L, AMBER, GREEN, RED_L = "FDF3CC", "FFF3CD", "E8F5E9", "FDE8E8"
BODY = "222222"
BANNER = ("All source papers are unrefereed preprints. This audit is automated "
          "triage, not verification of correctness.")
EMAIL = "ambitionmagician@gmail.com"
ETH = "0x8C25164E9234E6A30b8E44485B79c5cE8419cF2B"
FOOT = "Radical Blueprinting Research  •  radicalblueprintingresearch.org  •  ORCID: 0009-0007-1004-0742"


def rgb(h):
    return RGBColor.from_string(h)


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def cell_margins(cell, top=70, bottom=70, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for k, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        e = OxmlElement(f"w:{k}")
        e.set(qn("w:w"), str(v))
        e.set(qn("w:type"), "dxa")
        mar.append(e)
    tcPr.append(mar)


def table_borders(tbl, color="AABBD0", sz=8):
    tblPr = tbl._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for k in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{k}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), str(sz))
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), color)
        b.append(e)
    tblPr.append(b)


def fixed_layout(tbl):
    tblPr = tbl._tbl.tblPr
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblPr.append(lay)


def para_border(p, side, color, sz):
    pPr = p._p.get_or_add_pPr()
    pb = pPr.find(qn("w:pBdr"))
    if pb is None:
        pb = OxmlElement("w:pBdr")
        pPr.append(pb)
    e = OxmlElement(f"w:{side}")
    e.set(qn("w:val"), "single")
    e.set(qn("w:sz"), str(sz))
    e.set(qn("w:space"), "4")
    e.set(qn("w:color"), color)
    pb.append(e)


def run(p, text, size=9.5, bold=False, italic=False, color=BODY, font="Arial"):
    r = p.add_run(text)
    r.font.name = font
    r._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    r._element.rPr.rFonts.set(qn("w:cs"), font)
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    r.font.color.rgb = rgb(color)
    return r


class Report:
    def __init__(self):
        self.doc = Document()
        st = self.doc.styles["Normal"]
        st.font.name = "Arial"
        st.font.size = Pt(9.5)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
        sec = self.doc.sections[0]
        self._page(sec, landscape=False)
        self._header_footer(sec)

    # ---- page setup
    def _page(self, sec, landscape):
        if landscape:
            sec.orientation = WD_ORIENT.LANDSCAPE
            sec.page_width, sec.page_height = Twips(15840), Twips(12240)
            sec.left_margin = sec.right_margin = Twips(1260)
            sec.top_margin = sec.bottom_margin = Twips(1080)
        else:
            sec.orientation = WD_ORIENT.PORTRAIT
            sec.page_width, sec.page_height = Twips(12240), Twips(15840)
            sec.left_margin = sec.right_margin = Twips(1260)
            sec.top_margin = sec.bottom_margin = Twips(1080)
        sec.header_distance = Twips(500)
        sec.footer_distance = Twips(500)

    def _header_footer(self, sec, width=9360):
        sec.header.is_linked_to_previous = False
        sec.footer.is_linked_to_previous = False
        hp = sec.header.paragraphs[0]
        hp.style = self.doc.styles["Normal"]
        hp.text = ""
        hp.paragraph_format.tab_stops.add_tab_stop(Twips(width), WD_TAB_ALIGNMENT.RIGHT)
        run(hp, "RADICAL BLUEPRINTING RESEARCH • PAPER AUDIT: BOUNDARY-FIELD GAP, SPIN-ONE CHAIN",
            7.5, True, color=NAVY)
        run(hp, "\tDr. Brent Allen Jensen", 7.5, color="666666")
        para_border(hp, "bottom", NAVY, 4)
        fp = sec.footer.paragraphs[0]
        fp.style = self.doc.styles["Normal"]
        fp.text = ""
        fp.paragraph_format.tab_stops.add_tab_stop(Twips(width), WD_TAB_ALIGNMENT.RIGHT)
        run(fp, FOOT, 7.5, color="888888")
        run(fp, "\t" + EMAIL, 7.5, color="888888")
        para_border(fp, "top", NAVY, 4)

    def landscape_section(self):
        sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        self._page(sec, True)
        self._header_footer(sec, 12960)
        return sec

    def portrait_section(self):
        sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        self._page(sec, False)
        self._header_footer(sec, 9360)
        return sec

    # ---- text blocks
    def spacing(self, p, before=4, after=5, line=None):
        pf = p.paragraph_format
        pf.space_before, pf.space_after = Pt(before), Pt(after)
        if line:
            pf.line_spacing = line

    def h1(self, text):
        p = self.doc.add_paragraph()
        self.spacing(p, 20, 8)
        run(p, text, 14, True, color=NAVY)
        para_border(p, "bottom", NAVY, 8)
        p.paragraph_format.keep_with_next = True
        return p

    def h2(self, text):
        p = self.doc.add_paragraph()
        self.spacing(p, 14, 6)
        run(p, text, 11, True, color=NAVY)
        p.paragraph_format.keep_with_next = True
        return p

    def h3(self, text):
        p = self.doc.add_paragraph()
        self.spacing(p, 10, 4)
        run(p, text, 10, True, color=GOLD)
        p.paragraph_format.keep_with_next = True
        return p

    def p(self, *parts, before=4, after=5, align=None):
        """parts: str or (str, 'b'|'i'|'bi'|'m')"""
        p = self.doc.add_paragraph()
        self.spacing(p, before, after)
        if align:
            p.alignment = align
        for part in parts:
            if isinstance(part, str):
                run(p, part)
            else:
                t, f = part
                if f == "m":
                    run(p, t, 9, color=NAVY, font="Courier New")
                else:
                    run(p, t, 9.5, bold="b" in f, italic="i" in f,
                        color=NAVY if "b" in f else BODY)
        return p

    def eq(self, text, label=""):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self.spacing(p, 6, 6)
        run(p, text, 9.5, True, color=NAVY, font="Courier New")
        if label:
            run(p, "   " + label, 8, False, True, "777777")
        return p

    def step(self, text):
        p = self.doc.add_paragraph()
        p.paragraph_format.left_indent = Twips(720)
        self.spacing(p, 2, 2)
        run(p, text, 9, color=NAVY, font="Courier New")
        return p

    def bullet(self, prefix, body):
        p = self.doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent, pf.first_line_indent = Twips(540), Twips(-300)
        self.spacing(p, 3, 3)
        run(p, "•  ", 9.5, True, color=GOLD)
        if prefix:
            run(p, prefix + " ", 9.5, True, color=NAVY)
        run(p, body)
        return p

    def pagebreak(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # ---- tables
    def _tbl(self, ncols, widths):
        t = self.doc.add_table(rows=0, cols=ncols)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        fixed_layout(t)
        table_borders(t)
        t._widths = widths
        for i, w in enumerate(widths):
            t.columns[i].width = Twips(w)
        tblPr = t._tbl.tblPr
        tw = tblPr.find(qn("w:tblW"))
        if tw is None:
            tw = OxmlElement("w:tblW")
            tblPr.append(tw)
        tw.set(qn("w:w"), str(sum(widths)))
        tw.set(qn("w:type"), "dxa")
        return t

    def _cell(self, t, row, i, text, size, bold, color, fill, align=None, mono=False):
        c = row.cells[i]
        c.width = Twips(t._widths[i])
        shade(c, fill)
        cell_margins(c)
        c.paragraphs[0].text = ""
        lines = text.split("\n")
        for k, line in enumerate(lines):
            para = c.paragraphs[0] if k == 0 else c.add_paragraph()
            para.paragraph_format.space_before = Pt(0)
            para.paragraph_format.space_after = Pt(1)
            if align:
                para.alignment = align
            run(para, line, size, bold, color=color, font="Courier New" if mono else "Arial")

    def table(self, header, rows, widths, hl=None, mono_cols=(), dark=False, size=8.5):
        assert sum(widths) <= 9400 or sum(widths) > 9400
        t = self._tbl(len(header), widths)
        r = t.add_row()
        # repeat header row
        trPr = r._tr.get_or_add_trPr()
        th = OxmlElement("w:tblHeader")
        th.set(qn("w:val"), "true")
        trPr.append(th)
        for i, h in enumerate(header):
            self._cell(t, r, i, h, 9, True, "FFFFFF" if dark else NAVY, NAVY if dark else MID,
                       WD_ALIGN_PARAGRAPH.CENTER)
        for k, row in enumerate(rows):
            r = t.add_row()
            trPr = r._tr.get_or_add_trPr()
            cs = OxmlElement("w:cantSplit")
            cs.set(qn("w:val"), "true")
            trPr.append(cs)
            fill = "FFFFFF" if k % 2 == 0 else LIGHT
            if hl and k in hl:
                fill = hl[k]
            for i, v in enumerate(row):
                self._cell(t, r, i, v, size, False, NAVY if i in mono_cols else BODY, fill,
                           mono=i in mono_cols)
        sp = self.doc.add_paragraph()
        self.spacing(sp, 0, 4)
        return t

    def callout(self, label, body, left="19376D", right=LIGHT):
        t = self._tbl(2, [1120, 8240])
        r = t.add_row()
        cs = OxmlElement("w:cantSplit")
        cs.set(qn("w:val"), "true")
        r._tr.get_or_add_trPr().append(cs)
        self._cell(t, r, 0, label, 8.5, True, "FFFFFF", left, WD_ALIGN_PARAGRAPH.CENTER)
        r.cells[0].vertical_alignment = 1
        self._cell(t, r, 1, body, 9, False, BODY, right)
        sp = self.doc.add_paragraph()
        self.spacing(sp, 0, 4)

    def abstract_box(self, label, text):
        t = self._tbl(1, [9360])
        r = t.add_row()
        c = r.cells[0]
        c.width = Twips(9360)
        shade(c, LIGHT)
        cell_margins(c, 160, 160, 240, 240)
        c.paragraphs[0].text = ""
        run(c.paragraphs[0], label, 10, True, color=NAVY)
        para = c.add_paragraph()
        para.paragraph_format.space_before = Pt(3)
        run(para, text, 9, color=BODY)
        sp = self.doc.add_paragraph()
        self.spacing(sp, 0, 4)

    def metrics(self, items):
        t = self._tbl(len(items), [9360 // len(items)] * len(items))
        r = t.add_row()
        for i, (label, val) in enumerate(items):
            c = r.cells[i]
            c.width = Twips(t._widths[i])
            shade(c, NAVY)
            cell_margins(c, 100, 100, 100, 100)
            c.paragraphs[0].text = ""
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            run(c.paragraphs[0], label, 8, False, color="DDBB66")
            q = c.add_paragraph()
            q.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run(q, val, 15, True, color="FFFFFF")
        sp = self.doc.add_paragraph()
        self.spacing(sp, 0, 4)


# --------------------------------------------------------------------- data
def short(n):
    if n.kind in llg.STATEMENT_ENVS:
        return n.short()
    return "§" + n.number


TITLES = {
    "Theorem 1.1": "[Main gap bound]", "Lemma 5.2": "[Seed bounds at four lengths]",
    "Proposition 5.3": "[Quadratic continuation]", "Proposition 6.2": "[Purity on a dyadic interval]",
    "Corollary 7.1": "[Local gap and index -1]", "Proposition A.1": "[Two thermal bounds]",
    "Lemma A.2": "[Integer recurrence error]", "Proposition B.1": "[Four variational bounds]",
    "Lemma B.2": "[Contraction formulas]",
}

IMPLICIT = {
    "Lemma 5.2": "Prop 3.4 (rho_0, ell, U)",
    "Proposition 5.3": "Prop 3.4 (u_j recursion), table in Sec 5.2",
    "Proposition 6.2": "Prop 3.4 (r_j^M bound), Prop 2.1",
    "Lemma 6.1": "Prop 2.1 (open-chain identity), Prop 3.4 (sign, fixed line)",
    "Proposition 3.4": "Sec 2.2 (Z_n = Tr X^n, group G)",
    "Proposition A.1": "Prop 2.1, Prop 3.4 (fixed line, lambda_0)",
    "Corollary 7.1": "External: Tasaki 2025 (Thm 3, Def 11, Lemmas 6-8)",
    "Proposition 2.1": "External: companion Prop 3.1",
    "Lemma 4.1": "Prop 3.4 (r_j <= 1)",
}


def build(src, out):
    nodes, edges, label_owner, unresolved, missing = llg.parse(Path(src) / "main.tex")
    used_by = {}
    deps = {}
    for (s, t), e in edges.items():
        deps.setdefault(s, []).append(t)
        used_by.setdefault(t, []).append(s)
    R = Report()
    d = R.doc

    # ------------------------------------------------------------- title block
    p = d.add_paragraph()
    R.spacing(p, 20, 4)
    run(p, "BOUNDARY-FIELD GAP", 32, True, color=NAVY)
    p = d.add_paragraph()
    R.spacing(p, 0, 6)
    run(p, "SPIN-ONE HEISENBERG CHAIN", 24, True, color=NAVY)
    p = d.add_paragraph()
    R.spacing(p, 2, 10)
    run(p, "Audit report: a reading map, a dependency graph and an honest list of what to check first",
        15, True, True, GOLD)
    para_border(p, "bottom", GOLD, 24)
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    R.spacing(p, 6, 2)
    run(p, "Dr. Brent Allen Jensen", 14, True, color=NAVY)
    for line in ("Radical Blueprinting Research",
                 f"ORCID 0009-0007-1004-0742  •  {EMAIL}  •  2026-12-14"):
        p = d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        R.spacing(p, 0, 2)
        run(p, line, 9, color="888888")
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    R.spacing(p, 6, 8)
    run(p, "Source: OpenAI, “A boundary-field gap for the spin-one Heisenberg chain”, "
           "OpenAI Math Release preprint, September 24, 2026 (28 pages).", 9, False, True, "555555")

    R.callout("STATUS", BANNER + " Nothing here declares the proof correct or incorrect. "
              "Items marked “check here first” are places where a human reader's time is "
              "best spent, ranked by how much of the argument rests on them.",
              "856404", AMBER)

    R.abstract_box(
        "PLAIN-LANGUAGE SUMMARY",
        "The preprint studies a chain of an odd number of spin-one magnets (2L+1 sites) that "
        "interact with their neighbours through the ordinary Heisenberg coupling, with a "
        "magnetic field of fixed strength 3/5 acting on the two end sites only. It claims "
        "that the energy needed to excite the chain above its lowest state stays above "
        "log(10)/392, about 0.00587, for every chain with L at least 960, however long. "
        "This is a quantitative form of the Haldane gap statement, in the boundary setting "
        "that Tasaki used to link the gap to a topological index. The proof strategy is: "
        "(1) rewrite thermal partition functions of the physical chain as moments of a "
        "compact operator acting on space-like “histories”; (2) use estimates "
        "from a companion preprint on periodic rings to show one eigenvalue of that operator "
        "dominates; (3) because the end fields break translation invariance, track two "
        "quantities together as temperature and length double, namely how much of the "
        "end-to-end pairing lies outside the leading eigenvector, and how pure the "
        "physical Gibbs distribution is; (4) start these recurrences from finite "
        "computer-checked data on chains of up to 240 sites (variational energies) and at "
        "most 6 sites (thermal traces); (5) show the defects then shrink doubly "
        "exponentially, which forces a gap. A corollary applies Tasaki's index theorem "
        "to conclude index -1 for every subsequential infinite-volume limit.")

    R.metrics([("THEOREM-LIKE ITEMS", "18"), ("SHIPPED SCRIPTS", "3 / 3 run"),
               ("INDEPENDENT CHECKS", "see Sec. 6"), ("COMPANION PAPER IN SET", "no")])

    R.h1("1. The claim in exact form")
    R.p("Notation follows the preprint (spin-one matrices with S² = 2, unit bilinear "
        "coupling, no bond between the two end sites). Section references are to the preprint.")
    R.eq("H_L(h) = Σ_{j=-L}^{L-1} S_j·S_{j+1}  −  h (Sᶟ_{-L} + Sᶟ_{L})", "(1.1) target Hamiltonian")
    R.eq("E₁(L, 3/5) − E₀(L, 3/5)  >  log(10)/392   for every integer L ≥ 960", "Theorem 1.1")
    R.step("log(10)/392 = 0.0058739...   (computed, see independent_checks.py)")
    R.step("n = 2L+1 ≥ 1921 > M₅ = 1920;  b₅ = 392 = (49/4)·2⁵")
    R.p("The proof of Theorem 1.1 is the last step of a chain through Sections 2 to 6 and "
        "Appendices A and B. Corollary 7.1 then needs an external theorem of Tasaki, so the "
        "topological conclusion is conditional on that import in addition to Theorem 1.1.")

    R.h1("2. Proof strategy, step by step")
    for pre, body in [
        ("Step 1 (Sec 2).", "Transfer representation. The physical partition function Y_n(b) of the "
         "open chain with opposite end fields equals <v_b, X_b^n v_b> for a compact self-adjoint "
         "operator X_b on a space of ordered bond histories; the same-field chain uses a rotated "
         "right boundary vector (Prop 2.1). The operator itself comes from the companion preprint."),
        ("Step 2 (Sec 3).", "Periodic concentration. From finite inputs of the companion paper at "
         "b₀ = 49/4, derive a unique positive leading eigenvalue for each X_{b_j} (b_j = 2^j b₀), "
         "residual ratios rho_j, purity defects u_j with u_{j+1} = 6 u_j², and lambda-ratios r_j (Prop 3.4)."),
        ("Step 3 (Sec 4).", "Boundary recurrence. The boundary vector changes with temperature, so "
         "track the residual fraction e_k(j) of the boundary moment and the physical purity A(m,j) "
         "together (Lemma 4.1, Prop 4.2)."),
        ("Step 4 (Sec 5, Apps A, B).", "Finite initialization: four variational energy bounds "
         "(m = 34, 78, 142, 240), two short-chain thermal moments, and a rounded table carrying the defects "
         "to level j = 5 where all are below 0.01; then x_{j+1} = 10 x_j² (Prop 5.3)."),
        ("Step 5 (Sec 6).", "Odd lengths. The leading spatial line is fixed by the rotation group, so a single "
         "concentrated even moment controls the signed same-field pairing at every longer length, "
         "giving purity >= 1 - 4 x_j on [M_j, 2M_j] (Lemma 6.1, Prop 6.2) and hence the gap (proof of Thm 1.1)."),
        ("Step 6 (Sec 7).", "Apply Tasaki's index theorem to boundary-selected limit states (Cor 7.1)."),
    ]:
        R.bullet(pre, body)

    # ------------------------------------------------------------- dependency table
    R.h1("3. Lemma and section dependency graph")
    R.p("Table 3.1 is generated by the shared parser latex_lemma_graph.py from the paper's LaTeX "
        "cross-references (\\ref, \\eqref). It records where the author wrote a reference. "
        "Column 4 adds dependencies noticed on reading that the author used without writing a "
        "cross-reference; these are reader additions and were not produced by the parser. "
        "A section symbol means a reference into the displayed equations or definitions of that "
        "section's text rather than into a numbered statement. Titles in square brackets are "
        "short labels added by this audit for statements the author left untitled.")
    R.p(("Reading the table. ", "b"),
        "The logical spine runs Prop 3.3 (imported finite inputs) to Prop 3.4 to Prop 4.2 to Prop 5.3 "
        "to Prop 6.2 to Thm 1.1. Appendices A and B feed Prop 5.1, which seeds Prop 4.2 at j = 2. "
        "Prop 2.1 is referenced by few items explicitly but sits under every statement about X_b. "
        "Limits of the parse: 61 reference edges among 44 nodes; the parser cannot see "
        "uncited use of a result, and it treats every reference as a dependency.")
    rows = []
    for n in nodes.values():
        if n.kind not in llg.STATEMENT_ENVS:
            continue
        dp = sorted(set(short(nodes[t]) for t in deps.get(n.id, [])),
                    key=lambda s: s)
        # keep order of appearance
        dp = []
        for t in sorted(deps.get(n.id, []), key=lambda i: nodes[i].order):
            s = short(nodes[t])
            if s not in dp:
                dp.append(s)
        ub = []
        for t in sorted(used_by.get(n.id, []), key=lambda i: nodes[i].order):
            if nodes[t].kind in llg.STATEMENT_ENVS:
                s = short(nodes[t])
            else:
                s = "§" + nodes[t].number
            if s not in ub:
                ub.append(s)
        rows.append([n.short(), n.title or TITLES.get(n.id, "(untitled)"), ", ".join(dp) or "-",
                     IMPLICIT.get(n.id, "-"), ", ".join(ub) or "-"])
    hl = {i: GOLD_L for i, r in enumerate(rows) if r[0] in ("Thm 1.1", "Cor 7.1")}
    R.table(["Item", "Title", "Explicit refs (parsed)", "Added on reading", "Referenced by"],
            rows, [950, 1900, 2200, 2310, 2000], hl=hl)
    R.landscape_section()
    R.h2("Figure 3.1. Reference graph (arrow from A to B: A refers to B)")
    d.add_picture(str(Path(out) / "lemma_graph" / "lemma_graph.png"), height=Inches(5.5))
    d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    R.p("Columns are the longest chain of references below each node. Grey boxes are section "
        "text (definitions and displayed equations outside theorem environments). Gold border: "
        "the two headline statements. Generated by: python3 scripts/latex_lemma_graph.py main.tex "
        "--out lemma_graph", before=2)
    R.portrait_section()

    # ------------------------------------------------------------- imports
    R.h1("4. Imported results table")
    R.p("Each external result the argument needs, what the preprint needs from it, where it is used, "
        "and whether the scope stated in the preprint visibly covers the use. “Cannot tell” "
        "means the cited source is not part of this set and was not read. Locators are copied from "
        "the preprint's own citations; the Tasaki numbering follows the arXiv v4 numbering the "
        "preprint says it uses.")
    imp = [
        ["Companion preprint [16], Prop 3.1",
         "Spatial transfer operator X_b on histories; Z_n(b) = Tr X_b^n for n >= 4; "
         "sum |mu_i|^k finite for k >= 2. Needs: spin normalization, unit coupling and energy shift "
         "a = 700741/500000 per site identical to this paper.",
         "Sec 2.2 (eq 2.9); Prop 2.1; Prop 3.4 (sign argument uses odd n >= 5); App A.1",
         "Cannot tell. Preprint states the normalization matches. Whether Tr X^n = Z_n is stated for odd n "
         "is not visible; the companion is described as treating even rings."],
        ["Companion preprint [16], Cor 5.6 (an intermediate row, not only the conclusion)",
         "At b0 = 49/4: eigenvalue list splits into J and 3 copies of N; absolute eigenvalues <= U, V; "
         "twelfth-power sums <= m_J, m_N; an eigenvalue in J above ell; "
         "1 - S(72, b1) <= 0.0604996; periodic shifted ground energies negative at 72 and 120 sites.",
         "Prop 3.3, then every later estimate (Prop 3.4, Lemma 5.2, Props 4.2, 5.3, 6.2, Thm 1.1)",
         "Cannot tell. Numerical constants ell = .999, U = 1.00139, V = .872, m_J, m_N were not "
         "re-derived. The preprint itself flags use of an intermediate row: confirm it is stated there."],
        ["Companion preprint [16], Lemma 4.2",
         "Coupled update of two periodic purities.", "Lemma 3.2",
         "Covered. A proof is included in the preprint and was read; short and exact."],
        ["Companion preprint [16], section on two variational inputs",
         "Bulk integer matrices for the matrix-product trial vector.", "App B.1",
         "Covered by explicit data. Tables 1 to 3 of App B give all entries; no import is needed "
         "and the trial script rebuilds them."],
        ["Tasaki, PRL 134, 076602 (arXiv:2407.17041v4), Lemma 1",
         "Unique ground state of the odd open chain with equal positive end fields, for all L >= 1, "
         "h > 0; total S^z of the ground state equals 1.",
         "Sec 1, Sec 7 (sign of the twist expectation)",
         "Cannot tell from this set. Sanity check: exact diagonalisation for L = 1 to 4 gave a simple "
         "ground state with S^z = 1 for the Hamiltonian as written here."],
        ["Tasaki 2025, Assumption 2, Theorem 3, End Matter eq (27), Definition 11",
         "Needs: that Hamiltonian; a gap >= gamma for all L >= L_0 at one fixed h > 0; then index -1 for "
         "locally unique gapped ground states, in the subsequential-limit reading of the End Matter.",
         "Cor 7.1 (Sec 7)",
         "Partly visible. Preprint states Assumption 2 holds with h = 3/5, L_0 = 960, gamma = log(10)/392. "
         "The End Matter reading and exact hypotheses of Thm 3 need checking against the source."],
        ["Tasaki 2025, Lemmas 6 to 8, eqs (10)-(13), (17)-(18), Corollary 4",
         "Twist convention and the bound -1 <= omega_L(U_eps) <= -sqrt(1 - 4(pi+eps)eps/gamma).",
         "Proof of Cor 7.1", "Cannot tell. Constants in the displayed bound should be compared with the source."],
        ["Aizenman and Nachtergaele 1994, Sec 2.2, eqs (2.10)-(2.12) (arXiv v1)",
         "Time-ordered (Poisson) bond expansion.", "Sec 2 framing",
         "Low dependence. The preprint says it proves the boundary identity directly (Prop 2.1)."],
        ["Fox and Glynn 1988, proof of Prop 1",
         "Coefficient l1 error of a truncated, renormalized Poisson expansion.",
         "Lemma A.2 (error of the integer recurrence)",
         "Partly visible. Applied to powers of a contraction. The tail number R = 49^193/193!/(1-49/194) "
         "and the final error budget were recomputed exactly (Sec. 6)."],
        ["Perez-Garcia et al 2007, Sec 3.1, eq (11)",
         "Open-boundary matrix-product form.", "App B.1 (definition of trial vector)",
         "Covered. Used to define a vector; the variational bound holds for any nonzero vector."],
        ["Fannes, Nachtergaele, Werner 1992; Lemm and Mozgunov 2019",
         "Context for finitely correlated states; finite-size gap criteria.", "Sec 1 only",
         "No logical use found."],
        ["Uncited standard tools",
         "Spectral theorem for compact self-adjoint (Hilbert-Schmidt) operators; variational principle; "
         "Cauchy-Schwarz; Fubini or Tonelli for the absolute-convergence regrouping; "
         "convexity argument for the residual-moment cap D(k); compactness and a diagonal argument "
         "for local limits.", "Throughout", "Standard; no scope concern noted."],
        ["Historical and topological references (Haldane, AKLT, White-Huse, den Nijs-Rommelse, "
         "Kennedy-Tasaki, Pollmann et al, Ogata, Tasaki 2018, Nakamura-Todo, Fuji et al, Lieb-Schultz-Mattis)",
         "Context and comparison of diagnostics.", "Sec 1 only", "No logical use found."],
    ]
    hl = {1: AMBER, 5: AMBER}
    R.table(["Source and item", "Hypotheses needed from it", "Where used", "Scope visibly covered?"],
            imp, [1800, 3100, 1800, 2660], hl=hl, size=8)

    # ------------------------------------------------------------- constants
    R.h1("5. Constants, parameters and quantifier-order tracker")
    R.h2("5.1 Absolute constants fixed at the start")
    const = [
        ["h", "3/5", "(2.1)", "Single end field; fixed before every limit."],
        ["a", "700741/500000", "(2.1)", "Per-site energy shift; must equal the companion's shift."],
        ["b0, b_j", "49/4, 2^j b0", "(2.1)", "b_5 = 392 gives the 392 in the theorem."],
        ["ell, U, V", ".999, 1.00139, .872", "(3.2)", "Imported. Bounds on J and N spectra at b0."],
        ["m_J, m_N", "1.0657205, .2783155", "(3.2)", "Imported. Twelfth-power sums of J and N."],
        ["u_2, u_{j+1}", ".052, 6 u_j^2", "(3.4)", "Spatial and physical purity defects, j >= 2."],
        ["n_j, M_j", "120 · 2^(j-2), 2 n_j", "(3.4)", "Section 4 re-states M_j = 240 · 2^(j-2)."],
        ["k_2, k_{j+1}", "142, M_j", "(4.5)", "Reference lengths for the boundary residual."],
        ["alpha", ".4042", "Prop 5.1", "Variational energy level for m = 34, 78, 142, 240."],
        ["P_*", "x^3 - .14x^2 - .18x", "Prop 5.1", "Polynomial weight in the leading-overlap bound."],
        ["x_j", "10^(-1-2^(j-5)), j >= 5", "Prop 5.3", "Common defect bound after hand-off at j = 5."],
        ["L_0, gamma*", "960, log(10)/392", "Thm 1.1", "Output constants."],
    ]
    R.table(["Symbol", "Value", "Defined", "Role and note"], const, [1300, 2300, 1100, 4660], mono_cols=(1,))
    R.h2("5.2 The scale ladder (computed from the formulas above)")
    R.table(["j", "b_j", "n_j", "M_j = 2 n_j", "k_j", "u_j", "bound used"],
            [["0", "12.25", "-", "-", "-", "-", "rho_0 < .874"],
             ["1", "24.5", "-", "-", "-", "-", "rho_1 < .9525"],
             ["2", "49", "120", "240", "142", ".052", "E_2 = .14, eta_2 = .21"],
             ["3", "98", "240", "480", "240", ".016224", "E_3 = .12, eta_3 = .155"],
             ["4", "196", "480", "960", "480", ".00157931", "E_4 = .016, eta_4 = .026"],
             ["5", "392", "960", "1920", "960", ".0000149653", "x_5 = .01 (hand-off)"],
             ["6", "784", "1920", "3840", "1920", "1.3438e-9", "x_6 = 1e-3"],
             ["7", "1568", "3840", "7680", "3840", "1.0834e-17", "x_7 = 1e-5"],
             ["8", "3136", "7680", "15360", "7680", "7.04e-34", "x_8 = 1e-9"]],
            [500, 900, 900, 1300, 900, 1700, 3160], mono_cols=(1, 2, 3, 4, 5))
    R.h2("5.3 Quantifier order")
    R.p("Reading order of choices, from outermost to innermost. A fixed constant may not secretly "
        "depend on a later quantified variable.")
    for s in [
        "FIX (absolute): h, a, b0, ell, U, V, m_J, m_N, alpha, P_*, u_2 = .052, k_2 = 142.",
        "FOR ALL j >= 0: lambda_j = ||X_{b_j}|| is a simple positive eigenvalue; rho_j defined.   [Prop 3.4]",
        "FOR ALL j >= 2: n_j, M_j, u_j with u_{j+1} = 6 u_j^2; purities 1 - S, 1 - T <= u_j.   [Prop 3.4]",
        "FOR m in {34, 78, 142, 240}: E_0(H_m^opp) + a m < alpha.   [Prop B.1, finite]",
        "FOR j = 2, 3, 4 (finite): E_{j+1}, eta_{j+1} from F and f with rounded inputs.   [Sec 5.2, finite]",
        "HAND-OFF at j = 5: u_5, E_5, eta_5 <= x_5 = .01.   [Prop 5.3 base case]",
        "FOR ALL j >= 5: u_j, e_{k_j}(j), 1 - A(M_j, j) <= x_j = 10^(-1-2^(j-5)).   [Prop 5.3]",
        "FOR ALL j >= 5 AND ALL integers n in [M_j, 2 M_j]: Y_s(b_{j+1})/Y_s(b_j)^2 >= 1 - 4 x_j.   [Prop 6.2]",
        "FOR ALL odd n >= 1921 (L >= 960): E_1 - E_0 > log(10)/392.   [proof of Thm 1.1]",
    ]:
        R.step(s)
    R.callout("NOTE",
              "The gap is obtained at inverse temperature b_j = 392 · 2^(j-5), which depends on the "
              "interval index j, while the output constant 392 is fixed. Each odd n lies in some "
              "[M_j, 2 M_j]; consecutive intervals overlap at their endpoints, so every n >= 1920 is "
              "covered. The rounded table in Sec 5.2 uses displayed rounded E_{j+1} when computing "
              "eta_{j+1}, as the preprint states. These points were re-checked with exact rational arithmetic.")

    # ------------------------------------------------------------- computations
    R.h1("6. What was run and what happened")
    R.p("Environment: Python 3.11.2 (Linux), NumPy 2.4.6, SciPy 1.17.1, assertions enabled, fresh "
        "output directory. The three shipped programs were run exactly as the verification README says.")
    R.table(["Program", "Exit", "Final message (as printed)", "Time"],
            [["scalar_checks.py", "0", "PASS: 67 exact scalar comparisons and equalities; no floating-point premise", "0.2 s"],
             ["trial_verify.py", "0", "All four printed certificates and five independent physical-space comparisons passed.", "2.8 s"],
             ["thermal_certificate_check.py", "0", "All 15 exact recurrences and both thermal conclusions certified.", "5.1 s"]],
            [2300, 700, 5460, 900], mono_cols=(0,), hl={0: GREEN, 1: GREEN, 2: GREEN})
    R.h3("Stored-certificate comparison")
    R.p("The three trial files were byte-identical to the stored ones. The scalar and thermal certificates "
        "contained identical certificate data. The comparison snippet in the verification README, run "
        "verbatim, stopped with a nonzero exit on the scalar file, because that file also records the "
        "Python version and platform strings, which the README does not list as allowed differences. "
        "The thermal file differs in its recorded numpy, scipy and platform strings in the same way. "
        "Ignoring those metadata fields as well as the listed timing fields, every certificate entry "
        "matched. This is a documentation gap in the snippet, not a mismatch of certificate data.")
    R.callout("SCOPE",
              "Provenance note: the headers of the three programs say they are fresh implementations "
              "written from the printed text, not recovered historical programs. A byte match shows the "
              "shipped JSON files are what these programs produce from the printed specification. It does "
              "not show that the specification is the right object; that rests on the proof text.",
              "856404", AMBER)
    R.h3("Independent re-checks written for this audit (scripts/independent_checks.py)")
    R.table(["Group", "What it does", "Result"],
            [["A. Exact rational", "Re-types F, f, d, G from the text. Checks the constants of Prop 3.4 and Prop 5.3 "
              "(G(.052) < 5.583; endpoint values 42430000/6792093 and 3645000/1495729), the three rounded "
              "steps of the table in Sec 5.2, the hand-off at j = 5, x_j and the final inequality for j = 5 to 12, "
              "and the Poisson tail and error budget of Lemma A.2.", "all PASS"],
             ["B. Dense float64", "Diagonalises the 15 short-chain Hamiltonians H_{n,g} (n = 2..6) and compares "
              "the thermal traces with the printed integer table (relative agreement 1e-9 or better), "
              "the I(n) centers, the polynomial value .003744, and the contraction bounds for A.", "all PASS"],
             ["C. Small chains", "Sparse diagonalisation of H_L(3/5), L = 1 to 4: ground state simple, total S^z = 1, "
              "gap 0.86, 0.72, 0.64, 0.58 (far above log(10)/392). Checks sign and normalization conventions only.",
              "all PASS"]],
            [1600, 6360, 1400], hl={0: GREEN, 1: GREEN, 2: GREEN})
    R.p(("What the computations do not cover. ", "b"),
        "None of the programs touches the transfer operator X_b, the companion preprint's inputs, the "
        "analytic induction for general j, Tasaki's theorem, or the claim at L >= 960. Group B "
        "recomputes finite physical traces by a different method; it does not test Prop 2.1, the "
        "identity linking those traces to the spatial operator.")

    # ------------------------------------------------------------- obligations
    R.h1("7. Open proof obligations: check here first")
    R.p("Ranked by how much of the argument rests on the item and how little of it is covered by anything "
        "that ran. Rank 1 is where a human reader's time is best spent first. This is triage; a low rank "
        "does not mean an item was verified.")
    ob = [
        ["1", "Companion-paper inputs (Prop 3.3 and Prop 3.1, Cor 5.6 of [16])",
         "Every later bound inherits the constants ell, U, V, m_J, m_N, the row 1 - S(72, b1) <= .0604996 and "
         "the negative periodic ground energies. Confirm they appear in the companion as stated (the preprint "
         "uses an intermediate row), that the shift a and normalization agree, and that Z_n = Tr X^n is "
         "available for odd n >= 5, which the sign argument in Prop 3.4 uses.",
         "Not in this set; no script covers it."],
        ["2", "Open-chain transfer identity, Prop 2.1",
         "Phases of v_b, the order of matrices in the kernel, the sign change under U_P, the regrouping of "
         "interleavings and the absolute-convergence bound. It is the only bridge between physical traces "
         "(App A) and spatial quantities (c_0, lambda_0, B_k).",
         "Group B tests the physical side only."],
        ["3", "Tasaki import, Cor 7.1",
         "Match the numbering and hypotheses of Lemma 1, Assumption 2, Theorem 3, End Matter eq (27), "
         "Definition 11 and Lemmas 6 to 8 (arXiv v4 numbering versus the journal), and the constant in the "
         "twist bound. Note the strict gap inequality becomes a non-strict one in the limit.",
         "Not in this set."],
        ["4", "Link from finite thermal data to c_0 P_*(lambda_0)^2 (App A.1, eq A.5)",
         "Averaging over the 12-element rotation group, the orbit count (six signed axes, four perpendicular "
         "equivalent by global z rotation) and the polynomial identity with I(2)..I(6). Relies on Prop 2.1 "
         "and on G fixing the leading line.",
         "Arithmetic reproduced (Group B); logic not."],
        ["5", "Sign and symmetry argument in Prop 3.4",
         "Uniqueness of the maximal-modulus eigenvalue, why it is positive (odd-n positivity of Z_n), "
         "and why the order-3 rotation acts trivially.", "Read; not tested numerically."],
        ["6", "Hand-off bookkeeping (Sec 5.2, Prop 5.3)",
         "Rounded entries E_j, eta_j, the exponent (M_j - k_j)/M_j, and the switch from the table to the "
         "x_j recursion at j = 5.", "Re-checked exactly (Group A); consistency of the definitions of M_j "
         "across Sec 3 and Sec 4 is a reading check."],
        ["7", "Lemma 5.2 monotonicity and the e^.132 comparison",
         "Claim that x^m / P_*(x)^2 increases for m > 8 on [ell, U]; algebra reproduced by hand "
         "(4P_* - x P_*' = x(x^2 - .28x - .54) > 0 there).", "Read; scalar script covers constants."],
        ["8", "Lemma A.2 error budget and the integer-width argument",
         "Frobenius error below 2e-10 and the use of 64-bit integers in the thermal script "
         "(bounds are asserted at run time).", "Re-checked exactly (Group A); script asserts hold."],
    ]
    R.table(["Rank", "Place to look", "What to check", "Coverage so far"], ob,
            [750, 2150, 4500, 1960], hl={0: RED_L, 1: RED_L, 2: RED_L}, size=8)

    # ------------------------------------------------------------- software
    R.h1("8. Software prospects")
    R.p("Labels follow the audit brief. Nothing here is a commercial claim.")
    R.table(["Label", "Candidate", "Honest note"],
            [["VERIFIER", "Exact-rational side-condition checker (the pattern of scalar_checks.py)",
              "Narrow but reusable: many analytic proofs end in a list of numeric inequalities. A generic tool "
              "would take a list of inequalities and report each with exact arithmetic."],
             ["TOOLING", "Shared LaTeX lemma-graph parser (this package)",
              "Works on any LaTeX source with labels. Limits: textual references only."],
             ["BENCHMARK", "The 15 thermal certificates and 4 trial contractions",
              "Small fixed test cases with exact expected integers for certified matrix-exponential traces "
              "and matrix-product-state energy contraction."],
             ["EDUCATION", "The purity-squaring recursion (Lemma 3.1 and Prop 5.3)",
              "A compact worked example of an argument that bootstraps a defect from 0.05 to doubly "
              "exponential decay."],
             ["ENGINE", "Certified thermal traces for short spin chains",
              "Possible but limited to a few sites (matrix size 3^n); no evidence of demand."],
             ["none", "The analytic proof itself", "No direct software prospect."]],
            [1350, 2900, 5110])

    # ------------------------------------------------------------- coverage
    R.h1("9. Reading coverage, licence and what was not verified")
    R.h2("Reading coverage")
    R.bullet("Read in full, line by line (LaTeX source):", "main.tex, history, transfer, periodic, boundary, "
             "initialization, conclusion, topology, thermal appendix and trials appendix. Sections 3 to 6 and "
             "the two appendices were followed at the level of recomputing the displayed algebra where cheap.")
    R.bullet("Skimmed:", "the compiled PDF (extracted text only; used to confirm that theorem numbering "
             "matches the parser output and to read the bibliography; pages were not inspected visually); "
             "the three verification programs (headers, constants and final checks, not every line); "
             "the JSON certificates (keys and provenance fields, not entries).")
    R.bullet("Not read:", "the companion preprint, Tasaki's paper, every other cited work, and any bibliography "
             "file (none is in the set).")
    R.h2("What was not verified")
    for s in ["The truth or falsity of Theorem 1.1 or Corollary 7.1. This audit takes no position.",
              "Any statement imported from the companion preprint or from Tasaki (Sec 4).",
              "Prop 2.1 and the passage from the transfer operator to physical quantities.",
              "The analytic induction for all j >= 5, beyond reproducing its arithmetic.",
              "The shipped JSON entries line by line; they were compared by byte or data equality only."]:
        R.bullet("", s)
    R.h2("Licence of the source repository")
    R.callout("STATUS",
              "Not verified. No repository access was available beyond the uploaded files, which include no "
              "licence file. Please check github.com/openai/math before redistributing anything from the "
              "preprint. This package therefore contains no paper text beyond short paraphrase, no copy of the "
              "paper's verification programs, and no copy of its LaTeX or PDF. Scripts take the source path "
              "as an argument.", "856404", AMBER)

    # closing
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    R.spacing(p, 18, 10)
    run(p, "Every report produced under the Radical Blueprinting Research banner carries the same "
           "visual identity: navy and gold, Arial and Courier New, mathematics without abbreviation, "
           "and honesty without compromise.", 10, False, True, NAVY)
    para_border(p, "top", NAVY, 24)
    para_border(p, "bottom", NAVY, 24)
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run(p, FOOT, 8, color="888888")
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run(p, f"{EMAIL}  •  ETH/EVM: {ETH}", 7.5, color="666666", font="Courier New")

    d.core_properties.title = "Audit: A boundary-field gap for the spin-one Heisenberg chain"
    d.core_properties.author = "Dr. Brent Allen Jensen, Radical Blueprinting Research"
    out_path = Path(out) / "audit_report.docx"
    d.save(out_path)
    print("wrote", out_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
