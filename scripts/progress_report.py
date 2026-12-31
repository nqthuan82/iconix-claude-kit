#!/usr/bin/env python3
"""Progress report: one self-contained HTML page showing where each use case stands in the
ICONIX pipeline (backlog: "Progress report").

Reads only files the kit already writes: use-cases/, milestone-reports/ (the user's approval in
## Dispositions, read through gate_guard.py), phase9-cycles/, reviews/, the other artifact folders
and git history. It keeps no state of its own, so it runs on a project made with any kit version:
a gate whose approval it cannot find is shown as "done (approval not recorded)" when later work
exists, never guessed as approved.

For each UC the page shows the steps req -> M1 -> preliminary design -> M2 -> detailed design ->
M3 -> 9.1 -> 9.2 -> 9.3 -> 9.4, plus the two change loops of the state machine page: REQ change
(change-impact/CI-*.md citing the UC, open or closed) and bug triage (reviews/REVIEW-*-bug-*.md and
bug-reports/ citing the UC, Type 1 or 2). A done step opens the artifacts of that step with their content
(Markdown rendered, PlantUML as SVG when plantuml and java are present, else the source) and, against
the commit of the UC's latest approved gate report, a badge: unchanged, changed (with the diff) or
new. Steps not reached are greyed out and cannot be opened. The interface is in English and
Vietnamese; artifact content is shown as written.

Usage
  progress_report.py [--root DIR] [--out FILE] [--lang en|vi] [--uc UC-ID ...]
                     [--no-content] [--no-svg]
  Default --out: <root>/iconix-progress.html. Runs from the kit folder too:
  python <kit>/scripts/progress_report.py --root <project>

Output: JSON summary on stdout {"status": "ok", "out", "ucs": [{"uc", "current", "steps"}]}.
Exit codes: 0 ok, 2 no iconix.config.yaml / no use case.
"""

import argparse
import datetime
import difflib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common  # noqa: E402
import gate_guard  # noqa: E402

STEPS = [  # (id, state id on the kit's state machine page, gate that closes the step)
    ("req", "DraftUCs", "M1"), ("m1", "M1Gate", "M1"),
    ("pd", "PrelimDesign", "M2"), ("m2", "M2Gate", "M2"),
    ("cdr", "CDRPhase", "M3"), ("m3", "M3Gate", "M3"),
    ("p91", "P91", None), ("p92", "P92", None), ("p93", "P93", None), ("p94", "P94", None),
]
LOOPS = [("chg", "REQChange"), ("bug", "BugTriage")]  # side flows, as on the kit's state machine page
NO_COMPARE = ("milestone-reports/", "change-impact/", "reviews/", "bug-reports/", "phase9-cycles/")
GATES = ("M1", "M2", "M3")

# folder (or file) -> step; "name" = the file belongs to a UC when its name carries the UC number,
# "text" = when its Traceability section (else its text) cites the UC ID, "req" = a REQ the UC cites,
# "primary" = the UC the file is written for (its "Use Case:" line, else the first UC ID in it),
# "always" = a project-wide artifact shown for every UC
FOLDERS = [
    ("use-cases", "req", "name"), ("requirements", "req", "req"), ("domain-model", "req", "always"),
    ("glossary.md", "req", "always"), ("docs/business-rules.md", "req", "text"),
    ("use-case-packages", "req", "text"), ("intake", "req", "text"),
    ("robustness", "pd", "primary"), ("container-mapping", "pd", "name"), ("nfr-annotations", "pd", "name"),
    ("ui-sketches", "pd", "text"), ("adrs", "pd", "text"), ("analysis-notes", "pd", "text"),
    ("data-evolution", "pd", "text"), ("docs/architecture", "pd", "text"), ("threat-models", "pd", "text"),
    ("sequence", "cdr", "primary"), ("class-model", "cdr", "always"), ("test-cases", "cdr", "primary"),
    ("test-plan", "cdr", "text"), ("edge-case-reports", "cdr", "name"), ("features", "cdr", "name"),
    ("spikes", "cdr", "text"),
    ("phase9-cycles", "p91", "name"), ("test-matrix.md", "p91", "always"),
    ("reviews", "p92", "name"), ("change-impact", "chg", "loop"), ("bug-reports", "bug", "loop"),
]
LOCKED = ("use-cases", "robustness", "sequence", "requirements", "adrs")
EXTS = (".md", ".puml", ".feature")
MAX_CONTENT = 300_000
MAX_DIFF_LINES = 400


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def git(root, *args, timeout=60):
    try:
        r = subprocess.run(["git", "-C", root] + list(args), stdin=subprocess.DEVNULL, capture_output=True,
                           timeout=timeout)
        return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def cites(text, ident):
    return re.search(r"(?<![A-Za-z0-9-])%s(?![0-9])" % re.escape(ident), text) is not None


def num_in_name(name, num):
    return re.search(r"UC-0*%d(?![0-9])" % num, name) is not None


def primary_ucs(text, prefix):
    """The UC IDs a TC, RB or SD is written for: its **Use Case:** line, else the first UC ID in the file."""
    uc_re = r"%s-UC-\d+" % re.escape(prefix)
    line = re.search(r"\*\*Use Cases?:?\*\*:?([^\n]*)", text)
    if line and re.search(uc_re, line.group(1)):
        return set(re.findall(uc_re, line.group(1)))
    first = re.search(uc_re, text)
    return {first.group(0)} if first else set()


def traceability(text):
    part = re.split(r"^##\s+Traceability\s*$", text, maxsplit=1, flags=re.M)
    return part[1] if len(part) > 1 else text


# ---------------------------------------------------------------- use cases and their state

def use_cases(root, prefix):
    base = os.path.join(root, "use-cases")
    out = []
    for name in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        m = re.match(r"(%s-UC-(\d+))" % re.escape(prefix), name)
        if not m or not name.endswith(".md"):
            continue
        text = read(os.path.join(base, name))
        title = re.search(r"^#\s+(.*)$", text, re.M)
        title = title.group(1).split(":", 1)[-1].strip() if title else ""
        release = re.search(r"\*\*Release:\*\*\s*([^\n]+)", text)
        out.append({"uc": m.group(1), "num": int(m.group(2)), "title": title,
                    "release": release.group(1).strip() if release else "", "rel": "use-cases/" + name})
    return out


def cycle_info(root, num):
    base = os.path.join(root, "phase9-cycles")
    for name in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        if name.endswith(".md") and num_in_name(name, num):
            text = read(os.path.join(base, name))
            rows = []
            for line in text.splitlines():
                m = re.match(r"\|\s*(\d+)\s*\|", line)
                v = re.search(r"APPROVE WITH NOTES|APPROVE|REQUEST CHANGES|BLOCK MERGE", line)
                if m and v:
                    rows.append((int(m.group(1)), v.group(0)))
            last_exit = text.split("## Exit")[-1] if "## Exit" in text else ""
            merged = re.search(r"\*\*Implementation merge commit:\*\*\s*\x60?([0-9a-f]{7,40})", last_exit)
            return {"rel": "phase9-cycles/" + name, "rows": rows, "merged": merged.group(1) if merged else ""}
    return None


def gate_runs(root, uc):
    """{gate: [(rel, verdict, approved)]} of the gate reports that cover the UC, oldest first."""
    out = {g: [] for g in GATES}
    for gate, _key, rel, text in gate_guard.gate_reports(root):
        covered, verdict, approved = gate_guard.report_entry(text, uc)
        if covered:
            out[gate].append((rel, verdict, approved))
    return out


def step_states(uc, runs, cycle):
    """({step: (status, note)}, current step); status: done, inferred, current, todo, skipped."""
    st = {}
    if uc["release"].lower().startswith("backlog"):
        return {s[0]: ("todo", "backlog") for s in STEPS}, "backlog"
    reached = {g: bool(runs[g]) for g in GATES}
    later = {"M1": reached["M2"] or reached["M3"] or bool(cycle), "M2": reached["M3"] or bool(cycle),
             "M3": bool(cycle)}
    current = None
    for work, gate_step, gate in (("req", "m1", "M1"), ("pd", "m2", "M2"), ("cdr", "m3", "M3")):
        if current:
            st[work] = st[gate_step] = ("todo", "")
            continue
        approved = [r for r in runs[gate] if r[2]]
        if approved:
            st[work] = ("done", "")
            st[gate_step] = ("done", "approved:" + approved[-1][0])
        elif later[gate]:
            st[work] = ("done", "")
            st[gate_step] = ("inferred", "no_approval")
        elif runs[gate]:
            st[work] = ("done", "")
            last = runs[gate][-1]
            st[gate_step] = ("current", ("waiting:" if last[1] == "READY" else "notready:") + last[0])
            current = gate_step
        else:
            st[work] = ("current", "")
            st[gate_step] = ("todo", "")
            current = work
    p9 = ["p91", "p92", "p93", "p94"]
    if current:
        st.update({s: ("todo", "") for s in p9})
    elif not cycle:
        st.update({"p91": ("current", "no_cycle"), "p92": ("todo", ""), "p93": ("todo", ""), "p94": ("todo", "")})
        current = "p91"
    else:
        rows = cycle["rows"]
        fixes = len(rows) > 1
        if cycle["merged"]:
            st.update({"p91": ("done", ""), "p92": ("done", "iterations:%d" % len(rows)),
                       "p93": ("done", "") if fixes else ("skipped", "no_fix"),
                       "p94": ("done", "merged:" + cycle["merged"])})
        elif not rows:
            st.update({"p91": ("current", ""), "p92": ("todo", ""), "p93": ("todo", ""), "p94": ("todo", "")})
            current = "p91"
        elif rows[-1][1].startswith("APPROVE"):
            st.update({"p91": ("done", ""), "p92": ("done", "verdict:" + rows[-1][1]),
                       "p93": ("done", "") if fixes else ("skipped", "no_fix"), "p94": ("current", "")})
            current = "p94"
        else:
            st.update({"p91": ("done", ""), "p92": ("done", "verdict:" + rows[-1][1]),
                       "p93": ("current", ""), "p94": ("todo", "")})
            current = "p93"
    return st, current or "done"


# ---------------------------------------------------------------- artifacts

def artifact_files(root):
    """[(rel, step, rule)] of every artifact file in the known folders."""
    out = []
    for path, step, rule in FOLDERS:
        full = os.path.join(root, path)
        if os.path.isfile(full):
            out.append((path, step, rule))
            continue
        for dirpath, dirnames, filenames in os.walk(full):
            dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
            for name in sorted(filenames):
                if name.endswith(EXTS):
                    rel = os.path.relpath(os.path.join(dirpath, name), root).replace(os.sep, "/")
                    out.append((rel, step, rule))
    return out


def uc_artifacts(uc, files, texts, prefix, runs):
    """{step: [rel]} for the UC."""
    reqs = set(re.findall(r"%s-REQ-\d+" % re.escape(prefix), texts.get(uc["rel"], "")))
    out = {s[0]: [] for s in STEPS}
    for rel, step, rule in files:
        name = os.path.basename(rel)
        if rule == "loop" or (step == "p92" and "-bug-" in name):
            continue
        if rule == "always":
            ok = True
        elif rule == "name":
            ok = num_in_name(name, uc["num"]) or uc["uc"] in name
        elif rule == "req":
            ok = any(r in name for r in reqs)
        elif rule == "primary":
            ok = uc["uc"] in primary_ucs(texts.get(rel, ""), prefix)
        else:
            ok = uc["uc"] in name or cites(traceability(texts.get(rel, "")), uc["uc"])
        if ok and rel not in out[step]:
            out[step].append(rel)
    for gate, step in (("M1", "m1"), ("M2", "m2"), ("M3", "m3")):
        out[step] = [r[0] for r in runs[gate]]
    out["p94"] = [r for r in out["p91"] if r.startswith("phase9-cycles/")]
    # concurrent-touch reports of the M2 gates that name the UC in their header
    out["m2"] += [rel for rel, _s, _r in files if os.path.basename(rel).startswith("CT-")
                  and cites(texts.get(rel, "")[:800], uc["uc"])]
    return out


def section(text, title):
    m = re.search(r"^##\s+%s\b[^\n]*\n(.*?)(?=^##\s|\Z)" % re.escape(title), text, re.M | re.S)
    return m.group(1) if m else ""


def change_flows(uc, files, texts):
    """[(rel, open)] of the change-impact reports (CI-*.md) whose "Changed artifact" line (else Trigger) cites the UC;
    UCs reached only through the blast radius are not counted."""
    out = []
    for rel, _s, _r in files:
        if not re.match(r"change-impact/CI-", rel):
            continue
        text = texts.get(rel, "")
        trigger = section(text, "Trigger")
        changed = re.search(r"\*\*Changed artifacts?:\*\*([^\n]*)", trigger)
        if cites(changed.group(1) if changed else trigger, uc):
            status = re.search(r"\*\*Status:\*\*\s*(\w+)", text)
            out.append((rel, bool(status) and status.group(1).lower() == "open"))
    return out


def bug_flows(uc, files, texts, root):
    """([(rel, type)] of bug triage reviews citing the UC, [rel] of bug reports citing it with no triage yet)."""
    triaged, reports = [], []
    base = os.path.join(root, "reviews")
    for name in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        if "-bug-" in name and name.endswith(".md"):
            rel = "reviews/" + name
            text = texts.get(rel) or read(os.path.join(base, name))
            texts[rel] = text
            block = section(text, "Bug triage") or text
            if cites(block, uc):
                t = re.search(r"Type\s*([12])", block)
                triaged.append((rel, t.group(1) if t else "?"))
    seen = " ".join(texts.get(r, "") for r, _t in triaged)
    for rel, _s, _r in files:
        if rel.startswith("bug-reports/") and cites(texts.get(rel, ""), uc):
            reports.append(rel)
    untriaged = [r for r in reports if os.path.splitext(os.path.basename(r))[0] not in seen]
    return triaged, reports, untriaged


def loop_states(changes, triaged, untriaged):
    st = {}
    if not changes:
        st["chg"] = ("todo", "none")
    elif any(o for _r, o in changes):
        st["chg"] = ("current", "open:%d" % sum(1 for _r, o in changes if o))
    else:
        st["chg"] = ("done", "closed:%d" % len(changes))
    if untriaged:
        st["bug"] = ("current", "untriaged:%d" % len(untriaged))
    elif triaged:
        types = [t for _r, t in triaged]
        st["bug"] = ("done", "bugs:" + ", ".join("Type %s x%d" % (t, types.count(t)) for t in sorted(set(types))))
    else:
        st["bug"] = ("todo", "none")
    return st


def code_files(root, uc, files):
    """Code and test files (outside the artifact folders) citing the UC, from git grep."""
    known = {f[0].split("/")[0] for f in files} | {"milestone-reports"}
    out = git(root, "grep", "-l", "-I", "-E", r"%s([^0-9]|$)" % re.escape(uc), "--", ".")
    keep = []
    for rel in (out or "").splitlines():
        top = rel.split("/")[0]
        if top in known or top.startswith(".") or rel.endswith(EXTS):
            continue
        keep.append(rel)
    return keep[:300]


def baseline(root, runs):
    """(gate, report rel, commit) of the UC's latest approved gate report that git knows, else None."""
    for gate in reversed(GATES):
        approved = [r for r in runs[gate] if r[2]]
        if approved:
            rel = approved[-1][0]
            sha = (git(root, "log", "-1", "--format=%H", "--", rel) or "").strip()
            return (gate, rel, sha) if sha else None
    return None


def compare(root, base, rels, texts):
    """{rel: {"state": same|changed|new, "diff": str}} against the baseline commit."""
    if not base or not rels:
        return {}
    sha = base[2]
    tree = set((git(root, "ls-tree", "-r", "--name-only", sha) or "").splitlines())
    changed = set((git(root, "diff", "--name-only", sha, "--", ".") or "").splitlines())
    out = {}
    for rel in rels:
        if rel not in tree:
            out[rel] = {"state": "new"}
        elif rel in changed:
            old = git(root, "show", "%s:%s" % (sha, rel)) or ""
            new = texts[rel] if rel in texts else read(os.path.join(root, rel))
            lines = list(difflib.unified_diff(old.splitlines(), new.splitlines(), sha[:7], "now", n=2, lineterm=""))
            if len(lines) > MAX_DIFF_LINES:
                lines = lines[:MAX_DIFF_LINES] + ["... (%d more lines)" % (len(lines) - MAX_DIFF_LINES)]
            out[rel] = {"state": "changed", "diff": "\n".join(lines)}
        else:
            out[rel] = {"state": "same"}
    return out


# ---------------------------------------------------------------- rendering of content

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\x60([^\x60]+)\x60", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r"<u>\1</u>", s)
    return s


def markdown(text):
    """A small Markdown subset: headings, paragraphs, lists, tables, quotes, fenced code."""
    out, para, table = [], [], []
    lst = None
    lines = text.splitlines()

    def flush():
        nonlocal para, lst, table
        if para:
            out.append("<p>%s</p>" % inline(" ".join(para)))
            para = []
        if lst:
            out.append("<%s>%s</%s>" % (lst[0], "".join("<li>%s</li>" % i for i in lst[1]), lst[0]))
            lst = None
        if table:
            rows = [r for r in table if not re.match(r"^\s*\|?[\s:|-]+\|?\s*$", r)]
            body = []
            for n, r in enumerate(rows):
                tag = "th" if n == 0 else "td"
                cells = [c.strip() for c in r.strip().strip("|").split("|")]
                body.append("<tr>%s</tr>" % "".join("<%s>%s</%s>" % (tag, inline(c), tag) for c in cells))
            out.append("<table>%s</table>" % "".join(body))
            table = []

    i = 0
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("\x60\x60\x60"):
            flush()
            block = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("\x60\x60\x60"):
                block.append(lines[i])
                i += 1
            out.append("<pre>%s</pre>" % html.escape("\n".join(block)))
        elif line.lstrip().startswith("|"):
            if not table:
                flush()
            table.append(line)
        elif re.match(r"^#{1,6}\s", line):
            flush()
            level = min(len(line) - len(line.lstrip("#")) + 2, 6)
            out.append("<h%d>%s</h%d>" % (level, inline(line.lstrip("#").strip()), level))
        elif re.match(r"^\s*([-*]|\d+\.)\s+", line):
            if para or table:
                flush()
            kind = "ol" if re.match(r"^\s*\d+\.", line) else "ul"
            if lst and lst[0] != kind and not line.startswith(" "):
                flush()
            lst = lst or [kind, []]
            indent = len(line) - len(line.lstrip())
            item = inline(re.sub(r"^\s*([-*]|\d+\.)\s+", "", line))
            lst[1].append(('<span style="padding-left:%dem"></span>' % (indent // 2)) + item if indent else item)
        elif line.startswith(">"):
            flush()
            out.append("<blockquote>%s</blockquote>" % inline(line.lstrip("> ")))
        elif not line.strip():
            flush()
        else:
            if lst or table:
                flush()
            para.append(line.strip())
        i += 1
    flush()
    return "\n".join(out)


def svgs(root, rels):
    """{rel: svg text} rendered with plantuml in one JVM run; {} when plantuml or java is missing."""
    if not rels or not shutil.which("java"):
        return {}
    try:
        jar = _common.find_plantuml_jar(config_path=os.path.join(root, "iconix.config.yaml"))
    except Exception:  # noqa: BLE001 - any lookup failure means no rendering
        jar = None
    if not jar:
        return {}
    out = {}
    tmp = tempfile.mkdtemp(prefix="iconix-progress-")
    try:
        subprocess.run(["java", "-Djava.awt.headless=true", "-jar", str(jar), "-tsvg", "-charset", "UTF-8",
                        "-o", tmp] + [os.path.join(root, r) for r in rels],
                       stdin=subprocess.DEVNULL, capture_output=True, timeout=600)
        for rel in rels:
            # plantuml names the file after "@startuml <name>" when the diagram has one
            named = re.match(r"\s*@startuml[ \t]+([^\s(]+)", read(os.path.join(root, rel)))
            names = ([named.group(1)] if named else []) + [os.path.splitext(os.path.basename(rel))[0]]
            svg = ""
            for n in names:
                p = os.path.join(tmp, n + ".svg")
                if os.path.isfile(p):
                    svg = read(p)
                    break
            if "<svg" in svg:
                out[rel] = svg[svg.find("<svg"):]
    except (OSError, subprocess.SubprocessError):
        return {}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out


def content_html(rel, text, svg):
    if len(text) > MAX_CONTENT:
        text = text[:MAX_CONTENT] + "\n\n... (cut at %d characters)" % MAX_CONTENT
    if rel.endswith(".puml"):
        src = "<pre>%s</pre>" % html.escape(text)
        return ('<div class="svg">%s</div><details><summary data-t="source"></summary>%s</details>' % (svg, src)
                if svg else src)
    if rel.endswith(".feature"):
        return "<pre>%s</pre>" % html.escape(text)
    return markdown(text)


# ---------------------------------------------------------------- report

def build(root, only=None, content=True, svg=True):
    config = os.path.join(root, "iconix.config.yaml")
    prefix = _common.get_prefix(config) or "PRJ"
    ucs = [u for u in use_cases(root, prefix) if not only or u["uc"] in only]
    files = artifact_files(root)
    texts = {rel: read(os.path.join(root, rel)) for rel, _s, _r in files}
    for _gate, _key, rel, text in gate_guard.gate_reports(root):
        texts[rel] = text
    data_ucs, used = [], set()
    for uc in ucs:
        runs = gate_runs(root, uc["uc"])
        cycle = cycle_info(root, uc["num"])
        states, current = step_states(uc, runs, cycle)
        arts = uc_artifacts(uc, files, texts, prefix, runs)
        changes = change_flows(uc["uc"], files, texts)
        triaged, reports, untriaged = bug_flows(uc["uc"], files, texts, root)
        arts["chg"] = [r for r, _o in changes]
        arts["bug"] = [r for r, _t in triaged] + reports
        loops = loop_states(changes, triaged, untriaged)
        states.update(loops)
        if loops["chg"][0] == "current":
            current = "chg"
        elif loops["bug"][0] == "current" and current in ("done", "backlog"):
            current = "bug"
        base = baseline(root, runs)
        rels = sorted({r for v in arts.values() for r in v})
        used.update(rels)
        data_ucs.append({
            "uc": uc["uc"], "title": uc["title"], "release": uc["release"], "current": current,
            "states": {k: list(v) for k, v in states.items()}, "artifacts": arts,
            "code": code_files(root, uc["uc"], files) if cycle else [],
            "baseline": {"gate": base[0], "report": base[1], "sha": base[2][:7]} if base else None,
            "compare": compare(root, base, [r for r in rels if not r.startswith(NO_COMPARE)], texts),
            "counts": {"chg": len(changes), "bug": len(triaged) + len(untriaged)},
            "iterations": [list(r) for r in cycle["rows"]] if cycle else [],
            "gates": {g: [list(r) for r in runs[g]] for g in GATES},
        })
    rendered = svgs(root, sorted(r for r in used if r.endswith(".puml"))) if content and svg else {}
    contents = {rel: content_html(rel, texts.get(rel, ""), rendered.get(rel, "")) if content else ""
                for rel in sorted(used)}
    wizard = read(os.path.join(root, ".claude", "iconix-wizard.md"))
    wstatus = re.search(r"^Status:\s*(.*)$", wizard, re.M)
    open_wizard = wstatus and not wstatus.group(1).lower().startswith(("submitted", "closed", "done"))
    kit = re.search(r'^kit_version:\s*"?([^"\n]+)', read(config), re.M)
    return {
        "project": _common.config_value("project", "name", config) or os.path.basename(os.path.abspath(root)),
        "prefix": prefix, "kit": kit.group(1) if kit else "",
        "release": _common.config_value("project", "current_release", config),
        "generated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "head": (git(root, "rev-parse", "--short", "HEAD") or "").strip(),
        "branch": (git(root, "rev-parse", "--abbrev-ref", "HEAD") or "").strip(),
        "wizard": {"status": wstatus.group(1).strip(), "text": wizard} if open_wizard else None,
        "steps": [list(s) for s in STEPS], "loops": [list(s) for s in LOOPS], "ucs": data_ucs, "contents": contents, "locked": list(LOCKED),
    }


I18N = {
    "en": {
        "title": "ICONIX progress report", "lang": "Language", "generated": "Generated", "branch": "Branch",
        "kit": "Kit", "release": "Release", "overview": "Overview", "uc": "Use case", "current": "Current step",
        "wizard": "Open decisions (wizard)", "pick": "Pick a step that is done or in progress to see its artifacts.",
        "artifacts": "Artifacts", "none": "No artifact found for this step.", "code": "Code and test files citing the UC",
        "baseline": "Compared with the commit of the latest approved gate report",
        "nobaseline": "No approved gate report in git: no comparison.",
        "b.same": "unchanged since approval", "b.changed": "changed after approval", "b.new": "new after approval",
        "b.locked": "approved artifact changed", "diff": "Changes since approval", "source": "PlantUML source",
        "s.done": "Done", "s.inferred": "Done (approval not recorded)", "s.current": "In progress",
        "s.todo": "Not reached", "s.skipped": "Not needed", "backlog": "Backlog: not in the current release",
        "done": "All steps done", "iterations": "Review iterations",
        "n.approved": "Approved by the user in",
        "n.no_approval": "No approval found in milestone-reports/ (older kit or format); later work exists.",
        "n.waiting": "READY, waiting for the user's approval:", "n.notready": "Latest run NOT READY, fixes in progress:",
        "n.no_cycle": "M3 approved; no Phase 9 cycle log yet.", "n.no_fix": "The first review approved: no fix iteration.",
        "n.merged": "Merged, commit", "n.verdict": "Latest verdict:", "n.iterations": "Iterations:",
        "step.req": "Requirements and use case", "step.m1": "M1 Requirements review",
        "step.pd": "Preliminary design", "step.m2": "M2 Preliminary Design Review",
        "step.cdr": "Detailed design and tests", "step.m3": "M3 Critical Design Review",
        "step.p91": "9.1 Implement", "step.p92": "9.2 Review", "step.p93": "9.3 Fix", "step.p94": "9.4 Merge",
        "d.req": "Requirements (REQ), domain model, glossary and the use case text with its courses (Product Owner, Analyst).",
        "d.m1": "The Traceability agent checks the requirements and the use case; the user approves.",
        "d.pd": "Robustness diagram (Analyst); container mapping, NFR annotations, ADRs and UI sketches (Architect).",
        "d.m2": "Preliminary Design Review: the user approves the robustness diagram and the architecture.",
        "d.cdr": "Sequence diagram and class model (Developer); test cases, test plan and edge cases (Tester).",
        "d.m3": "Critical Design Review: the user approves the detailed design and the test plan.",
        "d.p91": "Code and tests built to the approved design; the cycle log records the gate conditions.",
        "d.p92": "The Reviewer compares the code with the design: APPROVE, REQUEST CHANGES or BLOCK MERGE.",
        "d.p93": "The findings of the review are fixed, then back to 9.2.",
        "d.p94": "The UC is merged into the integration branch after the user confirms.",
        "loops": "Change loops", "step.chg": "REQ change", "step.bug": "Bug triage",
        "d.chg": "A new or changed requirement, or a design change past M2, through /iconix-impact: a change-impact report (change-impact/CI-*.md), then the affected gates again (from M1 for a requirement, from M2 for a design change), M3 and Phase 9.",
        "d.bug": "/iconix-bug: the Reviewer classifies the bug. Type 1, the code differs from a correct SD: fixed in 9.3. Type 2, the design is wrong: REQ change.",
        "x.chg": "→ back to M1 (requirement) or M2 (design change)", "x.bug": "Type 1 → 9.3 · Type 2 → REQ change",
        "n.none": "No report for this UC.", "n.open": "Open change flows:", "n.closed": "Change flows, all closed:",
        "n.untriaged": "Bug reports not triaged yet:", "n.bugs": "Triaged:",
    },
    "vi": {
        "title": "Báo cáo tiến độ ICONIX", "lang": "Ngôn ngữ", "generated": "Tạo lúc", "branch": "Nhánh",
        "kit": "Kit", "release": "Release", "overview": "Tổng quan", "uc": "Use case", "current": "Bước hiện tại",
        "wizard": "Quyết định đang chờ (wizard)", "pick": "Chọn một bước đã xong hoặc đang làm để xem artifact.",
        "artifacts": "Artifact", "none": "Không có artifact nào cho bước này.", "code": "File code và test trích UC",
        "baseline": "So sánh với commit của báo cáo gate được duyệt gần nhất",
        "nobaseline": "Không có báo cáo gate đã duyệt trong git: không so sánh.",
        "b.same": "không đổi từ khi duyệt", "b.changed": "đã sửa sau khi duyệt", "b.new": "mới sau khi duyệt",
        "b.locked": "artifact đã duyệt bị sửa", "diff": "Thay đổi từ khi duyệt", "source": "Mã nguồn PlantUML",
        "s.done": "Đã xong", "s.inferred": "Đã xong (không thấy ghi nhận duyệt)", "s.current": "Đang làm",
        "s.todo": "Chưa tới", "s.skipped": "Không cần", "backlog": "Backlog: không thuộc release hiện tại",
        "done": "Đã xong mọi bước", "iterations": "Các vòng review",
        "n.approved": "Người dùng đã duyệt trong",
        "n.no_approval": "Không thấy ghi nhận duyệt trong milestone-reports/ (kit cũ hoặc định dạng khác); đã có công việc ở bước sau.",
        "n.waiting": "READY, đang chờ người dùng duyệt:", "n.notready": "Lần chạy gần nhất NOT READY, đang sửa:",
        "n.no_cycle": "Đã duyệt M3; chưa có cycle log Phase 9.", "n.no_fix": "Review lần đầu đã duyệt: không cần vòng sửa.",
        "n.merged": "Đã merge, commit", "n.verdict": "Kết luận gần nhất:", "n.iterations": "Số vòng:",
        "step.req": "Yêu cầu và use case", "step.m1": "M1 Duyệt yêu cầu",
        "step.pd": "Thiết kế sơ bộ", "step.m2": "M2 Duyệt thiết kế sơ bộ",
        "step.cdr": "Thiết kế chi tiết và test", "step.m3": "M3 Duyệt thiết kế chi tiết",
        "step.p91": "9.1 Cài đặt", "step.p92": "9.2 Review", "step.p93": "9.3 Sửa", "step.p94": "9.4 Merge",
        "d.req": "Yêu cầu (REQ), domain model, glossary và văn bản use case cùng các course (Product Owner, Analyst).",
        "d.m1": "Agent Traceability kiểm tra yêu cầu và use case; người dùng duyệt.",
        "d.pd": "Robustness diagram (Analyst); container mapping, NFR annotation, ADR và UI sketch (Architect).",
        "d.m2": "Duyệt thiết kế sơ bộ: người dùng duyệt robustness diagram và kiến trúc.",
        "d.cdr": "Sequence diagram và class model (Developer); test case, test plan và edge case (Tester).",
        "d.m3": "Duyệt thiết kế chi tiết: người dùng duyệt thiết kế chi tiết và test plan.",
        "d.p91": "Code và test được viết theo thiết kế đã duyệt; cycle log ghi các điều kiện của gate.",
        "d.p92": "Reviewer so code với thiết kế: APPROVE, REQUEST CHANGES hoặc BLOCK MERGE.",
        "d.p93": "Sửa các phát hiện của review, rồi quay lại 9.2.",
        "d.p94": "UC được merge vào integration branch sau khi người dùng xác nhận.",
        "loops": "Vòng thay đổi", "step.chg": "Thay đổi yêu cầu", "step.bug": "Phân loại bug",
        "d.chg": "Yêu cầu mới hoặc thay đổi, hay thay đổi thiết kế sau M2, qua /iconix-impact: báo cáo change-impact (change-impact/CI-*.md), rồi chạy lại các gate bị ảnh hưởng (từ M1 với yêu cầu, từ M2 với thay đổi thiết kế), M3 và Phase 9.",
        "d.bug": "/iconix-bug: Reviewer phân loại bug. Type 1, code khác SD đúng: sửa ở 9.3. Type 2, thiết kế sai: đi vào vòng thay đổi yêu cầu.",
        "x.chg": "→ quay lại M1 (yêu cầu) hoặc M2 (thay đổi thiết kế)", "x.bug": "Type 1 → 9.3 · Type 2 → thay đổi yêu cầu",
        "n.none": "Không có báo cáo nào cho UC này.", "n.open": "Vòng thay đổi đang mở:", "n.closed": "Các vòng thay đổi, đã đóng hết:",
        "n.untriaged": "Báo cáo bug chưa phân loại:", "n.bugs": "Đã phân loại:",
    },
}

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ICONIX progress</title>
<style>
:root{--done:#2e7d32;--cur:#1565c0;--inf:#8d6e63;--line:#ddd}
body{font:14px/1.45 system-ui,Segoe UI,Arial,sans-serif;margin:0;background:#fafafa;color:#222}
header{background:#263238;color:#fff;padding:12px 20px;display:flex;gap:20px;align-items:center;flex-wrap:wrap}
header h1{font-size:18px;margin:0}header .meta{opacity:.8;font-size:12px}
header .lang{margin-left:auto}header button{background:#455a64;color:#fff;border:0;padding:4px 10px;border-radius:4px;cursor:pointer}
header button.on{background:#90caf9;color:#000}
main{padding:16px 20px;max-width:1500px}
h2{font-size:16px;margin:20px 0 8px}
table.ov{border-collapse:collapse;background:#fff}
table.ov th,table.ov td{border:1px solid var(--line);padding:4px 6px;text-align:center;font-size:12px}
table.ov td.ucname{text-align:left;cursor:pointer;white-space:nowrap}table.ov tr.sel td{background:#fff8e1}
.cell{display:block;min-width:48px;padding:3px;border-radius:3px;color:#fff;cursor:pointer}
.st-done{background:var(--done);color:#fff}.st-inferred{background:var(--inf);color:#fff}
.st-current{background:var(--cur);color:#fff;box-shadow:0 0 0 2px #90caf9}
.st-skipped{background:#a5d6a7;color:#1b5e20}.st-todo{background:#e0e0e0;color:#9e9e9e;cursor:not-allowed}
.flow{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:8px 0}
.box{padding:8px 10px;border-radius:6px;cursor:pointer;min-width:110px;text-align:center;font-size:12px;border:2px solid transparent}
.box.st-todo{opacity:.45;pointer-events:none;filter:grayscale(1)}
.box.sel{border-color:#ff9800}.box small{display:block;opacity:.9}
.arrow{color:#999}
.loops{flex-basis:100%;display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:6px;padding-top:8px;border-top:1px dashed #ccc}
.looplabel{font-size:12px;color:#555;font-weight:bold}.loopx{font-size:11px;color:#777}
.panel{background:#fff;border:1px solid var(--line);border-radius:6px;padding:12px 16px;margin-top:10px}
.note{color:#555;margin:4px 0 8px}
.art details{border-top:1px solid #eee;padding:4px 0}.art summary{cursor:pointer}
.badge{font-size:11px;padding:1px 6px;border-radius:8px;margin-left:6px;white-space:nowrap}
.b-same{background:#e8f5e9;color:#2e7d32}.b-changed{background:#fff3e0;color:#e65100}.b-new{background:#e3f2fd;color:#1565c0}
.b-locked{background:#ffebee;color:#c62828}
.content{padding:6px 12px;border-left:3px solid #eee;margin:6px 0;overflow:auto}
.content table{border-collapse:collapse}.content td,.content th{border:1px solid #ddd;padding:2px 6px;font-size:12px;vertical-align:top}
pre{background:#f5f5f5;padding:8px;overflow:auto;font-size:12px}
pre.diff .add{color:#2e7d32}pre.diff .del{color:#c62828}
.svg svg{max-width:100%;height:auto}
.wiz{background:#fff8e1;border:1px solid #ffe082;padding:8px 12px;border-radius:6px}
.legend span{display:inline-block;margin-right:12px;font-size:12px}
.legend i{display:inline-block;width:12px;height:12px;border-radius:2px;vertical-align:middle;margin-right:4px}
</style></head><body>
<header><h1 data-t="title"></h1><div class="meta" id="meta"></div>
<div class="lang"><span data-t="lang"></span> <button data-l="en">EN</button> <button data-l="vi">VI</button></div></header>
<main>
<div id="wiz"></div>
<h2 data-t="overview"></h2><div class="legend" id="legend"></div><div id="ov"></div>
<h2 id="uctitle"></h2><div class="flow" id="flow"></div><div id="panel"></div>
</main>
<script type="application/json" id="data">__DATA__</script>
<script type="application/json" id="i18n">__I18N__</script>
<script>
const D=JSON.parse(document.getElementById('data').textContent);
const I=JSON.parse(document.getElementById('i18n').textContent);
let L=localStorage.getItem('iconix-progress-lang')||'__LANG__';
let selUC=null, selStep=null;
const T=k=>(I[L]&&I[L][k])||I.en[k]||k;
const ALL=D.steps.concat(D.loops);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function note(n){ if(!n) return ''; if(n==='backlog') return T('backlog');
  const p=n.split(':'); const k=p.shift(); const v=p.join(':'); return T('n.'+k)+(v?' '+v:''); }
function render(){
  document.documentElement.lang=L;
  document.querySelectorAll('[data-t]').forEach(e=>e.textContent=T(e.dataset.t));
  document.querySelectorAll('[data-l]').forEach(b=>b.classList.toggle('on',b.dataset.l===L));
  document.getElementById('meta').textContent=[D.project+' ('+D.prefix+')',T('release')+' '+(D.release||'-'),
    T('branch')+' '+D.branch+' @ '+D.head,T('kit')+' '+D.kit,T('generated')+' '+D.generated].join(' · ');
  document.getElementById('wiz').innerHTML=D.wizard?'<div class="wiz"><b>'+T('wizard')+'</b> — '+esc(D.wizard.status)+'<details><summary>…</summary><pre>'+esc(D.wizard.text)+'</pre></details></div>':'';
  document.getElementById('legend').innerHTML=['done','inferred','current','skipped','todo'].map(s=>'<span><i class="st-'+s+'"></i>'+T('s.'+s)+'</span>').join('');
  let h='<table class="ov"><tr><th>'+T('uc')+'</th><th>'+T('release')+'</th>'+ALL.map(s=>'<th>'+T('step.'+s[0])+'</th>').join('')+'</tr>';
  for(const u of D.ucs){
    h+='<tr class="'+(u.uc===selUC?'sel':'')+'"><td class="ucname" data-uc="'+u.uc+'">'+esc(u.uc)+' '+esc(u.title)+'</td><td>'+esc(u.release)+'</td>';
    for(const s of ALL){ const st=u.states[s[0]][0], loop=s[0] in u.counts;
      const mark=st==='todo'?'·':(loop?u.counts[s[0]]+(st==='current'?' ●':''):(st==='current'?'●':'✓'));
      h+='<td><span class="cell st-'+st+'" '+(st==='todo'?'':'data-uc="'+u.uc+'" data-step="'+s[0]+'"')+' title="'+esc(T('s.'+st))+'">'+mark+'</span></td>'; }
    h+='</tr>'; }
  document.getElementById('ov').innerHTML=h+'</table>';
  document.querySelectorAll('#ov [data-uc]').forEach(e=>e.onclick=()=>{selUC=e.dataset.uc;
    const u=D.ucs.find(x=>x.uc===selUC); selStep=e.dataset.step||(ALL.some(s=>s[0]===u.current)?u.current:null); render();});
  renderUC();
}
function renderUC(){
  const u=D.ucs.find(x=>x.uc===selUC); const fl=document.getElementById('flow'), pn=document.getElementById('panel');
  if(!u){ document.getElementById('uctitle').textContent=''; fl.innerHTML=''; pn.innerHTML=''; return; }
  const cur=u.current==='done'?T('done'):(u.current==='backlog'?T('backlog'):T('step.'+u.current));
  document.getElementById('uctitle').textContent=u.uc+' '+u.title+' — '+T('current')+': '+cur;
  const box=s=>{ const st=u.states[s[0]][0]; return '<div class="box st-'+st+(selStep===s[0]?' sel':'')+'" data-step="'+s[0]+'">'+T('step.'+s[0])+'<small>'+T('s.'+st)+(s[0] in u.counts&&u.counts[s[0]]?' ('+u.counts[s[0]]+')':'')+'</small></div>'; };
  fl.innerHTML=D.steps.map((s,i)=>(i?'<span class="arrow">→</span>':'')+box(s)).join('')
    +'<div class="loops"><span class="looplabel">'+T('loops')+':</span>'+D.loops.map(s=>box(s)+'<span class="loopx">'+T('x.'+s[0])+'</span>').join('')+'</div>';
  fl.querySelectorAll('.box').forEach(b=>b.onclick=()=>{selStep=b.dataset.step; renderUC();});
  history.replaceState(null,'','#uc='+encodeURIComponent(u.uc)+(selStep?'&step='+selStep:''));
  if(!selStep || u.states[selStep][0]==='todo'){ pn.innerHTML='<div class="panel">'+T('pick')+'</div>'; return; }
  const st=u.states[selStep][0], n=u.states[selStep][1], arts=u.artifacts[selStep]||[];
  let h='<div class="panel"><h3>'+T('step.'+selStep)+' <span class="badge st-'+st+'">'+T('s.'+st)+'</span></h3><div class="note">'+esc(T('d.'+selStep))+'</div>';
  if(n) h+='<div class="note">'+esc(note(n))+'</div>';
  if(selStep==='p92' && u.iterations.length) h+='<div class="note">'+T('iterations')+': '+u.iterations.map(r=>r[0]+' '+esc(r[1])).join(' · ')+'</div>';
  h+='<div class="note">'+(u.baseline?T('baseline')+': '+esc(u.baseline.report)+' ('+esc(u.baseline.sha)+', '+u.baseline.gate+')':T('nobaseline'))+'</div>';
  h+='<h4>'+T('artifacts')+' ('+arts.length+')</h4><div class="art">';
  if(!arts.length) h+='<div class="note">'+T('none')+'</div>';
  for(const rel of arts){ const c=u.compare[rel]; let b='';
    if(c){ const locked=c.state==='changed' && D.locked.includes(rel.split('/')[0]);
      b='<span class="badge b-'+(locked?'locked':c.state)+'">'+T(locked?'b.locked':'b.'+c.state)+'</span>'; }
    if(rel.startsWith('milestone-reports/')){ const g=Object.values(u.gates).flat().find(r=>r[0]===rel);
      if(g) b='<span class="badge '+(g[2]?'b-same':'b-changed')+'">'+esc(g[1])+(g[2]?' ✓':'')+'</span>'; }
    h+='<details data-rel="'+esc(rel)+'"><summary>'+esc(rel)+b+'</summary><div class="content"></div></details>'; }
  h+='</div>';
  if(selStep==='p91' && u.code.length) h+='<h4>'+T('code')+' ('+u.code.length+')</h4><pre>'+esc(u.code.join('\n'))+'</pre>';
  pn.innerHTML=h+'</div>';
  pn.querySelectorAll('details[data-rel]').forEach(d=>d.addEventListener('toggle',()=>{
    const box=d.querySelector('.content'); if(!d.open||box.dataset.done) return;
    const rel=d.dataset.rel, c=u.compare[rel]; let x=D.contents[rel]||'';
    if(c&&c.diff) x='<details><summary>'+T('diff')+'</summary><pre class="diff">'+c.diff.split('\n').map(l=>'<span class="'+(l.startsWith('+')?'add':(l.startsWith('-')?'del':''))+'">'+esc(l)+'</span>').join('\n')+'</pre></details>'+x;
    box.innerHTML=x; box.querySelectorAll('[data-t]').forEach(e=>e.textContent=T(e.dataset.t)); box.dataset.done=1; }));
}
document.querySelectorAll('[data-l]').forEach(b=>b.onclick=()=>{L=b.dataset.l; localStorage.setItem('iconix-progress-lang',L); render();});
const H=new URLSearchParams(location.hash.slice(1));
if(H.get('lang')) L=H.get('lang');
const first=D.ucs.find(u=>u.uc===H.get('uc'))||D.ucs.find(u=>u.current!=='done'&&u.current!=='backlog')||D.ucs[0];
selUC=first?first.uc:null;
selStep=H.get('step')||(first&&ALL.some(s=>s[0]===first.current)?first.current:null);
render();
</script></body></html>
"""


def page(data, lang):
    def js(obj):
        return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")
    return PAGE.replace("__DATA__", js(data)).replace("__I18N__", js(I18N)).replace("__LANG__", lang)


def main(argv=None):
    ap = argparse.ArgumentParser(description="ICONIX progress report (HTML)")
    ap.add_argument("--root", help="project root (default: the folder of iconix.config.yaml)")
    ap.add_argument("--out", help="output file (default: <root>/iconix-progress.html)")
    ap.add_argument("--lang", choices=("en", "vi"), default="en", help="language shown first")
    ap.add_argument("--uc", nargs="*", help="only these UC IDs")
    ap.add_argument("--no-content", action="store_true", help="list artifacts without embedding their content")
    ap.add_argument("--no-svg", action="store_true", help="show PlantUML source instead of rendering it")
    a = ap.parse_args(argv)
    found = _common.find_config()
    root = a.root or (os.path.dirname(os.path.abspath(found)) if found else None)
    if not root or not os.path.isfile(os.path.join(root, "iconix.config.yaml")):
        _common.emit({"status": "error", "error": "no iconix.config.yaml (give --root)"})
        return 2
    data = build(root, set(a.uc) if a.uc else None, content=not a.no_content, svg=not a.no_svg)
    if not data["ucs"]:
        _common.emit({"status": "error", "error": "no use case in use-cases/"})
        return 2
    out = a.out or os.path.join(root, "iconix-progress.html")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(page(data, a.lang))
    _common.emit({"status": "ok", "out": out, "ucs": [
        {"uc": u["uc"], "current": u["current"], "steps": {k: v[0] for k, v in u["states"].items()}}
        for u in data["ucs"]]})
    return 0


if __name__ == "__main__":
    sys.exit(main())
