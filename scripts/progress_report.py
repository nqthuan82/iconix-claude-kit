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
import hashlib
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
LOOPS = [("chg", "REQChange"), ("bug", "BugTriage"), ("ct", "ConcurrentResolve"), ("esc", "Escalate")]  # side flows, as on the kit's state machine page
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


def ct_state(uc, files, texts, runs):
    """Concurrent-touch reports (change-impact/CT-*.md) that name the UC: done once the UC's M2 is approved."""
    def in_flight(text):  # a list item of the report's "In-flight UCs" that starts with the UC; no section: anywhere
        if "## In-flight UCs" not in text:
            return cites(text, uc)
        part = text.split("## In-flight UCs", 1)[-1].split("\n## ", 1)[0]
        return any(re.match(r"\s*[-*|]\s*\**\s*" + re.escape(uc) + r"(?![0-9])", line) for line in part.splitlines())

    def accepted_in(text):  # CT-ACCEPT IDs on a line, or in a ### block, that names the UC
        out = {a for line in text.splitlines() if cites(line, uc) for a in re.findall(r"CT-ACCEPT-\d+", line)}
        for block in re.split(r"\n(?=#{2,3} )", text):
            if block.startswith("### ") and cites(block, uc):
                out.update(re.findall(r"CT-ACCEPT-\d+", block))
        return out
    rels = [rel for rel, _s, _r in files if os.path.basename(rel).startswith("CT-") and in_flight(texts.get(rel, ""))]
    if not rels:
        return ("todo", "none"), []
    accepted = sorted({a for r in rels for a in accepted_in(texts.get(r, ""))})
    note = "%d" % len(rels) + ("; " + ", ".join(accepted) if accepted else "")
    if any(a for _r, _v, a in runs["M2"]):
        return ("done", "ct:" + note), rels
    return ("current", "ct_open:" + note), rels


def esc_state(uc, num, files, texts, cycle):
    """Phase 9 escalations: the cycle log's cap hit, a BLOCK MERGE verdict, or an escalation in its iteration log."""
    found, rels = [], []
    if cycle:
        text = texts.get(cycle["rel"], "")
        if re.search(r"Cap hit\?\*\*:?\s*Yes", text, re.I):
            found.append("cap")
        if any(v == "BLOCK MERGE" for _n, v in cycle["rows"]):
            found.append("block")
        log = text.split("## Iteration log", 1)[-1].split("\n## ", 1)[0] if "## Iteration log" in text else ""
        if any(re.search(r"escalat", line, re.I) and "<" not in line for line in log.splitlines()):
            found.append("log")
        if found:
            rels.append(cycle["rel"])
    for rel, _s, _r in files:
        if rel.startswith("reviews/") and num_in_name(rel, num) and "BLOCK MERGE" in texts.get(rel, ""):
            rels.append(rel)
            if "block" not in found:
                found.append("block")
    if not found:
        return ("todo", "none"), []
    return ("done" if cycle and cycle["merged"] else "current", "esc:" + ", ".join(found)), rels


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


# ---------------------------------------------------------------- change flows and bugs as rows of their own

FAR = float("inf")


def _time(root, rel, first=True):
    """Commit time of rel's first (or last) commit; None outside git or for a file git does not know."""
    args = ["log", "--format=%ct"] + (["--diff-filter=A"] if first else ["-1"]) + ["--", rel]
    out = (git(root, *args) or "").split()
    return int(out[-1]) if out else None


def _day(text, end=False):
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", text or "")
    if not m:
        return None
    d = datetime.datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)), 23 if end else 0, 59 if end else 0)
    return d.timestamp()


def _ids(text, prefix, types):
    return re.findall(r"%s-(?:%s)-\d+" % (re.escape(prefix), "|".join(types)), text)


def _files_for(ids, files):
    out = []
    for ident in ids:
        out += [rel for rel, _s, _r in files if ident in os.path.basename(rel) and rel not in out]
    return out


def _changed_between(root, rels, base, head, texts):
    """[{rel, state, diff}] of rels that differ between commit base and commit head (head None = working tree)."""
    out = []
    for rel in rels:
        old = git(root, "show", "%s:%s" % (base, rel)) if base else None
        new = git(root, "show", "%s:%s" % (head, rel)) if head else (texts.get(rel) or read(os.path.join(root, rel)))
        if old == new or new is None:
            continue
        lines = list(difflib.unified_diff((old or "").splitlines(), new.splitlines(), (base or "")[:7] or "none",
                                          (head or "now")[:7], n=2, lineterm=""))
        if len(lines) > MAX_DIFF_LINES:
            lines = lines[:MAX_DIFF_LINES] + ["... (%d more lines)" % (len(lines) - MAX_DIFF_LINES)]
        out.append({"rel": rel, "state": "new" if old is None else "changed", "diff": "\n".join(lines)})
    return out


def ci_flows(root, files, texts, prefix):
    """One row per change-impact report: requirement or design change, its re-run gates and what it changed."""
    reports = []
    for gate, key, rel, text in gate_guard.gate_reports(root):
        t = _time(root, rel)
        reports.append((gate, rel, t if t is not None else (_day(key[0]) or 0) + 43200 + key[1]))
    out = []
    for rel, _s, _r in files:
        if not re.match(r"change-impact/CI-", rel):
            continue
        text = texts.get(rel, "")
        trigger = section(text, "Trigger")
        changed = re.search(r"\*\*Changed artifacts?:\*\*([^\n]*)", trigger)
        changed = changed.group(1) if changed else trigger
        summary = re.search(r"\*\*Change summary:\*\*\s*([^\n]*)", trigger)
        status = re.search(r"\*\*Status:\*\*\s*([^\n]*)", text)
        has_status = status is not None
        status = status.group(1).strip() if status else ""
        is_open = status.lower().startswith("open")
        reason = re.search(r"\*\*Closing reason:\*\*\s*([^\n]*)", text)
        rerun = set(re.findall(r"\bM[123]\b", reason.group(1))) if reason else set()
        req_ids = _ids(changed, prefix, ["REQ", "UC"])
        kind = "req" if req_ids or not _ids(changed, prefix, ["RB", "SD", "ADR"]) else "design"
        ucs = sorted(set(_ids(changed, prefix, ["UC"])))
        if not ucs:
            ucs = sorted(set(_ids(section(text, "Affected artifacts"), prefix, ["UC"])))
        t_open = _time(root, rel)
        t_open = t_open if t_open is not None else (_day(os.path.basename(rel)) or 0)
        t_close = FAR
        if not is_open:
            t_close = _time(root, rel, first=False) or _day(status, end=True) or FAR
        steps, arts = [["in", "done", ""], ["imp", "done", ""]], {"in": _files_for(_ids(changed, prefix, ["REQ", "UC", "RB", "SD", "ADR"]), files), "imp": [rel]}
        waiting = False
        for g, sid in (("M1", "m1"), ("M2", "m2"), ("M3", "m3")):
            if g == "M1" and kind == "design":
                steps.append([sid, "skipped", "design"])
                arts[sid] = []
                continue
            if rerun and g not in rerun:  # the closing reason names the gates the flow re-ran
                steps.append([sid, "skipped", "not_rerun"])
                arts[sid] = []
                continue
            runs = [(r, gate_guard.report_entry(texts.get(r) or read(os.path.join(root, r)), u)) for gg, r, t in reports
                    if gg == g and t_open <= t <= t_close for u in ucs]
            runs = [(r, e) for r, e in runs if e[0]]
            arts[sid] = sorted({r for r, _e in runs})
            approved = [r for r, e in runs if e[2]]
            if approved:
                steps.append([sid, "done", "approved:" + approved[-1]])
            elif runs:
                steps.append([sid, "current" if is_open else "inferred", "waiting:" + runs[-1][0]])
                waiting = waiting or is_open
            elif is_open and not waiting:
                steps.append([sid, "current", ""])
                waiting = True
            elif is_open:
                steps.append([sid, "todo", ""])
            else:
                steps.append([sid, "unknown", "no_run"])
        if not has_status:
            steps.append(["close", "unknown", "no_status"])
        else:
            steps.append(["close", "todo" if is_open else "done", "" if is_open else "closed:" + status])
        arts["close"] = [rel] if not is_open else []
        affected = section(text, "Affected artifacts")
        paths = re.findall(r"\x60([\w./-]+\.(?:md|puml|feature))\x60", affected)
        rels = sorted(set(p for p in paths if os.path.exists(os.path.join(root, p)) or git(root, "log", "-1", "--format=%H", "--", p))
                      | set(_files_for(_ids(affected, prefix, ["REQ", "UC", "RB", "SD", "TC", "ADR"]), files)))
        added = (git(root, "log", "--diff-filter=A", "--format=%H", "--", rel) or "").split()
        base = (git(root, "rev-parse", added[-1] + "^") or "").strip() if added else ""
        head = None if is_open else (git(root, "log", "-1", "--format=%H", "--", rel) or "").strip() or None
        out.append({"id": os.path.splitext(os.path.basename(rel))[0], "kind": kind, "title": summary.group(1) if summary else "",
                    "ucs": ucs, "open": is_open, "steps": steps, "artifacts": arts,
                    "changed": _changed_between(root, rels, base, head, texts) if base else [],
                    "window": [os.path.basename(rel)[3:13], "" if is_open else (re.search(r"\d{4}-\d{2}-\d{2}", status) or [""])[0]]})
    return out


def bug_rows(root, files, texts, prefix, cis):
    """One row per bug: a bug report, or a triage review with no report. Steps follow its Type."""
    reviews = []
    base = os.path.join(root, "reviews")
    for name in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        if "-bug-" in name and name.endswith(".md"):
            rel = "reviews/" + name
            texts.setdefault(rel, read(os.path.join(base, name)))
            reviews.append(rel)
    subjects = (git(root, "log", "--all", "--format=%s") or "") + "\n" + \
               (git(root, "branch", "-a", "--format=%(refname:short)") or "")
    rows = []
    reports = [rel for rel, _s, _r in files if rel.startswith("bug-reports/")]
    linked = set()
    for rel in reports + reviews:
        name = os.path.splitext(os.path.basename(rel))[0]
        if rel in linked:
            continue
        if rel.startswith("bug-reports/"):
            report = rel
            slug = re.sub(r"^BUG-\d{4}-\d{2}-\d{2}-?", "", name)
            triage = [r for r in reviews if name in texts.get(r, "") and "Bug-fix verification" not in texts.get(r, "")[:400]]
        else:
            report = None
            slug = re.sub(r"^REVIEW-\d{4}-\d{2}-\d{2}-bug-?", "", name)
            if any(name in texts.get(r, "") for r in reports):
                continue
            triage = [rel]
        linked.update(triage)
        block = section(texts.get(triage[-1], ""), "Bug triage") if triage else ""
        typ = re.search(r"Type\s*([12])", block)
        typ = typ.group(1) if typ else ""
        ucs = sorted(set(_ids(block or texts.get(report or rel, ""), prefix, ["UC"])))
        steps = [["bug", "done", ""]] if report else [["bug", "skipped", "no_report"]]
        arts = {"bug": [report] if report else []}
        steps.append(["tri", "done" if triage else "current", ("type:" + typ) if typ else ""])
        arts["tri"] = triage
        closed = report and "## Closure" in texts.get(report, "")
        if typ == "1":
            verify = [r for r in reviews if slug and slug in os.path.basename(r) and "Bug-fix verification" in texts.get(r, "")]
            branch = bool(slug) and re.search(r"(bugfix|hotfix)/T1-%s" % re.escape(slug), subjects) is not None
            merged = bool(slug) and re.search(r"[Mm]erge.*%s" % re.escape(slug), subjects) is not None
            steps.append(["p93", "done" if verify or merged else ("current" if branch else "unknown"), "git" if branch else "nogit"])
            steps.append(["p92", "done" if verify else ("current" if branch and not merged else "unknown"), ""])
            steps.append(["p94", "done" if merged else "unknown", ""])
            arts.update({"p93": [], "p92": verify, "p94": []})
            kind = "bug1"
        elif typ == "2":
            keys = [k for k in (name, slug and "bug-" + slug, report) if k]
            ci = [c for c in cis if any(k in texts.get("change-impact/%s.md" % c["id"], "") for k in keys)]
            steps.append(["chg", ("current" if ci[-1]["open"] else "done") if ci else "current",
                          ("linked:" + ci[-1]["id"]) if ci else "no_link"])
            steps.append(["close", "done" if closed else "todo", ""])
            arts.update({"chg": ["change-impact/%s.md" % c["id"] for c in ci], "close": [report] if closed else []})
            kind = "bug2"
        else:
            kind = "bug"
        title = re.search(r"^#\s+(.*)$", texts.get(report or rel, ""), re.M)
        is_open = not (closed or (kind == "bug1" and steps[-1][1] == "done"))
        rows.append({"id": name, "kind": kind, "title": title.group(1).strip() if title else "", "ucs": ucs,
                     "open": is_open, "steps": steps, "artifacts": arts, "changed": [], "window": ["", ""]})
    return rows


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


# ---------------------------------------------------------------- translations (written by an agent, read here)

TRANS_DIR = "translations"
TR_HEAD = re.compile(r"\A<!-- translation-source: (\S+) sha256=([0-9a-f]{64}) -->\r?\n?")


def source_sha(text):
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def tr_rel(lang, rel):
    return "%s/%s/%s" % (TRANS_DIR, lang, rel)


def translation(root, lang, rel, source_text):
    """(body, stale) of the translation of rel into lang, or None when there is none. The translation file
    starts with "<!-- translation-source: <rel> sha256=<sha of the source when it was translated> -->"."""
    text = read(os.path.join(root, tr_rel(lang, rel)))
    if not text:
        return None
    head = TR_HEAD.match(text)
    body = text[head.end():] if head else text
    return body, not head or head.group(2) != source_sha(source_text)


def translatable(rel):
    return rel.endswith((".md", ".feature"))


# What a reviewer reads; generated tables (test-matrix, test plan, gate reports, TCs) only with --only all.
TRANSLATE_DEFAULT = ("use-cases", "requirements", "features", "analysis-notes", "edge-case-reports", "adrs",
                     "glossary.md", "change-impact", "reviews", "bug-reports")


def report_rels(data, only=None):
    """The report's translatable artifacts: of the selected UCs and of the flows that touch them, in the
    folders of only (TRANSLATE_DEFAULT when None; "all" for every folder)."""
    ucs = {u["uc"] for u in data["ucs"]}
    rels = set()
    for u in data["ucs"]:
        rels.update(r for v in u["artifacts"].values() for r in v)
    for f in data["flows"]:
        if ucs.intersection(f["ucs"]):
            rels.update(r for v in f["artifacts"].values() for r in v)
            rels.update(c["rel"] for c in f["changed"])
    keep = None if only == ["all"] else tuple(only or TRANSLATE_DEFAULT)
    return sorted(r for r in rels if translatable(r) and (keep is None or r.split("/")[0] in keep))


def translate_list(root, lang, rels):
    """The report's artifacts with no translation into lang, or one older than its source."""
    missing, stale = [], []
    for rel in rels:
        text = read(os.path.join(root, rel))
        if not text:
            continue
        found = translation(root, lang, rel, text)
        item = {"rel": rel, "out": tr_rel(lang, rel), "chars": len(text)}
        if found is None:
            missing.append(item)
        elif found[1]:
            stale.append(item)
    chars = sum(i["chars"] for i in missing + stale)
    return {"status": "ok", "lang": lang, "missing": missing, "stale": stale, "chars": chars,
            "tokens_estimate": chars // 2}  # about chars/4 read plus the same written


def translate_stamp(root, lang, rels):
    """Write the source's sha256 into the first line of each translation (run after the agent wrote it)."""
    done, errors = [], []
    for rel in rels:
        path = os.path.join(root, tr_rel(lang, rel))
        text, src = read(path), read(os.path.join(root, rel))
        if not text or not src:
            errors.append(rel)
            continue
        head = TR_HEAD.match(text)
        body = text[head.end():] if head else text
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("<!-- translation-source: %s sha256=%s -->\n%s" % (rel, source_sha(src), body.lstrip("\n")))
        done.append(rel)
    return {"status": "ok" if not errors else "error", "stamped": done, "missing": errors}


def translations(root, rels, texts):
    """{lang: {rel: {"html", "stale"}}} for every language folder under translations/."""
    base = os.path.join(root, TRANS_DIR)
    out = {}
    for lang in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        for rel in rels:
            if not translatable(rel):
                continue
            src = texts.get(rel) or read(os.path.join(root, rel))
            found = translation(root, lang, rel, src)
            if found:
                body, stale = found
                out.setdefault(lang, {})[rel] = {"html": content_html(rel, body, ""), "stale": stale}
    return out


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
        if uc["release"].lower().startswith("backlog"):
            loops["ct"], arts["ct"], loops["esc"], arts["esc"] = ("todo", "backlog"), [], ("todo", "backlog"), []
        else:
            loops["ct"], arts["ct"] = ct_state(uc["uc"], files, texts, runs)
            loops["esc"], arts["esc"] = esc_state(uc["uc"], uc["num"], files, texts, cycle)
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
    cis = ci_flows(root, files, texts, prefix)
    flows = cis + bug_rows(root, files, texts, prefix, cis)
    for f in flows:
        used.update(r for v in f["artifacts"].values() for r in v)
    rendered = svgs(root, sorted(r for r in used if r.endswith(".puml"))) if content and svg else {}
    contents = {rel: content_html(rel, texts.get(rel) or read(os.path.join(root, rel)), rendered.get(rel, ""))
                if content else "" for rel in sorted(used)}
    trans = translations(root, sorted(used), texts) if content else {}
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
        "steps": [list(s) for s in STEPS], "loops": [list(s) for s in LOOPS], "ucs": data_ucs, "flows": flows, "trans": trans, "contents": contents, "locked": list(LOCKED),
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
        "step.ct": "Concurrent touch", "step.esc": "Escalate to Architect",
        "d.ct": "At M2, Traceability compares the classes, boundaries and database containers this UC writes with the other UCs in flight (change-impact/CT-*.md). The Architect resolves a HIGH conflict, or the user accepts it as CT-ACCEPT-NNN, before M2 is approved.",
        "d.esc": "In Phase 9: the iteration cap is hit, the Reviewer says BLOCK MERGE, or a finding needs a design decision. The Architect decides; a design change goes through /iconix-impact.",
        "x.ct": "→ Architect resolves, or the user accepts (CT-ACCEPT), then M2", "x.esc": "→ Architect, then a design change (M2) or back to 9.3",
        "n.ct": "Concurrent-touch reports naming this UC; M2 approved. Reports, accepted:", "n.ct_open": "Concurrent-touch reports naming this UC; M2 not approved yet. Reports, accepted:",
        "n.esc": "Escalation found (cap = iteration cap hit, block = BLOCK MERGE, log = escalation in the iteration log):",
        "n.none": "No report for this UC.", "n.open": "Open change flows:", "n.closed": "Change flows, all closed:",
        "n.untriaged": "Bug reports not triaged yet:", "n.bugs": "Triaged:",
        "flows": "Change flows and bugs", "noflows": "No change-impact report and no bug yet.",
        "fid": "ID", "fkind": "Kind", "fucs": "Use cases", "fstatus": "Status", "fsteps": "Steps", "ftitle": "Summary",
        "f.open": "open", "f.closed": "closed", "window": "Time window", "seeflow": "Open the flow",
        "k.req": "Requirement change", "k.design": "Design change", "k.bug1": "Bug Type 1", "k.bug2": "Bug Type 2",
        "k.bug": "Bug, not triaged", "s.unknown": "Cannot tell",
        "f.in": "Input", "f.imp": "Impact analysis", "f.close": "Closed", "f.bug": "Bug report", "f.tri": "Triage",
        "fd.in": "What started the flow: the changed REQ, UC, RB, SD or ADR named in the report's Trigger.",
        "fd.imp": "/iconix-impact: the change-impact report with the blast radius and the dispatch order.",
        "fd.m1": "M1 re-run, scoped to the changed UCs (gate reports of the affected UCs inside the flow's time window).",
        "fd.m2": "M2 re-run, scoped (gate reports of the affected UCs inside the flow's time window).",
        "fd.m3": "M3 re-run, scoped (gate reports of the affected UCs inside the flow's time window).",
        "fd.close": "The Orchestrator closes the report once the re-run gates are approved; Phase 9 then goes on in the UC's own row.",
        "fd.bug": "The bug report (bug-reports/BUG-*.md), written from the bug report template.",
        "fd.tri": "The Reviewer's triage (reviews/REVIEW-*-bug-*.md): Type 1 code defect or Type 2 design defect.",
        "fd.p93": "Type 1 fix on a bugfix/T1-* branch (found in git by the bug's slug).",
        "fd.p92": "Bug-fix verification by the Reviewer.", "fd.p94": "The fix merged (a merge commit naming the bug's slug).",
        "fd.chg": "Type 2: the change-impact report that cites this bug.",
        "bf.changed": "changed in this flow", "bf.new": "created in this flow",
        "tr.note": "Translation. The original is authoritative.", "tr.orig": "Original.", "tr.stale": "Outdated: the original changed after it was translated.",
        "tr.show": "Show the translation", "tr.showorig": "Show the original", "tr.badge": "translated", "tr.badgeold": "translation outdated",
        "fchanged": "Artifacts this flow changed", "fchanged.d": "Affected artifacts of the report, compared between the commit before the report and the commit that closed it (or the working tree while it is open).",
        "n.no_run": "No gate report of the affected UCs inside the flow's time window: cannot tell.",
        "n.not_rerun": "Not re-run: the closing reason names only the other gates.", "n.design": "Design change: M1 is not re-run.",
        "n.no_status": "The report has no Status line (older kit): cannot tell whether it is closed.",
        "n.closed": "Closed:", "n.type": "Type", "n.linked": "Linked change flow:", "n.no_link": "No change-impact report cites this bug yet.",
        "n.git": "A bugfix branch was found in git.", "n.nogit": "No bugfix branch for this bug found in git.", "n.no_report": "Triage review with no bug report file.",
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
        "step.ct": "Chạm đồng thời", "step.esc": "Chuyển lên Architect",
        "d.ct": "Ở M2, Traceability so các class, boundary và database container mà UC này ghi với các UC khác đang làm (change-impact/CT-*.md). Architect giải quyết xung đột HIGH, hoặc người dùng chấp nhận nó thành CT-ACCEPT-NNN, trước khi M2 được duyệt.",
        "d.esc": "Ở Phase 9: chạm giới hạn số vòng, Reviewer kết luận BLOCK MERGE, hoặc một finding cần quyết định thiết kế. Architect quyết định; thay đổi thiết kế đi qua /iconix-impact.",
        "x.ct": "→ Architect giải quyết, hoặc người dùng chấp nhận (CT-ACCEPT), rồi M2", "x.esc": "→ Architect, rồi thay đổi thiết kế (M2) hoặc quay lại 9.3",
        "n.ct": "Báo cáo chạm đồng thời nêu UC này; M2 đã duyệt. Số báo cáo, đã chấp nhận:", "n.ct_open": "Báo cáo chạm đồng thời nêu UC này; M2 chưa duyệt. Số báo cáo, đã chấp nhận:",
        "n.esc": "Có chuyển lên (cap = chạm giới hạn số vòng, block = BLOCK MERGE, log = ghi chuyển lên trong iteration log):",
        "n.none": "Không có báo cáo nào cho UC này.", "n.open": "Vòng thay đổi đang mở:", "n.closed": "Các vòng thay đổi, đã đóng hết:",
        "n.untriaged": "Báo cáo bug chưa phân loại:", "n.bugs": "Đã phân loại:",
        "flows": "Vòng thay đổi và bug", "noflows": "Chưa có báo cáo change-impact hay bug nào.",
        "fid": "ID", "fkind": "Loại", "fucs": "Use case", "fstatus": "Trạng thái", "fsteps": "Các bước", "ftitle": "Tóm tắt",
        "f.open": "đang mở", "f.closed": "đã đóng", "window": "Khoảng thời gian", "seeflow": "Mở vòng",
        "k.req": "Thay đổi yêu cầu", "k.design": "Thay đổi thiết kế", "k.bug1": "Bug Type 1", "k.bug2": "Bug Type 2",
        "k.bug": "Bug, chưa phân loại", "s.unknown": "Không xác định",
        "f.in": "Đầu vào", "f.imp": "Phân tích ảnh hưởng", "f.close": "Đóng", "f.bug": "Báo cáo bug", "f.tri": "Phân loại",
        "fd.in": "Điều khởi động vòng: REQ, UC, RB, SD hoặc ADR bị thay đổi, ghi trong mục Trigger của báo cáo.",
        "fd.imp": "/iconix-impact: báo cáo change-impact với blast radius và thứ tự dispatch.",
        "fd.m1": "Chạy lại M1, giới hạn ở các UC bị đổi (báo cáo gate của các UC bị ảnh hưởng trong khoảng thời gian của vòng).",
        "fd.m2": "Chạy lại M2, giới hạn (báo cáo gate của các UC bị ảnh hưởng trong khoảng thời gian của vòng).",
        "fd.m3": "Chạy lại M3, giới hạn (báo cáo gate của các UC bị ảnh hưởng trong khoảng thời gian của vòng).",
        "fd.close": "Orchestrator đóng báo cáo khi các gate chạy lại đã được duyệt; Phase 9 tiếp tục ở dòng của UC.",
        "fd.bug": "Báo cáo bug (bug-reports/BUG-*.md), viết theo template báo cáo bug.",
        "fd.tri": "Reviewer phân loại (reviews/REVIEW-*-bug-*.md): Type 1 lỗi code hoặc Type 2 lỗi thiết kế.",
        "fd.p93": "Sửa Type 1 trên nhánh bugfix/T1-* (tìm trong git theo slug của bug).",
        "fd.p92": "Reviewer kiểm tra bản sửa bug.", "fd.p94": "Bản sửa đã merge (merge commit có slug của bug).",
        "fd.chg": "Type 2: báo cáo change-impact trích bug này.",
        "bf.changed": "sửa trong vòng này", "bf.new": "tạo trong vòng này",
        "tr.note": "Bản dịch. Bản gốc là căn cứ.", "tr.orig": "Bản gốc.", "tr.stale": "Bản dịch cũ: bản gốc đã đổi sau khi dịch.",
        "tr.show": "Xem bản dịch", "tr.showorig": "Xem bản gốc", "tr.badge": "có bản dịch", "tr.badgeold": "bản dịch cũ",
        "fchanged": "Artifact vòng này đã sửa", "fchanged.d": "Các artifact bị ảnh hưởng ghi trong báo cáo, so giữa commit trước khi có báo cáo và commit đóng báo cáo (hoặc working tree khi còn mở).",
        "n.no_run": "Không có báo cáo gate nào của các UC bị ảnh hưởng trong khoảng thời gian của vòng: không xác định được.",
        "n.not_rerun": "Không chạy lại: lý do đóng chỉ nêu các gate khác.", "n.design": "Thay đổi thiết kế: không chạy lại M1.",
        "n.no_status": "Báo cáo không có dòng Status (kit cũ): không biết đã đóng chưa.",
        "n.closed": "Đã đóng:", "n.type": "Type", "n.linked": "Vòng thay đổi liên kết:", "n.no_link": "Chưa có báo cáo change-impact nào trích bug này.",
        "n.git": "Tìm thấy nhánh bugfix trong git.", "n.nogit": "Không tìm thấy nhánh bugfix của bug này trong git.", "n.no_report": "Review phân loại không có file báo cáo bug.",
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
.st-skipped{background:#a5d6a7;color:#1b5e20}.st-unknown{background:#fff;color:#757575;border:1px dashed #9e9e9e}
.chip{display:inline-block;padding:2px 6px;margin:1px;border-radius:3px;font-size:11px}
table.ov td.fid{text-align:left;cursor:pointer;white-space:nowrap}table.ov td.ft{text-align:left;max-width:420px}
.uclink{cursor:pointer;text-decoration:underline;color:#1565c0}.st-todo{background:#e0e0e0;color:#9e9e9e;cursor:not-allowed}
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
.b-locked{background:#ffebee;color:#c62828}.b-tr{background:#ede7f6;color:#4527a0}.b-trold{background:#fce4ec;color:#880e4f}
.trnote{background:#ede7f6;border-left:3px solid #7e57c2;padding:4px 8px;margin:4px 0;font-size:12px}.trbtn{margin-left:8px;font-size:11px;cursor:pointer}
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
<h2 data-t="flows"></h2><div id="fl"></div>
<h2 id="uctitle"></h2><div class="flow" id="flow"></div><div id="panel"></div>
</main>
<script type="application/json" id="data">__DATA__</script>
<script type="application/json" id="i18n">__I18N__</script>
<script>
const D=JSON.parse(document.getElementById('data').textContent);
const I=JSON.parse(document.getElementById('i18n').textContent);
let L=localStorage.getItem('iconix-progress-lang')||'__LANG__';
let selUC=null, selStep=null, selFlow=null;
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
  document.getElementById('legend').innerHTML=['done','inferred','current','skipped','unknown','todo'].map(s=>'<span><i class="st-'+s+'"></i>'+T('s.'+s)+'</span>').join('');
  let h='<table class="ov"><tr><th>'+T('uc')+'</th><th>'+T('release')+'</th>'+ALL.map(s=>'<th>'+T('step.'+s[0])+'</th>').join('')+'</tr>';
  for(const u of D.ucs){
    h+='<tr class="'+(u.uc===selUC?'sel':'')+'"><td class="ucname" data-uc="'+u.uc+'">'+esc(u.uc)+' '+esc(u.title)+'</td><td>'+esc(u.release)+'</td>';
    for(const s of ALL){ const st=u.states[s[0]][0], loop=s[0] in u.counts;
      const mark=st==='todo'?'·':(loop?u.counts[s[0]]+(st==='current'?' ●':''):(st==='current'?'●':'✓'));
      h+='<td><span class="cell st-'+st+'" '+(st==='todo'?'':'data-uc="'+u.uc+'" data-step="'+s[0]+'"')+' title="'+esc(T('s.'+st))+'">'+mark+'</span></td>'; }
    h+='</tr>'; }
  document.getElementById('ov').innerHTML=h+'</table>';
  document.querySelectorAll('#ov [data-uc]').forEach(e=>e.onclick=()=>pickUC(e.dataset.uc,e.dataset.step));
  let f='<table class="ov"><tr><th>'+T('fid')+'</th><th>'+T('fkind')+'</th><th>'+T('fucs')+'</th><th>'+T('fstatus')+'</th><th>'+T('fsteps')+'</th><th>'+T('ftitle')+'</th></tr>';
  for(const x of D.flows){
    f+='<tr class="'+(x.id===selFlow?'sel':'')+'"><td class="fid" data-flow="'+esc(x.id)+'">'+esc(x.id)+'</td><td>'+T('k.'+x.kind)+'</td><td>'+x.ucs.map(u=>'<span class="uclink" data-uc="'+u+'">'+u+'</span>').join(' ')+'</td><td>'+T(x.open?'f.open':'f.closed')+'</td><td>'
      +x.steps.map(s=>'<span class="chip st-'+s[1]+'" title="'+esc(T('s.'+s[1]))+'">'+esc(T(label(s[0])))+'</span>').join('→')+'</td><td class="ft">'+esc(x.title.slice(0,160))+'</td></tr>'; }
  document.getElementById('fl').innerHTML=D.flows.length?f+'</table>':'<div class="note">'+T('noflows')+'</div>';
  document.querySelectorAll('#fl [data-flow]').forEach(e=>e.onclick=()=>pickFlow(e.dataset.flow));
  document.querySelectorAll('#fl [data-uc]').forEach(e=>e.onclick=()=>pickUC(e.dataset.uc));
  if(selFlow) renderFlow(); else renderUC();
}
function label(id){ return I.en['step.'+id]?'step.'+id:'f.'+id; }
function pickUC(uc,step){ selFlow=null; selUC=uc; const u=D.ucs.find(x=>x.uc===uc); selStep=step||(u&&ALL.some(s=>s[0]===u.current)?u.current:null); render(); }
function pickFlow(id){ selFlow=id; const x=D.flows.find(f=>f.id===id); const cur=x.steps.find(s=>s[1]==='current'); selStep=cur?cur[0]:x.steps[x.steps.length-1][0]; render(); }
function artList(rels, cmp, inflow){ let h='';
  for(const rel of rels){ const c=cmp&&cmp[rel]; let b='';
    if(c&&inflow) b='<span class="badge b-'+c.state+'">'+T('bf.'+c.state)+'</span>';
    else if(c){ const locked=c.state==='changed' && D.locked.includes(rel.split('/')[0]); b='<span class="badge b-'+(locked?'locked':c.state)+'">'+T(locked?'b.locked':'b.'+c.state)+'</span>'; }
    const tr=(D.trans[L]||{})[rel]; if(tr) b+='<span class="badge b-tr'+(tr.stale?' b-trold':'')+'">'+T(tr.stale?'tr.badgeold':'tr.badge')+'</span>';
    h+='<details data-rel="'+esc(rel)+'"><summary>'+esc(rel)+b+'</summary><div class="content"></div></details>'; }
  return h; }
function body(rel, orig){ const tr=(D.trans[L]||{})[rel];
  if(!tr) return D.contents[rel]||'';
  const bar='<div class="trnote">'+(orig?T('tr.orig'):T('tr.note'))+(tr.stale&&!orig?' <b>'+T('tr.stale')+'</b>':'')+' <button class="trbtn">'+(orig?T('tr.show'):T('tr.showorig'))+'</button></div>';
  return bar+(orig?(D.contents[rel]||''):tr.html); }
function fill(box, rel, cmp, orig){ const c=cmp&&cmp[rel]; let x=body(rel, orig);
  if(c&&c.diff) x='<details><summary>'+T('diff')+'</summary><pre class="diff">'+c.diff.split('\n').map(l=>'<span class="'+(l.startsWith('+')?'add':(l.startsWith('-')?'del':''))+'">'+esc(l)+'</span>').join('\n')+'</pre></details>'+x;
  box.innerHTML=x; box.querySelectorAll('[data-t]').forEach(e=>e.textContent=T(e.dataset.t));
  const b=box.querySelector('.trbtn'); if(b) b.onclick=()=>fill(box, rel, cmp, !orig); }
function wire(pn, cmp){ pn.querySelectorAll('details[data-rel]').forEach(d=>d.addEventListener('toggle',()=>{
    const box=d.querySelector('.content'); if(!d.open||box.dataset.done) return;
    fill(box, d.dataset.rel, cmp, false); box.dataset.done=1; })); }
function renderFlow(){
  const x=D.flows.find(f=>f.id===selFlow); const fl=document.getElementById('flow'), pn=document.getElementById('panel');
  document.getElementById('uctitle').textContent=x.id+' — '+T('k.'+x.kind)+' — '+T(x.open?'f.open':'f.closed');
  fl.innerHTML=x.steps.map((s,i)=>(i?'<span class="arrow">→</span>':'')+'<div class="box st-'+s[1]+(selStep===s[0]?' sel':'')+'" data-step="'+s[0]+'">'+T(label(s[0]))+'<small>'+T('s.'+s[1])+'</small></div>').join('');
  fl.querySelectorAll('.box').forEach(b=>b.onclick=()=>{selStep=b.dataset.step; renderFlow();});
  history.replaceState(null,'','#flow='+encodeURIComponent(x.id)+(selStep?'&step='+selStep:''));
  const s=x.steps.find(y=>y[0]===selStep); if(!s||s[1]==='todo'){ pn.innerHTML='<div class="panel">'+T('pick')+'</div>'; return; }
  const arts=x.artifacts[s[0]]||[];
  let h='<div class="panel"><h3>'+T(label(s[0]))+' <span class="badge st-'+s[1]+'">'+T('s.'+s[1])+'</span></h3>';
  h+='<div class="note">'+esc(T('fd.'+s[0]))+'</div>';
  if(s[2]) h+='<div class="note">'+esc(note(s[2]))+'</div>';
  if(x.title) h+='<div class="note"><b>'+esc(x.title)+'</b></div>';
  h+='<div class="note">'+T('fucs')+': '+x.ucs.map(u=>'<span class="uclink" data-uc="'+u+'">'+u+'</span>').join(' ')+(x.window[0]?' · '+T('window')+': '+esc(x.window[0])+' → '+esc(x.window[1]||'…'):'')+'</div>';
  h+='<h4>'+T('artifacts')+' ('+arts.length+')</h4><div class="art">'+(arts.length?artList(arts):'<div class="note">'+T('none')+'</div>')+'</div>';
  const cmp={}; x.changed.forEach(c=>cmp[c.rel]=c);
  if((s[0]==='close'||(x.open&&s[0]==='imp')) && x.changed.length) h+='<h4>'+T('fchanged')+' ('+x.changed.length+')</h4><div class="note">'+T('fchanged.d')+'</div><div class="art">'+artList(x.changed.map(c=>c.rel),cmp,true)+'</div>';
  pn.innerHTML=h+'</div>'; wire(pn,cmp);
  pn.querySelectorAll('[data-uc]').forEach(e=>e.onclick=()=>pickUC(e.dataset.uc));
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
    const tr=(D.trans[L]||{})[rel]; if(tr) b+='<span class="badge b-tr'+(tr.stale?' b-trold':'')+'">'+T(tr.stale?'tr.badgeold':'tr.badge')+'</span>';
    h+='<details data-rel="'+esc(rel)+'"><summary>'+esc(rel)+b+'</summary><div class="content"></div></details>'; }
  h+='</div>';
  if(selStep==='p91' && u.code.length) h+='<h4>'+T('code')+' ('+u.code.length+')</h4><pre>'+esc(u.code.join('\n'))+'</pre>';
  if(selStep==='chg'||selStep==='bug'){ const fs=D.flows.filter(f=>f.ucs.includes(u.uc)&&(selStep==='chg'?!f.kind.startsWith('bug'):f.kind.startsWith('bug')));
    if(fs.length) h+='<div class="note">'+T('seeflow')+': '+fs.map(f=>'<span class="uclink" data-flow="'+esc(f.id)+'">'+esc(f.id)+'</span>').join(' ')+'</div>'; }
  pn.innerHTML=h+'</div>';
  pn.querySelectorAll('[data-flow]').forEach(e=>e.onclick=()=>pickFlow(e.dataset.flow));
  wire(pn, u.compare);
}
document.querySelectorAll('[data-l]').forEach(b=>b.onclick=()=>{L=b.dataset.l; localStorage.setItem('iconix-progress-lang',L); render();});
const H=new URLSearchParams(location.hash.slice(1));
if(H.get('lang')) L=H.get('lang');
if(H.get('flow')&&D.flows.some(f=>f.id===H.get('flow'))){ selFlow=H.get('flow'); }
const first=D.ucs.find(u=>u.uc===H.get('uc'))||D.ucs.find(u=>u.current!=='done'&&u.current!=='backlog')||D.ucs[0];
selUC=first?first.uc:null;
selStep=H.get('step')||(first&&ALL.some(s=>s[0]===first.current)?first.current:null);
if(selFlow&&!H.get('step')){ pickFlow(selFlow); } else { render(); }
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
    ap.add_argument("--translate-list", metavar="LANG",
                    help="list the report's artifacts with no translation into LANG, or an outdated one (JSON)")
    ap.add_argument("--translate-stamp", nargs="+", metavar=("LANG", "REL"),
                    help="LANG REL...: write the source's sha256 into each translation's first line")
    ap.add_argument("--only", nargs="+", metavar="DIR",
                    help="with --translate-list: these top-level folders or files (default: the ones a reviewer "
                         "reads; 'all' for every artifact)")
    a = ap.parse_args(argv)
    found = _common.find_config()
    root = a.root or (os.path.dirname(os.path.abspath(found)) if found else None)
    if not root or not os.path.isfile(os.path.join(root, "iconix.config.yaml")):
        _common.emit({"status": "error", "error": "no iconix.config.yaml (give --root)"})
        return 2
    if a.translate_stamp:
        if len(a.translate_stamp) < 2:
            _common.emit({"status": "error", "error": "--translate-stamp LANG REL..."})
            return 2
        res = translate_stamp(root, a.translate_stamp[0], [r.replace("\\", "/") for r in a.translate_stamp[1:]])
        _common.emit(res)
        return 0 if res["status"] == "ok" else 1
    if a.translate_list:
        data = build(root, set(a.uc) if a.uc else None, content=False, svg=False)
        _common.emit(translate_list(root, a.translate_list, report_rels(data, a.only)))
        return 0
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
