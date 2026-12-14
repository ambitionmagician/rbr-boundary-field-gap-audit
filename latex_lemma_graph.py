#!/usr/bin/env python3
"""A small, reusable LaTeX lemma dependency graph builder.

It resolves \\input and \\include, reads \\newtheorem declarations (shared
counters and the [section] option included), captures labels, attributes
\\ref, \\eqref, \\autoref and \\cref to the enclosing environment, and renders
the graph as JSON, Mermaid, Graphviz DOT or a fixed-width table.

CLI:
    python3 latex_lemma_graph.py --root fixtures/sample.tex --format json --out out.json
    python3 latex_lemma_graph.py --manual data/dependency_manual.json --format table
"""

from __future__ import annotations

import argparse
import bisect
import json
import re
import sys
from pathlib import Path

REF_RE = re.compile(r"\\(?:ref|eqref|autoref|cref|Cref)\{([^}]*)\}")
LABEL_RE = re.compile(r"\\label\{([^}]*)\}")
BEGIN_RE = re.compile(r"\\begin\{([A-Za-z]+)\}")
SECTION_RE = re.compile(r"\\section\*?(?:\[[^\]]*\])?\{([^}]*)\}")
NEWTHEOREM_RE = re.compile(
    r"\\newtheorem\{([A-Za-z]+)\}(?:\[([A-Za-z]+)\])?\{([^}]*)\}(?:\[([A-Za-z]+)\])?")
INPUT_RE = re.compile(r"\\(?:input|include)\{([^}]*)\}")


def _expand(path: Path, stack=None):
    """Return a list of (file, lineno, text) with inputs inlined."""
    stack = stack or []
    if path in stack:
        return []
    stack = stack + [path]
    out = []
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return out
    for i, line in enumerate(lines, 1):
        m = INPUT_RE.search(line)
        if m and line.strip().startswith("\\"):
            target = path.parent / (m.group(1).strip() + ".tex")
            if not target.exists():
                target = path.parent / m.group(1).strip()
            out.extend(_expand(target, stack))
        else:
            out.append((str(path), i, line))
    return out


def _offset_map(expanded):
    text_parts = []
    starts = []
    pos = 0
    for fname, lineno, line in expanded:
        starts.append((pos, fname, lineno))
        text_parts.append(line)
        pos += len(line) + 1
    return "\n".join(text_parts), starts


def _locate(starts, offset):
    idx = bisect.bisect_right([s[0] for s in starts], offset) - 1
    if idx < 0:
        idx = 0
    return starts[idx][1], starts[idx][2]


def parse_tex(root: Path):
    expanded = _expand(root)
    text, starts = _offset_map(expanded)

    defs = {}
    for m in NEWTHEOREM_RE.finditer(text):
        env, shared, title, within = m.group(1), m.group(2), m.group(3), m.group(4)
        counter = shared or env
        defs[env] = {"title": title.strip(), "counter": counter,
                     "within": within is not None}

    events = []
    for m in SECTION_RE.finditer(text):
        events.append((m.start(), "section", m.group(1).strip()))
    for m in BEGIN_RE.finditer(text):
        env = m.group(1)
        if env not in defs:
            continue
        end_tag = "\\end{%s}" % env
        end = text.find(end_tag, m.end())
        if end < 0:
            continue
        body = text[m.end():end]
        events.append((m.start(), "env", {"env": env, "body": body,
                                          "offset": m.start()}))
    events.sort(key=lambda e: e[0])

    counters = {}
    counter_within = {}
    for d in defs.values():
        counter_within[d["counter"]] = counter_within.get(d["counter"], False) or d["within"]
    section_no = 0
    nodes = []
    for offset, kind, data in events:
        if kind == "section":
            section_no += 1
            for c, within in counter_within.items():
                if within:
                    counters[c] = 0
            continue
        env = data["env"]
        d = defs[env]
        c = d["counter"]
        counters[c] = counters.get(c, 0) + 1
        number = ("%d.%d" % (section_no, counters[c])) if counter_within[c] else str(counters[c])
        body = data["body"]
        title = None
        tm = re.match(r"\s*\[([^\]]*)\]", body)
        if tm:
            title = tm.group(1).strip()
        lm = LABEL_RE.search(body)
        label = lm.group(1).strip() if lm else None
        fname, lineno = _locate(starts, offset)
        refs = []
        for rm in REF_RE.finditer(body):
            for part in rm.group(1).split(","):
                key = part.strip()
                if key:
                    refs.append(key)
        nodes.append({
            "id": label or "%s@%s:%d" % (env, fname, lineno),
            "type": env,
            "number": number,
            "label": label,
            "title": title,
            "file": fname,
            "line": lineno,
            "refs": refs,
        })
    return nodes


def build_graph(nodes):
    by_label = {n["label"]: n for n in nodes if n["label"]}
    edges = []
    dangling = []
    for n in nodes:
        seen = set()
        for key in n["refs"]:
            if key in by_label:
                tgt = by_label[key]["id"]
                if tgt != n["id"] and (n["id"], tgt) not in seen:
                    seen.add((n["id"], tgt))
                    edges.append({"source": n["id"], "target": tgt})
            else:
                dangling.append({"source": n["id"], "missing": key})
    return edges, dangling


def _adj(nodes, edges):
    adj = {n["id"]: [] for n in nodes}
    for e in edges:
        adj.setdefault(e["source"], []).append(e["target"])
    return adj


def _reach(adj, start):
    seen = set()
    stack = list(adj.get(start, []))
    while stack:
        v = stack.pop()
        if v in seen:
            continue
        seen.add(v)
        stack.extend(adj.get(v, []))
    seen.discard(start)
    return seen


def _tarjan(nodes, adj):
    index = {}
    low = {}
    onstack = {}
    stack = []
    result = []
    counter = [0]
    sys.setrecursionlimit(10000)

    def strong(v):
        index[v] = low[v] = counter[0]
        counter[0] += 1
        stack.append(v)
        onstack[v] = True
        for w in adj.get(v, []):
            if w not in index:
                strong(w)
                low[v] = min(low[v], low[w])
            elif onstack.get(w):
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                onstack[w] = False
                comp.append(w)
                if w == v:
                    break
            result.append(comp)

    for n in nodes:
        if n["id"] not in index:
            strong(n["id"])
    cycles = [c for c in result if len(c) > 1]
    return cycles


def analyse(nodes, edges):
    adj = _adj(nodes, edges)
    indeg = {n["id"]: 0 for n in nodes}
    outdeg = {n["id"]: 0 for n in nodes}
    for e in edges:
        outdeg[e["source"]] = outdeg.get(e["source"], 0) + 1
        indeg[e["target"]] = indeg.get(e["target"], 0) + 1
    for n in nodes:
        n["in_degree"] = indeg.get(n["id"], 0)
        n["out_degree"] = outdeg.get(n["id"], 0)
        n["downstream"] = len(_reach(adj, n["id"]))
    cycles = _tarjan(nodes, adj)
    return cycles


def render_json(nodes, edges, dangling, cycles):
    return json.dumps({
        "nodes": nodes,
        "edges": edges,
        "dangling": dangling,
        "cycles": cycles,
    }, indent=2)


def _safe(s):
    return re.sub(r"[^A-Za-z0-9_]", "_", s)


def render_mermaid(nodes, edges, dangling, cycles):
    lines = ["flowchart TD"]
    for n in nodes:
        label = "%s %s" % (n["type"], n["number"])
        if n.get("title"):
            label += ": " + n["title"]
        lines.append('  %s["%s"]' % (_safe(n["id"]), label.replace('"', "'")))
    for e in edges:
        lines.append("  %s --> %s" % (_safe(e["source"]), _safe(e["target"])))
    return "\n".join(lines)


def render_dot(nodes, edges, dangling, cycles):
    lines = ["digraph lemmas {", "  rankdir=LR;"]
    for n in nodes:
        label = "%s %s" % (n["type"], n["number"])
        if n.get("title"):
            label += ": " + n["title"]
        lines.append('  "%s" [label="%s"];' % (n["id"], label.replace('"', "'")))
    for e in edges:
        lines.append('  "%s" -> "%s";' % (e["source"], e["target"]))
    lines.append("}")
    return "\n".join(lines)


def render_table(nodes, edges, dangling, cycles):
    rows = sorted(nodes, key=lambda n: (-n.get("downstream", 0), n["id"]))
    header = ("id", "type", "num", "in", "out", "down", "label")
    widths = [max(len(header[i]), max((len(str(r[i])) for r in
              [(n["id"], n["type"], n["number"], n["in_degree"], n["out_degree"],
                n["downstream"], n.get("label") or "") for n in rows]), default=0))
              for i in range(len(header))]
    def fmt(vals):
        return "  ".join(str(v).ljust(widths[i]) for i, v in enumerate(vals))
    out = [fmt(header), fmt(["-" * w for w in widths])]
    for n in rows:
        out.append(fmt([n["id"], n["type"], n["number"], n["in_degree"],
                        n["out_degree"], n["downstream"], n.get("label") or ""]))
    out.append("")
    out.append("edges: %d, dangling: %d, cycles: %d" % (len(edges), len(dangling), len(cycles)))
    return "\n".join(out)


RENDERERS = {"json": render_json, "mermaid": render_mermaid,
             "dot": render_dot, "table": render_table}


def load_manual(path: Path):
    data = json.loads(path.read_text())
    nodes = []
    for n in data["nodes"]:
        node = dict(n)
        node.setdefault("label", n["id"])
        node.setdefault("title", None)
        node.setdefault("file", "manual")
        node.setdefault("line", 0)
        nodes.append(node)
    edges = [{"source": s, "target": t} for s, t in data["edges"]]
    return nodes, edges


def run_tex(root: Path, fmt: str):
    nodes = parse_tex(root)
    edges, dangling = build_graph(nodes)
    cycles = analyse(nodes, edges)
    return nodes, edges, dangling, cycles, RENDERERS[fmt](nodes, edges, dangling, cycles)


def run_manual(path: Path, fmt: str):
    nodes, edges = load_manual(path)
    dangling = []
    cycles = analyse(nodes, edges)
    return nodes, edges, dangling, cycles, RENDERERS[fmt](nodes, edges, dangling, cycles)


def main(argv=None):
    ap = argparse.ArgumentParser(description="LaTeX lemma dependency graph")
    ap.add_argument("--root", help="root .tex file")
    ap.add_argument("--manual", help="hand-transcribed JSON graph")
    ap.add_argument("--format", choices=sorted(RENDERERS), default="json")
    ap.add_argument("--out", help="output file (default stdout)")
    args = ap.parse_args(argv)
    if args.manual:
        nodes, edges, dangling, cycles, text = run_manual(Path(args.manual), args.format)
    elif args.root:
        nodes, edges, dangling, cycles, text = run_tex(Path(args.root), args.format)
    else:
        ap.error("one of --root or --manual is required")
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


def run_checks():
    """Fixture test and manual-graph render, used by run_all.py."""
    here = Path(__file__).resolve().parent
    expected = json.loads((here / "fixtures" / "expected_results.json").read_text())
    nodes = parse_tex(here / "fixtures" / "sample.tex")
    edges, dangling = build_graph(nodes)
    cycles = analyse(nodes, edges)
    got_cycles = sorted(sorted(c) for c in cycles)
    want_cycles = sorted(sorted(c) for c in expected["cycles"])
    got_dang = sorted(d["missing"] for d in dangling)
    want_dang = sorted(expected["dangling"])
    ok = (len(nodes) == expected["nodes"] and len(edges) == expected["edges"]
          and got_cycles == want_cycles and got_dang == want_dang)
    modes = {}
    for fmt in RENDERERS:
        modes[fmt] = len(RENDERERS[fmt](nodes, edges, dangling, cycles))
    checks = [{
        "id": "parser_fixture",
        "title": "LaTeX parser on fixtures/sample.tex",
        "status": "PASS" if ok else "FAIL",
        "computed": "nodes=%d edges=%d cycles=%s dangling=%s" % (
            len(nodes), len(edges), got_cycles, got_dang),
        "stated": "nodes=%d edges=%d cycles=%s dangling=%s" % (
            expected["nodes"], expected["edges"], want_cycles, want_dang),
        "margin": "all four renderers produced output: %s" % modes,
        "note": "The parser was tested on a fixture; it could not be run on the paper's source because only a PDF was supplied.",
    }]
    mnodes, medges = load_manual(here / "data" / "dependency_manual.json")
    mcycles = analyse(mnodes, medges)
    top = sorted(mnodes, key=lambda n: -n["downstream"])[:3]
    checks.append({
        "id": "parser_manual",
        "title": "Manual dependency graph rendered by the same engine",
        "status": "PASS" if (len(mnodes) == 26 and len(medges) == 46 and not mcycles) else "FAIL",
        "computed": "nodes=%d edges=%d cycles=%d" % (len(mnodes), len(medges), len(mcycles)),
        "stated": "nodes=26 edges=46 cycles=0",
        "margin": "top downstream: " + ", ".join("%s=%d" % (n["id"], n["downstream"]) for n in top),
        "note": "Hand transcription of the paper's dependency structure; S1 is included so Theorem 1.1 has a section node. The diagram comes from the same renderer.",
    })
    return checks
