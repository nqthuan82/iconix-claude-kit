#!/usr/bin/env python3
"""trace_refresh.py — rebuild the mechanical part of the traceability matrix and
orphan report from the registry and the artifact files.

Traceability calls it at every gate and every step check, so the ID chain and the
counts in `traceability-matrix.md` / `orphan-report.md` are never stale (a trial
left both files behind after some gates). The script only does what can be counted:
IDs, links, files and status words. Judgement (link defects, drift, conditions)
stays with the Traceability agent, which writes it outside the generated block.

What it reads (under the artifact root)
  ids.registry.md, requirements/, use-cases/, robustness/, sequence/, test-cases/,
  adrs/, nfr-annotations/, test-matrix.md, and the code under tests/ and src/
  (for TC IDs cited in test code); multi-repo: also <path>/<src_dir> and
  <path>/<test_dir> of each container with a path: in iconix.config.yaml.

Checks
  req_without_uc, uc_without_req, uc_without_rb, uc_without_tc,
  rb_without_uc, sd_without_uc, tc_without_uc,
  registry_missing_file, file_not_in_registry, duplicate_registry_ids,
  tc_status_stale     test code cites the TC but test-matrix.md still says pending /
                      not implemented / not run / todo / stub
  tc_claimed_no_code  test-matrix.md says Pass but no test code cites the TC
  tc_missing_test_file  a test file named in test-matrix.md does not exist (under the
                      artifact root or, multi-repo, under a container's path:)
  tc_doc_stale        test code cites the TC but its document still states a plan
                      ("Planned file", "no test exists yet"): the TC document holds
                      no implementation state, test-matrix.md does
  cycle_condition_open  a row of `## Gate conditions` in phase9-cycles/UC-XXX-cycle.md
                      where an owner has no report (done, handed back, carried,
                      decided, waived or n/a after the owner's name; a row with one
                      owner may give the word alone)
  package_rule_violation  a class-model relation, member type or SD message from a
                      class in one package to a class in another that the package
                      map's ## Dependency rules (checked) table forbids (Must not
                      use, or not in May use), unless the class is an exception
  package_rules_missing  the package map has no such table (advice)
  sd_operation_missing  an SD message (any SD, whatever --uc) that calls an operation
                      the class model does not have on that class or its parents:
                      usually an operation renamed or removed by a later UC
  class_name_duplicate  two classes of the class model (any UC) that show the same
                      name in different packages: their CLS ID would be the same,
                      and sd_operation_missing cannot tell them apart
  rb_connection_violation  a robustness-diagram link (any RB, whatever --uc) between
                      two kinds the ICONIX connection rules forbid: actor with
                      controller or entity, boundary with boundary or entity,
                      entity with entity (a controller must be between them);
                      kinds come from the actor / boundary / control / entity
                      keyword or stereotype, arrow direction is ignored
  cycle_log_uncommitted  the cycle log of a merged UC (merge commit in ## Exit) with
                      changes git has not committed (the Orchestrator commits
                      ## Exit before and after the 9.4 merge)
  e2e_evidence_missing  testing.e2e.enabled: a UC in Phase 9 with no passing run in
                      the cycle log's ## E2E evidence on its current code (a code
                      file changed since the run's commit), or a merged UC with no
                      passing run at all (merged before E2E: backfill); advice when
                      testing.e2e.on_fail is warn
  uc_over_one_page    words in the Basic and Alternate Course sections above
                      config use_cases.max_course_words (default 600)
  uc_split_signal     more basic steps or alternate courses than
                      use_cases.split_signal_steps / split_signal_alternates
                      (defaults 6 / 4)
  Both are split signals, not blockers: split the UC or record a reason.
  approved_changed_without_impact  a UC, RB, SD, REQ, or a BR / NFR entry a UC
                      applies, changed (commit or uncommitted edit) after the approval
                      that locks it, outside a change flow;
                      an Accepted ADR with an uncommitted change (gate_guard.py --check)
  tc_course_over_limit  more TCs on one course of a UC than
                      testing.max_tcs_per_course_step (default 10) times the
                      course's steps (basic: numbered steps; alternate course X:
                      its X1, X2 … rows). TCs the registry dates on or before
                      the UC's latest READY M3 run raise the course's limit to
                      their number, so an older course may keep them but not grow
  br_without_examples rule in docs/business-rules.md with fewer than 2 examples
                      (BR-NNN.N lines) or none marked (edge); rules under
                      "Candidate missing rules" are skipped
  example_unconfirmed example line without "confirmed <date>"
  example_without_tc  example ID that no test case cites
  The three are project-wide; each UC row also lists its own: `rules` (the
  rules it applies: a BR cited in a sentence that names another UC belongs to
  that UC), `examples_unconfirmed` and `examples_without_tc` for those rules.
  With config requirements.rule_examples: optional the three are advice only.
  With security.enabled: true (security-reference.md):
  uc_security_unclassified  current-release UC without a "Security relevant:" line
  threat_model_missing      relevant UC without threat-models/<UC>-threats.md
  threat_without_control    threat row with no control that is not "accepted"
  security_signoff_missing  security.signoff_role set and the Sign-off line is
                            pending or a placeholder
  security_tc_missing       control row whose "Verified by TC" names no existing
                            TC (a TC may also cite it: "Security controls: <UC> C1")
  With security.on_fail: warn the five are advice only.

Also reported per UC: TC counts per course (`tc_courses`, from each TC's
"Use Case: … (course: …)" line), course size (`size`), and the gate runs that
put the UC in their Scope (`gate_runs`: the Scope line's first sentence, outside
parentheses and before "not in scope" / "out of scope"; report, gate, the UC's
verdict from a "Verdict per UC" table row, else the Recommendation, and the
report's "Run kind:" line — first, fix, improvement, user-change — in date order),
with the config `milestones.max_revisions_per_artifact` as `max_runs`.

Usage
  trace_refresh.py [--uc ID ...] [--write] [--strict] [--date YYYY-MM-DD]
    --uc     limit the UC chain table to these UCs (checks stay project-wide)
    --write  replace the generated block in traceability-matrix.md and
             orphan-report.md (between the trace_refresh markers; inserted under
             the title when absent, file created when missing)
    --strict exit 1 when any check other than the split signals has findings

Output JSON
  {"prefix", "date", "status": "ok" | "findings",
   "max_runs": n,
   "uc_chain": [{"uc", "title", "release", "reqs", "rbs", "sds", "tcs",
                 "tc_types", "tc_courses", "size", "gate_runs", "adrs", "nfrs"}],
   "checks": {<name>: [items]}, "counts": {<name>: n},
   "provenance": {"kit_version", "config_commit", "config_uncommitted", "branch", "head",
                  "agents", "agents_fingerprint", "policy_sources"},
   "policy": {"citations": [{"source", "cited_by"}], "conflicts": [{"artifact", "text"}]}}
  provenance and policy feed the gate report's ## Provenance, ## Policies consulted and
  ## Policy conflicts; they never count as findings.

Exit codes: 0 ok · 1 findings with --strict · 2 IO / parse error.
"""

import argparse
import datetime
import glob
import hashlib
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common  # noqa: E402
import ids  # noqa: E402
import gate_guard  # noqa: E402

BEGIN = "<!-- trace_refresh:begin (generated by .claude/scripts/trace_refresh.py; edit outside this block) -->"
END = "<!-- trace_refresh:end -->"
FOLDERS = {
    "REQ": ("requirements", ".md"),
    "UC": ("use-cases", ".md"),
    "RB": ("robustness", ".puml"),
    "SD": ("sequence", ".puml"),
    "TC": ("test-cases", ".md"),
    "ADR": ("adrs", ".md"),
}
CODE_DIRS = ("tests", "src")
CODE_EXT = (".cs", ".ts", ".tsx", ".js", ".jsx", ".py", ".java", ".kt", ".go", ".rb", ".php",
            ".feature", ".fs", ".scala", ".swift", ".rs", ".cpp", ".c", ".h")
SKIP_DIRS = {"node_modules", "bin", "obj", ".git", "dist", "build", "target", "__pycache__", ".venv", "venv"}
PENDING_RE = re.compile(r"pending|not implemented|not run|\btodo\b|\bstub\b", re.I)
PASS_RE = re.compile(r"\bpass", re.I)
DOC_PLAN_RE = re.compile(r"no (?:code and no )?tests? exists? yet|planned (?:test )?file", re.I)
REPORT_WORD = r"(?:done|handed[ -]back|carried|decided|waived|n/a)"
OWNER_SPLIT_RE = re.compile(r"\s*(?:\+|/|,|&|\band\b)\s*", re.I)
SIGNALS = ("uc_over_one_page", "uc_split_signal")
EXAMPLE_CHECKS = ("br_without_examples", "example_unconfirmed", "example_without_tc")
BR_RE = re.compile(r"^\s*-\s*\*\*(BR-\d{3})\*\*", re.M)
EX_RE = re.compile(r"^\s*-\s*\*\*(BR-\d{3})\.(\d+)\*\*(.*)$", re.M)
SECURITY_CHECKS = ("uc_security_unclassified", "threat_model_missing", "threat_without_control",
                   "security_signoff_missing", "security_tc_missing")
CHECKS = ("req_without_uc", "uc_without_req", "uc_without_rb", "uc_without_tc", "rb_without_uc",
          "sd_without_uc", "tc_without_uc", "registry_missing_file", "file_not_in_registry",
          "duplicate_registry_ids", "tc_status_stale", "tc_claimed_no_code", "tc_missing_test_file",
          "tc_doc_stale", "cycle_condition_open",
          "uc_over_one_page", "uc_split_signal", "tc_course_over_limit", "approved_changed_without_impact") + EXAMPLE_CHECKS + SECURITY_CHECKS
RB_KINDS = ("actor", "boundary", "control", "entity")
RB_DECL_RE = re.compile(r'^\s*(actor|boundary|control|entity|usecase|participant|rectangle|class|component)\s+'
                        r'(?:"([^"]+)"|(\S+))(?:\s+as\s+(\S+))?(.*)$', re.I)
RB_LINK_RE = re.compile(r'^\s*("[^"]+"|[\w.:]+)\s*(<?[-.=]+(?:\[[^\]]*\])?(?:left|right|up|down|le|ri|l|r|u|d)?[-.=]*>?)'
                        r'\s*("[^"]+"|[\w.:]+)\s*(?::.*)?$')
RB_FORBIDDEN = {("actor", "control"), ("actor", "entity"), ("boundary", "boundary"),
                ("boundary", "entity"), ("entity", "entity")}
REPORT_RE = re.compile(r"^M([123])-(\d{4}-\d{2}-\d{2})(?:-r(\d+))?\.md$")


def read(path):
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        return fh.read()


def id_re(prefix, typ):
    p = re.escape(prefix) + "-" if prefix else r"(?:[A-Za-z][A-Za-z0-9]*-)?"
    return re.compile(r"\b" + p + typ + r"-(\d{3,})\b")


def norm(prefix, typ, num):
    return "%s%s-%s" % (prefix + "-" if prefix else "", typ, num)


def ids_in(text, prefix, typ):
    return sorted({norm(prefix, typ, m.group(1)) for m in id_re(prefix, typ).finditer(text)})


def section(text, title):
    """Body of the `## <title>` section (case-insensitive), '' when absent."""
    m = re.search(r"^##\s+" + re.escape(title) + r"\b.*$", text, re.I | re.M)
    if not m:
        return ""
    rest = text[m.end():]
    n = re.search(r"^##\s", rest, re.M)
    return rest[: n.start()] if n else rest


def first_line_after(text, title):
    body = section(text, title).strip().splitlines()
    return body[0].strip() if body else ""


def int_config(section, key, default, config):
    value = _common.config_value(section, key, config)
    try:
        return int(value)
    except ValueError:
        return default


def uc_size(text):
    """Words, basic steps and alternate courses of a UC's course sections."""
    parts = re.split(r"^##\s+", text, flags=re.M)
    basic = [p for p in parts if p.lower().startswith("basic course")]
    alts = [p for p in parts if p.lower().startswith("alternate course")]
    words = sum(len(re.findall(r"\w+", p.split("\n", 1)[1] if "\n" in p else "")) for p in basic + alts)
    steps = 0
    if basic:
        nums = [int(n) for n in re.findall(r"(?:^|\|)\s*(\d+)\.(?:\s|$|\|)", basic[0], re.M)]
        steps = max(nums) if nums else 0
    course_steps = {"basic": steps}
    for p in alts:
        head = re.match(r"alternate courses?\s+([A-Z])\b", p, re.I)
        if head:
            letter = head.group(1).upper()
            rows = set(re.findall(r"^\|\s*%s(\d+)\." % letter, p, re.M))
            course_steps["alt-" + letter] = max(len(rows), 1)
    return {"words": words, "basic_steps": steps, "alternates": len(alts), "course_steps": course_steps}


def uc_rules(text, prefix, own):
    """Business rules a UC applies: BR IDs in a sentence that names no other UC.

    A sentence such as "BR-010 applies in PRJ-UC-004, which this UC invokes" points
    to the UC that owns the rule; the rule counts for this UC only if some other
    sentence of the UC cites it without naming another UC."""
    applied = set()
    for sentence in re.split(r"(?<=[.;])\s+|\n", text):
        brs = re.findall(r"\bBR-(\d{3})\b", sentence)
        if brs and not [u for u in ids_in(sentence, prefix, "UC") if u != own]:
            applied.update("BR-" + n for n in brs)
    return sorted(applied)


def course_keys(line):
    """'basic / alt-C (C1) / alt-B' → ['basic', 'alt-C', 'alt-B']."""
    m = re.search(r"courses?\s*:\s*(.*)", line or "", re.I)
    if not m:
        return ["?"]
    rest = m.group(1)
    while re.search(r"\([^()]*\)", rest):
        rest = re.sub(r"\([^()]*\)", "", rest)
    rest = rest.split(")", 1)[0]
    keys = []
    for part in re.split(r"[/,;]| and ", rest):
        words = part.strip().split()
        if not words:
            continue
        k = words[0].strip(".:")
        if k.lower() == "basic":
            k = "basic"
        elif re.fullmatch(r"(?:alt-?)?([A-Z])\d*", k, re.I):
            k = "alt-" + re.fullmatch(r"(?:alt-?)?([A-Z])\d*", k, re.I).group(1).upper()
        elif re.fullmatch(r"N\d+|exception", k, re.I):
            k = k.upper() if k[0] in "nN" else "exception"
        else:
            continue
        if k not in keys:
            keys.append(k)
    return keys or ["?"]


def scan_examples(root, tc_texts):
    """Business rules and their examples → (rules, examples, cited example IDs)."""
    path = os.path.join(root, "docs", "business-rules.md")
    text = read(path) if os.path.isfile(path) else ""
    if not text:
        return {}, {}, set()
    text = re.split(r"^##\s+Candidate missing rules", text, flags=re.M)[0]
    rules = {m.group(1): [] for m in BR_RE.finditer(text)}
    examples = {}
    for m in EX_RE.finditer(text):
        ex_id = "%s.%s" % (m.group(1), m.group(2))
        rest = m.group(3)
        examples[ex_id] = {"edge": bool(re.match(r"\s*\(edge\)", rest)),
                           "confirmed": bool(re.search(r"confirmed\s+\d{4}-\d{2}-\d{2}", rest))}
        rules.setdefault(m.group(1), []).append(ex_id)
    cited = set()
    for t in tc_texts:
        cited.update(re.findall(r"\bBR-\d{3}\.\d+\b", t))
    return rules, examples, cited


def scope_ucs(text, prefix):
    """UC IDs a report's Scope line puts in scope: its first sentence, without
    parentheses, up to "not in scope" / "out of scope". A UC named only to say it
    is out of scope, or in a remark, is not in scope."""
    return ids_in(_common.scope_text(text), prefix, "UC")


def uc_verdicts(text, prefix):
    """{UC ID: verdict} from table rows whose first cell names one UC and another
    cell is READY or NOT READY (the template's "Verdict per UC" table)."""
    out = {}
    for first, verdict in _common.verdict_rows(text):
        ucs = ids_in(first, prefix, "UC")
        if len(ucs) == 1:
            out.setdefault(ucs[0], verdict)
    return out


def scan_reports(root, prefix):
    """[(report, gate, date, run, verdict, [UC IDs in scope], kind, {UC: verdict})] in date/run order."""
    d = os.path.join(root, "milestone-reports")
    out = []
    if not os.path.isdir(d):
        return out
    for name in os.listdir(d):
        m = REPORT_RE.match(name)
        if not m:
            continue
        text = read(os.path.join(d, name))
        rec = re.search(r"^##\s+Recommendation\s*$(.*?)(?:^##\s|\Z)", text, re.M | re.S)
        rec_text = rec.group(1) if rec else ""
        verdict = "NOT READY" if re.search(r"NOT\s+READY", rec_text) else ("READY" if "READY" in rec_text else "?")
        kind = re.search(r"Run kind:?\**\s*(fix|improvement|user-change|first)", text, re.I)
        out.append(("milestone-reports/" + name, "M" + m.group(1), m.group(2), int(m.group(3) or 1), verdict,
                    scope_ucs(text, prefix), kind.group(1).lower() if kind else "?", uc_verdicts(text, prefix)))
    return sorted(out, key=lambda r: (r[2], r[1], r[3]))


def scan_artifacts(root, prefix):
    found = {t: {} for t in FOLDERS}
    for typ, (folder, ext) in FOLDERS.items():
        d = os.path.join(root, folder)
        if not os.path.isdir(d):
            continue
        rx = id_re(prefix, typ)
        for name in sorted(os.listdir(d)):
            if not name.endswith(ext):
                continue
            m = rx.match(name)
            if m:
                found[typ][norm(prefix, typ, m.group(1))] = os.path.join(d, name)
    return found


def container_repos(config):
    """[{name, path, src_dir, test_dir}] for each architecture.containers entry with a path: (multi-repo)."""
    out, cur, inside = [], None, False
    if not config or not os.path.isfile(config):
        return out
    with open(config, encoding="utf-8-sig") as fh:
        for raw in fh:
            line = re.sub(r"\s+#.*$", "", raw.rstrip("\n"))
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            indent = len(line) - len(line.lstrip())
            if re.match(r"^  containers\s*:", line):
                inside = True
                continue
            if inside and indent <= 2:
                inside = False
            if not inside:
                continue
            m = re.match(r'^    -\s+name:\s*["\']?([^"\']+?)["\']?\s*$', line)
            if m:
                cur = {"name": m.group(1).strip(), "path": "", "src_dir": "src", "test_dir": "tests"}
                out.append(cur)
                continue
            m = re.match(r'^      (path|src_dir|test_dir):\s*["\']?([^"\']*?)["\']?\s*$', line)
            if m and cur is not None:
                cur[m.group(1)] = m.group(2).strip()
    return [c for c in out if c["path"]]


def code_dirs(root, config=None):
    """The folders whose code can cite a TC: tests/ and src/ of the artifact root, then <path>/<src_dir>
    and <path>/<test_dir> of each container in another repository (multi-repo), each folder once."""
    dirs, seen = [], set()
    cand = [os.path.join(root, top) for top in CODE_DIRS]
    for c in container_repos(config):
        cand += [os.path.join(root, c["path"], c["src_dir"]), os.path.join(root, c["path"], c["test_dir"])]
    for d in cand:
        key = os.path.normcase(os.path.realpath(d))
        if key not in seen and not any(key.startswith(s + os.sep) for s in seen):
            seen.add(key)
            dirs.append(d)
    return dirs


def scan_code(root, prefix, config=None):
    """Return {TC-ID: [code paths citing it, relative to the artifact root]}."""
    rx = id_re(prefix, "TC")
    cited = {}
    for base in code_dirs(root, config):
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for name in filenames:
                if not name.endswith(CODE_EXT):
                    continue
                path = os.path.join(dirpath, name)
                rel = os.path.relpath(path, root).replace(os.sep, "/")
                for m in set(rx.finditer(read(path))):
                    tc = norm(prefix, "TC", m.group(1))
                    cited.setdefault(tc, [])
                    if rel not in cited[tc]:
                        cited[tc].append(rel)
    return cited


def matrix_rows(root, prefix):
    """Rows of test-matrix.md keyed by TC ID: {tc: {"files": [...], "status": str}}."""
    path = os.path.join(root, "test-matrix.md")
    if not os.path.isfile(path):
        return {}
    rx = id_re(prefix, "TC")
    rows, cols = {}, None
    for line in read(path).splitlines():
        if not line.startswith("|"):
            cols = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        low = [c.lower() for c in cells]
        if low and low[0] in ("tc", "tc-id", "tc id"):
            cols = {"file": next((i for i, c in enumerate(low) if c.startswith("test file") or c.startswith("automated test")), None),
                    "status": [i for i, c in enumerate(low) if c in ("status", "last run")]}
            continue
        if not cols or not cells:
            continue
        m = rx.fullmatch(cells[0].strip("`"))
        if not m:
            continue
        tc = norm(prefix, "TC", m.group(1))
        files = []
        if cols["file"] is not None and cols["file"] < len(cells):
            files = [f for f in re.findall(r"`([^`]+)`", cells[cols["file"]]) if "/" in f or "." in f]
        status = " ".join(cells[i] for i in cols["status"] if i < len(cells))
        rows[tc] = {"files": files, "status": status}
    return rows


def table_rows(body, id_pattern):
    """Cells of markdown table rows whose first cell matches id_pattern."""
    rows = []
    for line in body.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and re.fullmatch(id_pattern, cells[0]):
            rows.append(cells)
    return rows


def scan_security(root, prefix, uc_texts, uc_release, tc_texts, config):
    """Security pack checks; empty lists when security.enabled is not true."""
    out = {name: [] for name in SECURITY_CHECKS}
    if _common.config_value("security", "enabled", config).lower() != "true":
        return out
    signoff_role = _common.config_value("security", "signoff_role", config)
    tm_dir = os.path.join(root, "threat-models")
    tm_files = os.listdir(tm_dir) if os.path.isdir(tm_dir) else []
    tc_ids = set(tc_texts)
    cites = {}
    for tc, text in tc_texts.items():
        m = re.search(r"Security controls[^:]*:\**\s*(.*)", text)
        if m:
            for um in re.finditer(r"(\S*UC-\d{3,})\s+((?:C\d+[ ,]*)+)", m.group(1)):
                for c in re.findall(r"C\d+", um.group(2)):
                    cites.setdefault((um.group(1).split("-UC-")[-1], c), []).append(tc)
    for uc in sorted(uc_texts):
        if uc_release.get(uc, "").lower() == "backlog":
            continue
        m = re.search(r"Security relevant\*{0,2}\s*:\*{0,2}\s*(yes|no)\b", uc_texts[uc], re.I)
        if not m:
            out["uc_security_unclassified"].append(uc)
            continue
        if m.group(1).lower() != "yes":
            continue
        name = next((f for f in sorted(tm_files) if f.startswith(uc + "-") or f.startswith(uc + ".")), None)
        if not name:
            out["threat_model_missing"].append(uc)
            continue
        text = read(os.path.join(tm_dir, name))
        for cells in table_rows(section(text, "Threats"), r"T\d+"):
            control = cells[3] if len(cells) > 3 else ""
            status = cells[4] if len(cells) > 4 else ""
            if not re.search(r"C\d+", control) and not status.lower().startswith("accepted"):
                out["threat_without_control"].append("%s %s" % (uc, cells[0]))
        if signoff_role:
            so = re.search(r"Sign-off\*{0,2}\s*:\*{0,2}\s*(.*)", text)
            value = so.group(1).strip() if so else ""
            if not value or "pending" in value.lower() or "<" in value:
                out["security_signoff_missing"].append(uc)
        num = uc.split("-UC-")[-1]
        for cells in table_rows(section(text, "Controls"), r"C\d+"):
            named = set(ids_in(cells[3] if len(cells) > 3 else "", prefix, "TC")) & tc_ids
            if not named and not cites.get((num, cells[0])):
                out["security_tc_missing"].append("%s %s" % (uc, cells[0]))
    return out


def cycle_conditions(root):
    """Rows of `## Gate conditions` in phase9-cycles/*-cycle.md where an owner has no report."""
    out = []
    folder = os.path.join(root, "phase9-cycles")
    if not os.path.isdir(folder):
        return out
    for name in sorted(os.listdir(folder)):
        if not name.endswith("-cycle.md"):
            continue
        uc = name[:-len("-cycle.md")]
        for line in section(read(os.path.join(folder, name)), "Gate conditions").splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 4 or not line.lstrip().startswith("|") or set(cells[0]) <= set("-: ") \
                    or cells[0].lower() == "id" or "<" in cells[0] + cells[1]:
                continue
            owners = [o for o in OWNER_SPLIT_RE.split(cells[2]) if o.strip()]
            report = cells[3]
            if len(owners) <= 1:
                missing = [] if re.search(r"\b" + REPORT_WORD, report, re.I) else owners or ["owner"]
            else:
                missing = [o for o in owners if not re.search(
                    r"\b" + re.escape(o.strip()) + r"\b[^|]{0,40}?\b" + REPORT_WORD, report, re.I)]
            if missing:
                out.append("%s %s: no report from %s" % (uc, cells[0], ", ".join(m.strip() for m in missing)))
    return out


E2E_CHECKS = ("e2e_evidence_missing",)
CYCLE_CHECKS = ("cycle_log_uncommitted",)
E2E_NOT_CODE = (".md", ".puml", ".html", ".txt")


def _git(root, *args):
    try:
        out = subprocess.run(("git", "-C", root) + args, capture_output=True, text=True, timeout=30,
                             stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout if out.returncode == 0 else None


def sub_value(section, sub, key, config):
    """Read section.sub.key (two levels, scalar) from iconix.config.yaml; '' when absent."""
    path = config or _common.find_config()
    if not path or not os.path.isfile(path):
        return ""
    in_sec, sub_indent = False, None
    with open(path, encoding="utf-8-sig") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            indent = len(line) - len(line.lstrip())
            if indent == 0:
                in_sec, sub_indent = line.split(":", 1)[0].strip() == section, None
                continue
            if not in_sec:
                continue
            if sub_indent is not None and indent <= sub_indent:
                sub_indent = None
            if sub_indent is None:
                if line.strip().split(":", 1)[0] == sub and line.strip().endswith(":"):
                    sub_indent = indent
                continue
            m = re.match(r"\s+" + re.escape(key) + r"\s*:\s*(.*)$", line)
            if m:
                value = re.sub(r"\s+#.*$", "", m.group(1)).strip()
                return value.strip("'\"")
    return ""


MERGE_LINE = r"merge commit:\*\*[ \t]*[^\s<]"


def log_merged(text):
    """True when every cycle of a Phase 9 log is merged. A UC reopened by a change flow adds a
    `## Cycle N` section to its log and, at 9.4, a `**Cycle N merge commit:**` line to `## Exit`:
    the log is merged when its filled merge-commit lines are at least its cycles."""
    cycles = max([1] + [int(n) for n in re.findall(r"^## Cycle (\d+)", text, re.M)])
    return len(re.findall(MERGE_LINE, text, re.I)) >= cycles


def cycle_log_checks(root):
    """Cycle logs of merged UCs (merge commit filled in ## Exit) with changes git has not committed."""
    status = _git(root, "status", "--porcelain", "--", "phase9-cycles")
    out = []
    for line in (status or "").splitlines():
        code, path = line[:2].strip() or "?", line[2:].strip().strip('"')
        full = os.path.join(root, path)
        if path.endswith("-cycle.md") and log_merged(read(full)):
            out.append("%s: not committed (%s)" % (path, code))  # a merged UC's log; a log in work (a new cycle too) is fine
    return {"cycle_log_uncommitted": out}


def e2e_runs(text):
    """(commit, passed) per row of the cycle log's ## E2E evidence table."""
    rows, col = [], 4  # the "Passed / failed / skipped" column; the header moves it (Scope column, v1.0.202)
    for line in section(text, "E2E evidence").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0].lower() == "date":
            col = next((i for i, c in enumerate(cells) if c.lower().startswith("passed")), col)
            continue
        if len(cells) <= col or not line.lstrip().startswith("|") or set(cells[0]) <= set("-: "):
            continue
        sha = re.search(r"\b[0-9a-f]{7,40}\b", cells[1])
        counts = [int(n) for n in re.findall(r"\d+", cells[col])]
        passed = len(counts) >= 2 and counts[0] > 0 and counts[1] == 0
        rows.append((sha.group(0) if sha else "", passed))
    return rows


def e2e_checks(root, prefix, only, config):
    """With testing.e2e.enabled: a UC in Phase 9 needs a passing E2E run on its current code (no tracked code
    file in the working tree differs from the run's commit); a merged UC needs a passing run at all (UCs merged before E2E: backfill)."""
    out = {"e2e_evidence_missing": []}
    if sub_value("testing", "e2e", "enabled", config).lower() != "true":
        return out
    folder = os.path.join(root, "phase9-cycles")
    if not os.path.isdir(folder):
        return out
    for name in sorted(os.listdir(folder)):
        num = re.search(r"UC-(\d{3,})-cycle\.md$", name)
        if not num:
            continue
        uc = norm(prefix, "UC", num.group(1))
        if only and uc not in only:
            continue
        text = read(os.path.join(folder, name))
        merged = log_merged(text)  # a reopened UC (a `## Cycle N` not merged yet) is in work again
        runs = [sha for sha, ok in e2e_runs(text) if ok]
        if not runs:
            out["e2e_evidence_missing"].append("%s: no passing E2E run%s" % (uc, " (merged before E2E: backfill)" if merged else ""))
            continue
        if merged:
            continue
        sha = runs[-1]
        diff = _git(root, "diff", "--name-only", sha)  # working tree, so uncommitted code counts too
        if diff is None:
            out["e2e_evidence_missing"].append("%s: E2E commit %s unknown to git" % (uc, sha))
            continue
        code = [f for f in diff.split() if not f.lower().endswith(E2E_NOT_CODE)]
        if code:
            out["e2e_evidence_missing"].append("%s: code changed since the E2E run on %s (%d files, e.g. %s)"
                                               % (uc, sha, len(code), code[0]))
    return out


PACKAGE_CHECKS = ("package_rule_violation", "package_rules_missing")
REL_RE = re.compile(r'^\s*"?([\w.]+)"?\s*(?:"[^"]*"\s*)?([<*o]?\|?[-.]+(?:\[[^\]]*\])?(?:up|down|left|right)?[-.]*\|?[>*o]?)\s*(?:"[^"]*"\s*)?"?([\w.]+)"?')
CLASS_RE = re.compile(r'^\s*(?:abstract\s+class|abstract|class|interface|enum|record|entity|annotation)\s+(?:"([^"]+)"|([\w.]+))(?:<[^>]*>)?(?:\s+as\s+(\w+))?')
PKG_RE = re.compile(r'^\s*(?:package|namespace)\s+(?:"([^"]+)"|([\w.]+))')
PART_RE = re.compile(r'^\s*(?:participant|actor|boundary|control|entity|database|collections|queue)\s+(?:"([^"]+)"|(\S+))(?:\s+as\s+(\w+))?')
MSG_RE = re.compile(r'^\s*(\w+)\s*(-+>>?|->)\s*(\w+)\s*:(.*)$')


def pkg_name(raw):
    """Class-model package label to package-map name: drop a " - <UC note>" suffix and "(...)" notes."""
    return re.sub(r"\s*\(.*?\)", "", raw.split(" - ")[0]).strip()


def _types(s):
    """Capitalised names in type positions of a member or message: after ':' and inside <...>."""
    out = []
    for part in re.findall(r":\s*([\w.<>\[\], ]+)", s) + re.findall(r"<([\w.<>, ]+)>", s):
        out.extend(t.split(".")[-1] for t in re.findall(r"\b[A-Z][\w.]*\b", part))
    return out


RETURNS = {}  # (class, operation) -> return type names, filled by class_model
FIELDS = {}  # class -> types of its public attributes
SHOWN = {}  # alias -> the name the class shows (class "Book" as CatBook)


def class_model(text):
    """{class: set(packages)}, [(from, to)] uses from relations and member types (comments dropped)."""
    RETURNS.clear()
    FIELDS.clear()
    SHOWN.clear()
    classes, uses, stack, current = {}, [], [], None
    for line in text.splitlines():
        s = re.sub(r"\s'.*$", "", line).strip()
        if not s or s.startswith("'"):
            continue
        m = PKG_RE.match(s)
        if m and s.endswith("{"):
            stack.append(("pkg", pkg_name(m.group(1) or m.group(2))))
            continue
        m = CLASS_RE.match(s)
        if m:
            name = m.group(3) or (m.group(2) or m.group(1)).split(".")[-1]
            pkg = next((p for k, p in reversed(stack) if k == "pkg"), "")
            classes.setdefault(name, set()).add(pkg)
            if m.group(1) and m.group(3):
                SHOWN[name] = m.group(1).split(".")[-1]
            if s.endswith("{") and "}" not in s:
                stack.append(("class", name))
                current = name
            continue
        if s.startswith("}"):
            if stack:
                kind, _ = stack.pop()
                if kind == "class":
                    current = next((n for k, n in reversed(stack) if k == "class"), None)
            continue
        if current:
            uses.extend((current, t) for t in _types(s) if t not in (current, SHOWN.get(current)))
            op = re.match(r"[-+#~]?\s*(?:\{\w+\}\s*)?(\w+)\s*\(.*\)\s*:\s*(.+)$", s)
            if op:
                RETURNS.setdefault((current, op.group(1)), []).extend(_types(": " + op.group(2)))
            elif s.startswith("+") and "(" not in s:
                FIELDS.setdefault(current, []).extend(_types(s))
            continue
        m = REL_RE.match(s)
        if m:
            a, op, b = m.groups()
            a, b = a.split(".")[-1], b.split(".")[-1]
            if op.startswith("<") or op.endswith(("*", "o")) and not op.startswith(("*", "o")):
                uses.append((b, a))
            elif op.endswith((">", "|")) or op.startswith(("*", "o")):
                uses.append((a, b))
    return classes, uses


def sd_uses(text, classes):
    """[(from, to)] from the messages of one sequence diagram: the call, the types in its label, the
    operation's return type (class model), and the type a return arrow (-->) hands back."""
    alias, out = {}, []
    for line in text.splitlines():
        m = PART_RE.match(line)
        if m:
            shown = re.sub(r"<<[^>]*>>|\\n.*", "", m.group(1) or m.group(2)).strip()
            name = shown.split(":")[-1].strip().split(".")[-1]
            alias[m.group(3) or m.group(2) or shown] = name
            continue
        m = MSG_RE.match(line)
        if not m:
            continue
        a, b = alias.get(m.group(1), m.group(1)), alias.get(m.group(3), m.group(3))
        label = m.group(4)
        if m.group(2).startswith("--"):  # a return or an async note: only a leading type name counts
            ret = re.match(r"\s*([A-Z]\w*)\s*(?:$|\(|<|\[)", label)
            if ret and ret.group(1) in classes and ret.group(1) != b:
                out.append((b, ret.group(1)))
            continue
        out.append((a, b))
        out.extend((a, t) for t in _types(label) if t in classes)
        op = re.match(r"\s*(\w+)\s*\(", label)
        if op:  # the caller receives the operation's return type
            out.extend((a, t) for t in RETURNS.get((b, op.group(1)), []) if t in classes)
    return out


def dependency_rules(text):
    """Rows of the package map's ## Dependency rules (checked): (from globs, may-use globs, must-not globs, exceptions)."""
    rules = []
    for line in section(text, "Dependency rules").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not line.lstrip().startswith("|") or set(cells[0]) <= set("-: ") \
                or cells[0].lower().startswith("from") or "<" in cells[0]:
            continue
        globs = lambda c: [g.strip().strip("\x60") for g in c.split(",") if g.strip().strip("\x60") and g.strip() not in ("-", "(any)")]
        rules.append((globs(cells[0]), globs(cells[1]), globs(cells[2]),
                      [g.split(".")[-1] for g in globs(cells[3])] if len(cells) > 3 else []))
    return rules


def package_checks(root, prefix, only):
    """Class-model relations and SD messages that cross packages against the package map's checked rules."""
    import fnmatch
    out = {k: [] for k in PACKAGE_CHECKS}
    paths = [os.path.join(root, "docs", "architecture", "package-map.md"),
             os.path.join(root, "class-model", "class-model.puml")]
    if not all(os.path.isfile(p) for p in paths):
        return out
    pmap, model = (read(p) for p in paths)
    if not pmap or not model:
        return out
    rules = dependency_rules(pmap)
    if not rules:
        out["package_rules_missing"].append("docs/architecture/package-map.md has no ## Dependency rules (checked) table")
        return out
    classes, uses = class_model(model)
    sd_ucs, edge_ucs = {}, {}  # class -> UCs of the SDs it is on; edge -> UC of the SD it came from
    for path in sorted(glob.glob(os.path.join(root, "sequence", "*.puml"))):
        text = read(path)
        first = id_re(prefix, "UC").search(text)
        uc = [norm(prefix, "UC", first.group(1))] if first else []  # the SD's own UC: the first one it names
        for a, b in sd_uses(text, classes):
            uses.append((a, b))
            edge_ucs.setdefault((a, b), set()).update(uc)
            sd_ucs.setdefault(a, set()).update(uc)
    uses += [(a, f) for a, b in list(uses) for f in FIELDS.get(b, []) if f != a]  # what a result exposes
    seen = set()
    for a, b in uses:
        pas, pbs = classes.get(a, set()), classes.get(b, set())
        if len(pas) != 1 or not pbs or pas & pbs or len(pbs) != 1 or (a, b) in seen:
            continue  # unknown, same package, or a name declared in two packages (ambiguous)
        pa, pb = next(iter(pas)), next(iter(pbs))
        seen.add((a, b))
        for froms, may, never, allowed in rules:
            if not any(fnmatch.fnmatchcase(pa, g) for g in froms) or b in allowed:
                continue
            bad = next((g for g in never if fnmatch.fnmatchcase(pb, g)), None)
            if not bad and may and not any(fnmatch.fnmatchcase(pb, g) for g in may):
                bad = "not in " + ", ".join(may)
            if bad:
                ucs = sorted(edge_ucs.get((a, b)) or sd_ucs.get(a, set()))
                if only and ucs and not set(ucs) & only:
                    break
                out["package_rule_violation"].append("%s (%s) uses %s (%s): %s%s" % (
                    a, pa, b, pb, bad, "; " + ", ".join(ucs) if ucs else ""))
                break
    return out


def sd_operation_checks(root, prefix):
    """SD messages that call an operation the class model does not have (every SD, whatever the UC scope)."""
    out = {"sd_operation_missing": []}
    model_path = os.path.join(root, "class-model", "class-model.puml")
    model = read(model_path) if os.path.isfile(model_path) else ""
    if not model:
        return out
    classes, _uses = class_model(model)
    ops, parents, stack = {}, {}, []
    for line in model.splitlines():
        s = re.sub(r"\s'.*$", "", line).strip()
        if not s or s.startswith("'"):
            continue
        if PKG_RE.match(s) and s.endswith("{"):
            stack.append(None)
            continue
        m = CLASS_RE.match(s)
        if m:
            name = m.group(3) or (m.group(2) or m.group(1)).split(".")[-1]
            ops.setdefault(name, set())
            ext = re.search(r"\b(?:extends|implements)\s+([\w., ]+)", s)
            if ext:
                parents.setdefault(name, set()).update(x.strip().split(".")[-1] for x in ext.group(1).split(",") if x.strip())
            if s.endswith("{") and "}" not in s:
                stack.append(name)
            continue
        if s.startswith("}"):
            if stack:
                stack.pop()
            continue
        current = next((n for n in reversed(stack) if n), None)
        if current:
            op = re.match(r"[-+#~]?\s*(?:\{\w+\}\s*)*(?:[\w<>\[\],.?]+\s+)?(\w+)\s*(?:<[^>]*>)?\s*\(", s)
            attr = re.match(r"[-+#~]?\s*(?:\{\w+\}\s*)*(\w+)\s*:", s)
            if op or attr:  # an attribute counts too: an SD may read a property
                ops[current].add((op or attr).group(1))
            continue
        rel = re.match(r'^\s*"?([\w.]+)"?\s*(<\|--|<\|\.\.|--\|>|\.\.\|>)\s*"?([\w.]+)"?', s)
        if rel:
            a, b = rel.group(1).split(".")[-1], rel.group(3).split(".")[-1]
            child, parent = (b, a) if rel.group(2).startswith("<|") else (a, b)
            parents.setdefault(child, set()).add(parent)

    def has(cls, name, seen=()):
        if cls in seen:
            return False
        return name in ops.get(cls, ()) or any(has(p, name, seen + (cls,)) for p in parents.get(cls, ()))

    for path in sorted(glob.glob(os.path.join(root, "sequence", "*.puml"))):
        text = read(path)
        first = id_re(prefix, "UC").search(text)
        owner = " (SD of %s)" % norm(prefix, "UC", first.group(1)) if first else ""
        alias = {}
        for n, line in enumerate(text.splitlines(), 1):
            m = PART_RE.match(line)
            if m:
                shown = re.sub(r"<<[^>]*>>|\\n.*", "", m.group(1) or m.group(2)).strip()
                key = m.group(3) or m.group(2) or shown
                name = shown.split(":")[-1].strip().split(".")[-1]
                # the SD alias is a class-model name or alias: that class; else every class showing that name
                alias[key] = [key] if key in classes else [c for c in classes if c == name or SHOWN.get(c) == name]
                continue
            m = MSG_RE.match(line)
            if not m or m.group(2).startswith("--"):
                continue  # a return or an async note is not a call
            targets = alias.get(m.group(3), [m.group(3)] if m.group(3) in classes else [])
            call = re.match(r"\s*(\w+)\s*\(", m.group(4))
            if not targets or not call or any(has(c, call.group(1)) for c in targets):
                continue
            out["sd_operation_missing"].append("%s:%d %s.%s: not in the class model%s" % (
                os.path.relpath(path, root).replace(os.sep, "/"), n, "/".join(targets), call.group(1), owner))
    return out


def class_name_checks(root, prefix):
    """Two classes of the class model that show the same name in different packages (their CLS ID is that name)."""
    out = {"class_name_duplicate": []}
    model_path = os.path.join(root, "class-model", "class-model.puml")
    model = read(model_path) if os.path.isfile(model_path) else ""
    if not model:
        return out
    classes, _uses = class_model(model)
    by_name = {}
    for key, pkgs in classes.items():
        for pkg in pkgs - {""}:  # a class drawn outside any package is the same class, not a second one
            by_name.setdefault(SHOWN.get(key, key), {}).setdefault(pkg, set()).add(key)
    dup = {n: p for n, p in by_name.items() if len(p) > 1}
    if not dup:
        return out
    used = {}  # shown name -> UCs whose SD has a lifeline of that name or of one of its aliases
    for path in sorted(glob.glob(os.path.join(root, "sequence", "*.puml"))):
        text = read(path)
        first = id_re(prefix, "UC").search(text)
        if not first:
            continue
        for line in text.splitlines():
            m = PART_RE.match(line)
            if not m:
                continue
            shown = re.sub(r"<<[^>]*>>|\\n.*", "", m.group(1) or m.group(2)).strip()
            names = {m.group(3) or m.group(2) or shown, shown.split(":")[-1].strip().split(".")[-1]}
            for n, pkgs in dup.items():
                if names & ({n} | set().union(*pkgs.values())):
                    used.setdefault(n, set()).add(norm(prefix, "UC", first.group(1)))
    for n in sorted(dup):
        where = ", ".join("%s (%s)" % (p, "/".join(sorted(k))) for p, k in sorted(dup[n].items()))
        ucs = sorted(used.get(n, ()))
        out["class_name_duplicate"].append("%s: %d classes, in %s%s" % (
            n, len(dup[n]), where, "; SDs of " + ", ".join(ucs) if ucs else ""))
    return out


def rb_connection_checks(root, prefix):
    """Robustness-diagram links between two kinds the ICONIX connection rules forbid (every RB)."""
    out = {"rb_connection_violation": []}
    for path in sorted(glob.glob(os.path.join(root, "robustness", "*.puml"))):
        text = read(path)
        first = id_re(prefix, "UC").search(text)
        owner = " (RB of %s)" % norm(prefix, "UC", first.group(1)) if first else ""
        kinds, lines = {}, text.splitlines()
        for line in lines:
            m = RB_DECL_RE.match(line)
            if not m:
                continue
            kw, label, bare, alias, rest = m.groups()
            st = re.search(r"<<\s*(actor|boundary|control|entity)\s*>>", rest or "", re.I)
            kind = kw.lower() if kw.lower() in RB_KINDS else (st.group(1).lower() if st else None)
            for name in {alias, label or bare}:
                if name:
                    kinds[name] = kind  # a usecase node or another shape has no kind: not checked
        for n, line in enumerate(lines, 1):
            m = RB_LINK_RE.match(line)
            if not m:
                continue
            a, b = m.group(1).strip('"'), m.group(3).strip('"')
            pair = (kinds.get(a), kinds.get(b))
            if pair in RB_FORBIDDEN or pair[::-1] in RB_FORBIDDEN:  # arrow direction does not matter
                out["rb_connection_violation"].append("%s:%d %s (%s) - %s (%s): needs a controller between%s" % (
                    os.path.relpath(path, root).replace(os.sep, "/"), n, a, pair[0], b, pair[1], owner))
    return out


def build(root, prefix, only_ucs=None, config=None):
    art = scan_artifacts(root, prefix)
    texts = {t: {i: read(p) for i, p in art[t].items()} for t in art}

    uc_reqs, uc_title, uc_release = {}, {}, {}
    for uc, text in texts["UC"].items():
        trace = section(text, "Traceability") or text
        uc_reqs[uc] = ids_in(trace, prefix, "REQ")
        head = re.search(r"^#\s+(.*)$", text, re.M)
        uc_title[uc] = re.sub(r"^\S+-UC-\d+\s*[:—-]\s*", "", head.group(1)).strip() if head else ""
        rel = re.search(r"\*{0,2}Release\*{0,2}\s*:\s*\*{0,2}\s*([^\n|*]+)", text)
        uc_release[uc] = rel.group(1).strip() if rel else ""

    def owners(typ):
        """UCs that own each RB / SD: the UC files citing it, else the first UC named in it."""
        own = {}
        for item, text in texts[typ].items():
            ucs = [uc for uc, utext in texts["UC"].items() if item in ids_in(section(utext, "Traceability") or utext, prefix, typ)]
            if not ucs:
                first = id_re(prefix, "UC").search(text)
                ucs = [norm(prefix, "UC", first.group(1))] if first else []
            own[item] = ucs
        return own

    rb_own, sd_own = owners("RB"), owners("SD")
    tc_uc, tc_type, tc_course = {}, {}, {}
    for tc, text in texts["TC"].items():
        trace = section(text, "Traceability")
        line = re.search(r"Use Case[^:]*:\**\s*(.*)", trace)
        tc_uc[tc] = ids_in(line.group(1) if line else trace, prefix, "UC")
        tc_course[tc] = course_keys(line.group(1) if line else "")
        tc_type[tc] = (first_line_after(text, "Type") or "").strip("`").lower()
    adr_ucs = {a: ids_in(t, prefix, "UC") for a, t in texts["ADR"].items()}
    nfr_dir = os.path.join(root, "nfr-annotations")
    uc_nfrs = {}
    if os.path.isdir(nfr_dir):
        nfr_rx = re.compile(r"\b" + (re.escape(prefix) + "-" if prefix else "") + r"NFR-\d{3,}\b")
        for name in os.listdir(nfr_dir):
            m = id_re(prefix, "UC").match(name)
            if m:
                uc = norm(prefix, "UC", m.group(1))
                uc_nfrs[uc] = sorted(set(nfr_rx.findall(read(os.path.join(nfr_dir, name)))))

    reports = scan_reports(root, prefix)
    max_runs = int_config("milestones", "max_revisions_per_artifact", 3, config)
    max_words = int_config("use_cases", "max_course_words", 600, config)
    sig_steps = int_config("use_cases", "split_signal_steps", 6, config)
    sig_alts = int_config("use_cases", "split_signal_alternates", 4, config)
    sizes = {uc: uc_size(t) for uc, t in texts["UC"].items()}

    rules, examples, cited = scan_examples(root, texts["TC"].values())
    per_step = int_config("testing", "max_tcs_per_course_step", 10, config)
    chain = []
    for uc in sorted(texts["UC"]):
        if only_ucs and uc not in only_ucs:
            continue
        applied = [r for r in uc_rules(texts["UC"][uc], prefix, uc) if r in rules]
        own_ex = [e for r in applied for e in rules[r]]
        tcs = sorted(t for t, u in tc_uc.items() if uc in u)
        types, courses = {}, {}
        for t in tcs:
            types[tc_type.get(t) or "?"] = types.get(tc_type.get(t) or "?", 0) + 1
            for c in tc_course.get(t, ["?"]):
                courses[c] = courses.get(c, 0) + 1
        runs = [{"report": r[0], "gate": r[1], "verdict": r[7].get(uc, r[4]), "kind": r[6]} for r in reports if uc in r[5]]
        chain.append({"uc": uc, "title": uc_title.get(uc, ""), "release": uc_release.get(uc, ""),
                      "reqs": uc_reqs.get(uc, []),
                      "rbs": sorted(r for r, o in rb_own.items() if uc in o),
                      "sds": sorted(s for s, o in sd_own.items() if uc in o),
                      "tcs": tcs, "tc_types": dict(sorted(types.items())),
                      "tc_courses": dict(sorted(courses.items())), "size": sizes[uc], "gate_runs": runs,
                      "adrs": sorted(a for a, u in adr_ucs.items() if uc in u),
                      "nfrs": uc_nfrs.get(uc, []),
                      "rules": applied,
                      "examples_unconfirmed": [e for e in own_ex if not examples[e]["confirmed"]],
                      "examples_without_tc": [e for e in own_ex if e not in cited]})

    checks = {name: [] for name in CHECKS}
    registry = os.path.join(root, "ids.registry.md")
    reg_rows = ids.read_rows(registry)
    tc_created = {}
    for row in reg_rows:
        made = re.search(r"created\s+(\d{4}-\d{2}-\d{2})", row.get("note") or "")
        if made:
            tc_created.setdefault(row["id"], made.group(1))
    cited_reqs = {r for reqs in uc_reqs.values() for r in reqs}
    checks["req_without_uc"] = sorted(r for r in texts["REQ"] if r not in cited_reqs)
    for uc in sorted(texts["UC"]):
        rel = uc_release.get(uc, "")
        tag = uc + (" (%s)" % rel if rel else "")
        if not uc_reqs.get(uc):
            checks["uc_without_req"].append(tag)
        if not any(uc in o for o in rb_own.values()):
            checks["uc_without_rb"].append(tag)
        if not any(uc in u for u in tc_uc.values()):
            checks["uc_without_tc"].append(tag)
    for uc in sorted(texts["UC"]):
        s = sizes[uc]
        if s["words"] > max_words:
            checks["uc_over_one_page"].append("%s: %d words (max %d)" % (uc, s["words"], max_words))
        if s["basic_steps"] > sig_steps or s["alternates"] > sig_alts:
            checks["uc_split_signal"].append("%s: %d basic steps, %d alternate courses" % (uc, s["basic_steps"], s["alternates"]))
        # TCs created on or before the UC's latest READY M3 run were checked then: a course
        # already over the budget may keep them, but it may not grow (issue 57).
        m3_dates = [r[2] for r in reports if r[1] == "M3" and uc in r[5] and r[7].get(uc, r[4]) == "READY"]
        m3_date = max(m3_dates) if m3_dates else ""
        counts, before = {}, {}
        for t, u in tc_uc.items():
            if uc in u:
                old = bool(m3_date) and "" < tc_created.get(t, "") <= m3_date
                for c in tc_course.get(t, []):
                    counts[c] = counts.get(c, 0) + 1
                    before[c] = before.get(c, 0) + old
        for c, n in sorted(counts.items()):
            steps = s["course_steps"].get(c)
            if steps and n > max(per_step * steps, before[c]):
                note = " (%d written before M3 of %s)" % (before[c], m3_date) if before[c] > per_step * steps else ""
                checks["tc_course_over_limit"].append("%s %s: %d TCs for %d step(s) (max %d)%s" % (
                    uc, c, n, steps, max(per_step * steps, before[c]), note))
    for br in sorted(rules):
        exs = rules[br]
        if len(exs) < 2 or not any(examples[e]["edge"] for e in exs):
            checks["br_without_examples"].append("%s: %d examples, %s" % (
                br, len(exs), "edge case present" if any(examples[e]["edge"] for e in exs) else "no edge case"))
    checks["example_unconfirmed"] = sorted(e for e, v in examples.items() if not v["confirmed"])
    checks["example_without_tc"] = sorted(e for e in examples if e not in cited)
    checks.update(scan_security(root, prefix, texts["UC"], uc_release, texts["TC"], config))
    checks["rb_without_uc"] = sorted(r for r, o in rb_own.items() if not o)
    checks["sd_without_uc"] = sorted(s for s, o in sd_own.items() if not o)
    checks["tc_without_uc"] = sorted(t for t, u in tc_uc.items() if not u)

    seen, dups = set(), set()
    for row in reg_rows:
        rid = row["id"]
        if rid in seen:
            dups.add(rid)
        seen.add(rid)
        path = (row.get("path") or "").strip("`")
        if path and not path.startswith("(") and not os.path.exists(os.path.join(root, path)):
            checks["registry_missing_file"].append("%s → %s" % (rid, path))
    checks["duplicate_registry_ids"] = sorted(dups)
    if os.path.isfile(registry):
        checks["file_not_in_registry"] = sorted(i for t in texts for i in texts[t] if i not in seen)

    # files changed on this branch or not committed: older edits were made under the lock state of their day
    rels = gate_guard.changed_files(root, config) if config else []
    checks["approved_changed_without_impact"] = [
        "%s: %s" % (f["file"], f["reason"].split(". ", 1)[0]) for f in gate_guard.check_files(root, prefix, rels)]

    code = scan_code(root, prefix, config)
    repos = [c["path"] for c in container_repos(config)]
    for tc, row in sorted(matrix_rows(root, prefix).items()):
        has_code = bool(code.get(tc))
        if PENDING_RE.search(row["status"]) and has_code:
            checks["tc_status_stale"].append("%s: \"%s\" but cited in %s" % (tc, row["status"][:60], code[tc][0]))
        elif PASS_RE.search(row["status"]) and not has_code:
            checks["tc_claimed_no_code"].append(tc)
        for f in row["files"]:
            if not any(os.path.exists(os.path.join(root, *base, f)) for base in [()] + [(p,) for p in repos]):
                checks["tc_missing_test_file"].append("%s → %s" % (tc, f))
    checks["tc_doc_stale"] = sorted("%s: cited in %s" % (tc, code[tc][0])
                                    for tc, text in texts["TC"].items() if code.get(tc) and DOC_PLAN_RE.search(text))
    checks["cycle_condition_open"] = cycle_conditions(root)

    counts = {k: len(v) for k, v in checks.items()}
    return chain, checks, counts, max_runs


def join(items):
    return ", ".join(items) if items else "-"


def render_matrix(chain, date):
    out = [BEGIN, "", "## UC chain (generated %s)" % date, "",
           "| UC-ID | Title | Release | REQ-IDs | RB | SD | TCs | TC types | TCs per course | ADR-IDs | NFR-IDs |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in chain:
        types = ", ".join("%s %d" % kv for kv in r["tc_types"].items()) or "-"
        courses = ", ".join("%s %d" % kv for kv in r["tc_courses"].items()) or "-"
        out.append("| %s | %s | %s | %s | %s | %s | %d | %s | %s | %s | %s |" % (
            r["uc"], r["title"] or "-", r["release"] or "-", join(r["reqs"]), join(r["rbs"]),
            join(r["sds"]), len(r["tcs"]), types, courses, join(r["adrs"]), join(r["nfrs"])))
    out += ["", END]
    return "\n".join(out)


def render_orphans(checks, counts, date):
    out = [BEGIN, "", "## Mechanical checks (generated %s)" % date, "",
           "| Check | Count | Items |", "|---|---|---|"]
    for name in CHECKS:
        items = checks[name]
        shown = "; ".join(items[:15]) + (" (+%d more)" % (len(items) - 15) if len(items) > 15 else "")
        out.append("| %s | %d | %s |" % (name, counts[name], shown or "-"))
    out += ["", END]
    return "\n".join(out)


# ── Data migrations (6c) ───────────────────────────────────────────────────────
DATA_CHECKS = ("migration_without_uc", "migration_without_tc", "migration_without_adr")


def _glob_re(pattern):
    """A .traceignore / config glob as a regex: ** spans folders, * and ? stay inside one."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(out + r"\Z")


def traceignore(root):
    """Compiled globs from .traceignore (one per line, # comments), the same file the CI validator reads."""
    path = os.path.join(root, ".traceignore")
    lines = read(path).splitlines() if os.path.isfile(path) else []
    return [_glob_re(l.strip()) for l in lines if l.strip() and not l.strip().startswith("#")]


def migration_files(root, config):
    """Files under data_migrations.dir: one or more comma-separated folders or globs
    (e.g. src/Backend/*/Infrastructure/Migrations), minus what .traceignore lists."""
    spec = _common.config_value("data_migrations", "dir", config) or "db/migrations"
    ignored = traceignore(root)
    found = set()
    for pattern in (p.strip() for p in spec.split(",")):
        for base in glob.glob(os.path.join(root, pattern), recursive=True) if pattern else []:
            for dirpath, _, names in os.walk(base):
                for name in names:
                    rel = os.path.relpath(os.path.join(dirpath, name), root).replace(os.sep, "/")
                    if not any(g.match(rel) for g in ignored):
                        found.add(rel)
    return sorted(found)


def data_migration_checks(root, prefix, chain, config):
    """Migration files without a UC ID, and UCs with migrations but no migration TC or Data evolution ADR."""
    out = {k: [] for k in DATA_CHECKS}
    if _common.config_value("data_migrations", "enabled", config).lower() != "true":
        return out
    by_uc = {}
    for rel in migration_files(root, config):
        # UC-003, UC_003 (tools such as EF Core need identifier names: 20261229_BS_UC_003_AddCategory)
        m = re.search(r"UC[-_]?(\d{3,})", rel.rsplit("/", 1)[-1], re.I)
        if not m:
            out["migration_without_uc"].append(rel)
        else:
            by_uc.setdefault(norm(prefix, "UC", m.group(1)), []).append(rel)
    adr_dir = os.path.join(root, "adrs")
    for row in chain:
        if row["uc"] not in by_uc:
            continue
        if not any(t.lower() in ("migration", "rehearsal") for t in row.get("tc_types", {})):
            out["migration_without_tc"].append(row["uc"])
        evolved = False
        for adr in row.get("adrs", []):
            for name in (os.listdir(adr_dir) if os.path.isdir(adr_dir) else []):
                if name.startswith(adr) and "## Data evolution" in read(os.path.join(adr_dir, name)):
                    evolved = True
        if not evolved:
            out["migration_without_adr"].append(row["uc"])
    return out


# ── Operations (6d) ────────────────────────────────────────────────────────────
OPS_CHECKS = ("nfr_without_signal", "uc_without_observability_tc", "container_without_runbook")


def config_containers(config):
    """Names under architecture.containers (stdlib YAML scan)."""
    names, inside = [], False
    with open(config, encoding="utf-8-sig") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            indent = len(line) - len(line.lstrip())
            if re.match(r"^  containers\s*:", line):
                inside = True
                continue
            if inside and indent <= 2:
                inside = False
            m = re.match(r'^    -\s+name:\s*["\']?([^"\'#]+?)["\']?\s*(#.*)?$', line) if inside else None
            if m:
                names.append(m.group(1).strip())
    return names


def operations_checks(root, prefix, chain, config):
    out = {k: [] for k in OPS_CHECKS}
    if not config or _common.config_value("operations", "enabled", config).lower() != "true":
        return out
    nfr_re = re.compile(r"(%s-NFR-\d+)" % re.escape(prefix)) if prefix else re.compile(r"([A-Z]+-NFR-\d+)")

    def first_cell(line):
        return line.split("|")[1] if line.startswith("|") and line.count("|") > 2 else ""

    for row in chain:
        path = os.path.join(root, "nfr-annotations", "%s-nfr.md" % row["uc"])
        if not os.path.isfile(path):
            continue
        text = read(path)
        applied = text.split("## Applied NFRs", 1)[-1].split("\n## ", 1)[0]
        signals = text.split("## Operational signals", 1)[1].split("\n## ", 1)[0] if "## Operational signals" in text else ""
        have = {m.group(1) for line in signals.splitlines() for m in [nfr_re.search(first_cell(line))] if m}
        for line in applied.splitlines():
            cell = first_cell(line)
            m = nfr_re.search(cell)
            if m and "<" not in cell and m.group(1) not in have:
                out["nfr_without_signal"].append("%s %s" % (row["uc"], m.group(1)))
    for row in chain:
        types = [t.lower() for t in row.get("tc_types", {})]
        if types and "observability" not in types:
            out["uc_without_observability_tc"].append(row["uc"])
    run_dir = os.path.join(root, _common.config_value("operations", "runbook_dir", config) or "docs/ops")
    for name in config_containers(config):
        if not os.path.isfile(os.path.join(run_dir, "runbook-%s.md" % name)):
            out["container_without_runbook"].append(name)
    return out


# ── UX sketches (6b), risk tiers (F5), tracker IDs (F8) ────────────────────────
PACK_CHECKS = ("boundary_without_sketch", "sketch_without_uc", "uc_without_risk", "req_without_tracker")
RISK_LEVELS = ("routine", "standard", "critical")


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def files_for(root, folder, ident):
    base = os.path.join(root, folder)
    if not os.path.isdir(base):
        return []
    return sorted(os.path.join(base, n) for n in os.listdir(base) if n.startswith(ident + "-") or n.startswith(ident + "."))


def metadata(text, field):
    m = re.search(r"\*\*%s:\*\*\s*`?([^`\n<]*)" % re.escape(field), text)
    return m.group(1).strip() if m else ""


def pack_checks(root, prefix, chain, config):
    out = {k: [] for k in PACK_CHECKS}
    if not config:
        return out
    on = lambda sec, key="enabled": _common.config_value(sec, key, config).lower() == "true"
    if on("ux"):
        sk_dir = os.path.join(root, "ui-sketches")
        sketches = sorted(os.listdir(sk_dir)) if os.path.isdir(sk_dir) else []
        known = {row["uc"] for row in chain}
        for name in sketches:
            m = id_re(prefix, "UC").search(name)
            if not m or norm(prefix, "UC", m.group(1)) not in known:
                out["sketch_without_uc"].append("ui-sketches/" + name)
        for row in chain:
            have = [n[len(row["uc"]) + 1:].rsplit(".", 1)[0] for n in sketches if n.startswith(row["uc"] + "-")]
            for rb in row.get("rbs", []):
                for path in files_for(root, "robustness", rb):
                    for line in read(path).splitlines():
                        b = re.match(r'^\s*boundary\s+"([^"]+)"', line)
                        if not b or re.search(r"<<\s*(api|external|system|from_)", line, re.I):
                            continue
                        name = slug(b.group(1).split("\\n")[0])
                        if name and name not in have:
                            out["boundary_without_sketch"].append("%s %s" % (row["uc"], b.group(1).split("\\n")[0]))
    if on("risk"):
        for row in chain:
            if row.get("release") == "backlog":
                continue
            texts = [read(p) for p in files_for(root, "use-cases", row["uc"])]
            if not any(metadata(t, "Risk").lower() in RISK_LEVELS for t in texts):
                out["uc_without_risk"].append(row["uc"])
    kind = _common.config_value("tracker", "kind", config).lower()
    if kind and kind != "none":
        reqs = {r for row in chain for r in row.get("reqs", [])}
        for req in sorted(reqs):
            texts = [read(p) for p in files_for(root, "requirements", req)]
            if texts and not any(metadata(t, "Tracker") not in ("", "none", "-") for t in texts):
                out["req_without_tracker"].append(req)
    return out


# ── Provenance and policy citations (F9, F10) ────────────────────────────────
def _git(root, *args):
    try:
        res = subprocess.run(["git", "-C", root] + list(args), stdin=subprocess.DEVNULL, capture_output=True,
                             text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return ""
    return res.stdout.strip() if res.returncode == 0 else ""


def policy_sources(config):
    """Count list items under policies.sources (stdlib YAML scan)."""
    counts = {"policies.sources": 0}
    if not config or not os.path.isfile(config):
        return counts
    section, key = "", ""
    with open(config, encoding="utf-8-sig") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            if not line.startswith((" ", "\t")):
                section, key = line.split(":", 1)[0].strip(), ""
                continue
            m = re.match(r"^  ([A-Za-z_]+)\s*:", line)
            if m:
                key = m.group(1)
                continue
            if re.match(r"^\s+-\s", line) and len(line) - len(line.lstrip()) <= 4:
                name = section + "." + key
                if name in counts:
                    counts[name] += 1
    return counts


def provenance(root, config):
    """What was in force when the gate ran: kit version, config commit, branch, agents fingerprint."""
    kit = ""
    if config and os.path.isfile(config):
        with open(config, encoding="utf-8-sig") as fh:
            m = re.search(r'^kit_version:\s*["\']?([^"\'\s#]+)', fh.read(), re.M)
        kit = m.group(1) if m else ""
    cfg_rel = os.path.relpath(config, root).replace(os.sep, "/") if config else ""
    agents_dir = os.path.join(root, ".claude", "agents")
    digest, n = hashlib.sha256(), 0
    if os.path.isdir(agents_dir):
        for name in sorted(os.listdir(agents_dir)):
            if name.endswith(".md"):
                with open(os.path.join(agents_dir, name), "rb") as fh:
                    digest.update(name.encode("utf-8") + b"\0" + fh.read().replace(b"\r\n", b"\n") + b"\0")
                n += 1
    sources = policy_sources(config)
    return {"kit_version": kit,
            "config_commit": _git(root, "log", "-1", "--format=%h", "--", cfg_rel) if cfg_rel else "",
            "config_uncommitted": bool(_git(root, "status", "--porcelain", "--", cfg_rel)) if cfg_rel else False,
            "branch": _git(root, "branch", "--show-current"), "head": _git(root, "rev-parse", "--short", "HEAD"),
            "agents": n, "agents_fingerprint": digest.hexdigest()[:12] if n else "",
            "policy_sources": sources["policies.sources"]}


POLICY_DIRS = ("requirements", "adrs", "threat-models", "container-mapping", "use-cases")
CITE_RE = re.compile(r"\*\*Policies(?: consulted)?:\*\*\s*(.+)$")
CONFLICT_RE = re.compile(r"\*\*Policy conflict:\*\*\s*(.+)$")


def policy_lines(root, prefix):
    """Policies: citations and Policy conflict: lines in REQs, ADRs, threat models, mappings, UCs."""
    citations, conflicts = {}, []
    for d in POLICY_DIRS:
        base = os.path.join(root, d)
        if not os.path.isdir(base):
            continue
        for name in sorted(os.listdir(base)):
            if not name.endswith(".md"):
                continue
            art = os.path.splitext(name)[0]
            m = re.match(r"(%s-[A-Z]+-\d{3,})" % re.escape(prefix), art) if prefix else None
            art = m.group(1) if m else art
            with open(os.path.join(base, name), encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    c = CITE_RE.search(line)
                    if c:
                        text = c.group(1).strip()
                        if text.lower().strip(" .") not in ("none", "baseline only", "") and not text.startswith("<"):
                            for cite in [p.strip() for p in re.split(r";|\s\|\s", text) if p.strip()]:
                                citations.setdefault(cite, [])
                                if art not in citations[cite]:
                                    citations[cite].append(art)
                    k = CONFLICT_RE.search(line)
                    if k and not k.group(1).strip().startswith("<"):
                        conflicts.append({"artifact": art, "text": k.group(1).strip()})
    return {"citations": [{"source": s, "cited_by": sorted(a)} for s, a in sorted(citations.items())], "conflicts": conflicts}


def splice(path, block, title):
    text = read(path) if os.path.isfile(path) else "# %s\n" % title
    if BEGIN.split(" (")[0] in text and END in text:
        start = text.index(BEGIN.split(" (")[0])
        end = text.index(END, start) + len(END)
        text = text[:start] + block + text[end:]
    else:
        lines = text.split("\n")
        at = next((i + 1 for i, l in enumerate(lines) if l.startswith("# ")), 0)
        lines[at:at] = ["", block]
        text = "\n".join(lines)
    if not text.endswith("\n"):
        text += "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Refresh the mechanical traceability matrix and orphan checks.")
    parser.add_argument("--uc", action="append", default=[])
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--date")
    parser.add_argument("--config")
    args = parser.parse_args(argv)

    config = args.config or _common.find_config()
    root = _common.artifact_root(config)
    prefix = _common.get_prefix(config)
    date = args.date or datetime.date.today().isoformat()
    only = None
    if args.uc:
        only = set()
        for u in args.uc:
            m = id_re(prefix, "UC").search(u) or re.search(r"UC-(\d{3,})", u)
            if not m:
                _common.die("not a UC ID: %s" % u)
            only.add(norm(prefix, "UC", m.group(1)))
    try:
        chain, checks, counts, max_runs = build(root, prefix, only, config)
    except OSError as exc:
        _common.die("cannot read artifacts: %s" % exc)

    dm = data_migration_checks(root, prefix, chain, config)
    dm.update(operations_checks(root, prefix, chain, config))
    dm.update(pack_checks(root, prefix, chain, config))
    dm.update(e2e_checks(root, prefix, only, config))
    dm.update(cycle_log_checks(root))
    dm.update(package_checks(root, prefix, only))
    dm.update(sd_operation_checks(root, prefix))
    dm.update(rb_connection_checks(root, prefix))
    dm.update(class_name_checks(root, prefix))
    checks.update(dm)
    counts.update({k: len(v) for k, v in dm.items()})
    advice = SIGNALS + ("container_without_runbook", "package_rules_missing") + (EXAMPLE_CHECKS if _common.config_value("requirements", "rule_examples", config) == "optional" else ())
    advice += SECURITY_CHECKS if _common.config_value("security", "on_fail", config) == "warn" else ()
    advice += E2E_CHECKS if sub_value("testing", "e2e", "on_fail", config) == "warn" else ()
    findings = any(v for k, v in counts.items() if k not in advice)
    if args.write:
        splice(os.path.join(root, "traceability-matrix.md"), render_matrix(chain, date), "Traceability Matrix")
        splice(os.path.join(root, "orphan-report.md"), render_orphans(checks, counts, date), "Orphan Report")
    _common.emit({"prefix": prefix, "date": date, "status": "findings" if findings else "ok",
                  "max_runs": max_runs, "uc_chain": chain, "checks": checks, "counts": counts,
                  "provenance": provenance(root, config), "policy": policy_lines(root, prefix)})
    return _common.EXIT_GATE if (findings and args.strict) else _common.EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
