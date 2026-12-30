#!/usr/bin/env python3
"""PreToolUse hook: deterministic guardrails behind the ICONIX gates (backlog F1).

Installed by iconix-init into .claude/settings.json (settings_merge.py). Reads the hook
JSON on stdin and answers with a permission decision on stdout. Every deny or ask names
the reason and the route to approval. Settings live in iconix.config.yaml `hooks:`;
`hooks.enabled: false` turns every check off.

Checks
  approved_artifacts  Edit/Write of an artifact whose gate the user approved:
                      use-cases/ and robustness/ after M2, a requirements/ file a
                      UC approved at M2 cites, a business rule (docs/business-rules.md)
                      or NFR (nfr_catalog) entry such a UC applies (new entries are
                      free), sequence/ after M3 (open again
                      while the UC's Phase 9 cycle is open), adrs/ with Status Accepted.
                      Allowed while a change-impact report citing the UC or ADR is open
                      (`**Status:** open`), or while the UC's latest gate run is NOT READY.
  --check             gate_guard.py --check [--staged | <path> ...]: the approved artifacts
                      among the files (or the staged files) whose last change came after
                      the approval that locks them, outside a change flow: edits made
                      outside Claude Code, which this hook never sees (issue 41). Run by
                      .ci/hooks/pre-commit and validate-traceability.sh; exit 1 on findings.
  tester_tests        a Developer sub-agent (hook field agent_type) editing a test file
                      the test matrix gives to a non-unit TC (Tester-owned). Best effort:
                      skipped when the hook input carries no agent_type.
  commit_validation   `git commit` while .ci/validate-traceability.sh fails.
  merge_ask           ask before `git merge` on git.default_branch, `gh pr merge`,
                      `az repos pr update ... --status completed`, and any command in
                      hooks.deploy_commands.
  wizard_ask          ask before `wizard.py discard` or `wizard.py open --replace` when the open
                      wizard holds answered items: those answers would be lost.

Exit codes: always 0 (the decision is in the JSON); a crash is a non-blocking hook error.
"""

import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common  # noqa: E402

EDIT_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")


def decide(kind, reason):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": kind,
                                   "permissionDecisionReason": reason}}


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def flag(config, key, default=True):
    value = _common.config_value("hooks", key, config).lower()
    return default if value == "" else value == "true"


def report_entry(text, uc):
    """(in scope, verdict, approved) of one gate report for the UC."""
    # only the UCs the run covers, as in trace_refresh.py (_common.scope_text)
    uc_re = r"(?<![A-Za-z0-9-])%s(?![0-9])" % re.escape(uc)
    if not re.search(uc_re, _common.scope_text(text)):
        return False, "", False
    rec = re.search(r"## Recommendation\s+\**\s*(NOT READY|READY)", text)
    own = [v for first, v in _common.verdict_rows(text) if re.search(uc_re, first)]
    verdict = own[0] if own else (rec.group(1) if rec else "")
    disp = text.split("## Dispositions", 1)[1] if "## Dispositions" in text else ""
    approved = verdict == "READY" and any(
        re.search(r"approv", cells[3], re.I) and re.match(r"\s*user", cells[4], re.I)
        for cells in (row.split("|") for row in disp.splitlines()) if len(cells) >= 6)
    return True, verdict, approved


def gate_reports(root):
    """[(gate, (date, run), rel path, text)] of milestone-reports/, oldest first."""
    base = os.path.join(root, "milestone-reports")
    out = []
    if not os.path.isdir(base):
        return out
    for name in os.listdir(base):
        m = re.match(r"(M[123])-(\d{4}-\d{2}-\d{2})(?:-r(\d+))?\.md$", name)
        if m:
            out.append((m.group(1), (m.group(2), int(m.group(3) or 1)), "milestone-reports/" + name,
                        read(os.path.join(base, name))))
    return sorted(out, key=lambda r: r[1])


def gate_state(root, uc):
    """{gate: (latest verdict, approved)} for the UC, from milestone-reports/."""
    state = {}
    for gate, _key, _rel, text in gate_reports(root):
        covered, verdict, approved = report_entry(text, uc)
        if covered:
            state[gate] = (verdict, approved or state.get(gate, ("", False))[1])
    return state


def approval_report(root, uc, gate):
    """The latest report of the gate that records the user's approval for the UC, or None."""
    found = None
    for g, _key, rel, text in gate_reports(root):
        if g == gate and report_entry(text, uc)[2]:
            found = rel
    return found


def change_open(root, ident):
    base = os.path.join(root, "change-impact")
    if not os.path.isdir(base):
        return False
    for name in os.listdir(base):
        text = read(os.path.join(base, name)) if name.endswith(".md") else ""
        if ident in text and re.search(r"\*\*Status:\*\*\s*open", text, re.I):
            return True
    return False


def cycle_open(root, uc):
    num = re.search(r"UC-(\d+)", uc).group(1)
    base = os.path.join(root, "phase9-cycles")
    if not os.path.isdir(base):
        return False
    for name in os.listdir(base):
        if re.search(r"UC-0*%s\b" % int(num), name):
            exit_part = read(os.path.join(base, name)).split("## Exit", 1)
            merged = re.search(r"\*\*Implementation merge commit:\*\*\s*`?[0-9a-f]{7,}", exit_part[1]) if len(exit_part) > 1 else None
            if not merged:
                return True
    return False


def uc_pattern(prefix):
    return r"((?:%s-)?UC-\d+)" % re.escape(prefix) if prefix else r"(UC-\d+)"


def lock_info(root, rel, prefix):
    """{"reason", "approval": (UC, gate) or None} when an edit of rel needs a change flow now; else None."""
    folder = rel.split("/", 1)[0]
    text = read(os.path.join(root, rel))
    if folder == "adrs":
        status = re.search(r"## Status\s+(\S+)", text)
        adr = re.search(r"([A-Z]+-)?ADR-\d+", os.path.basename(rel))
        if status and status.group(1).lower().startswith("accepted") and adr and not change_open(root, adr.group(0)):
            return {"approval": None, "idents": [adr.group(0)], "reason": (
                "%s is Accepted. Change an accepted decision by writing a new ADR that supersedes it, "
                "or open a change flow (/iconix-impact; change-impact report with **Status:** open citing %s)."
                % (rel, adr.group(0)))}
        return None
    if folder == "requirements":
        return requirement_lock(root, rel, prefix)
    gate = {"use-cases": "M2", "robustness": "M2", "sequence": "M3"}.get(folder)
    if not gate:
        return None
    m = re.search(uc_pattern(prefix), os.path.basename(rel) if folder == "use-cases" else text)
    if not m:
        return None
    uc = m.group(1)
    state = gate_state(root, uc)
    verdict, approved = state.get(gate, ("", False))
    later = {"M2": "M3", "M3": None}[gate]
    if later and later in state and state[later][0] == "NOT READY":
        return None
    if not approved or change_open(root, uc):
        return None
    if folder == "sequence" and cycle_open(root, uc):
        return None
    return {"approval": (uc, gate), "idents": [uc], "reason": (
        "%s belongs to %s, approved at %s. Approved artifacts change only through a change flow: run "
        "/iconix-impact for %s (its change-impact report carries **Status:** open until the gates are re-run)."
        % (rel, uc, gate, uc))}


def requirement_lock(root, rel, prefix):
    """A REQ cited by a UC the user approved at M2 changes only in a change flow (issue 58)."""
    m = re.search(r"((?:%s-)?REQ-\d+)" % re.escape(prefix) if prefix else r"(REQ-\d+)", os.path.basename(rel))
    base = os.path.join(root, "use-cases")
    if not m or not os.path.isdir(base) or change_open(root, m.group(1)):
        return None
    req = m.group(1)
    for name in sorted(os.listdir(base)):
        uc = re.search(uc_pattern(prefix), name)
        if not uc or not re.search(r"(?<![A-Za-z0-9-])%s(?![0-9])" % re.escape(req), read(os.path.join(base, name))):
            continue
        if gate_state(root, uc.group(1)).get("M2", ("", False))[1] and not change_open(root, uc.group(1)):
            return {"approval": (uc.group(1), "M2"), "idents": [req, uc.group(1)], "reason": (
                "%s is cited by %s, approved at M2. A requirement past M2 changes only through a change flow, "
                "notes and closed open points included: run /iconix-impact for %s (its change-impact report "
                "carries **Status:** open until the gates are re-run)." % (rel, uc.group(1), req))}
    return None


def nfr_catalog_path(root):
    """The NFR catalog path, from the top-level `nfr_catalog:` key of the config (default docs/nfr-catalog.md)."""
    m = re.search(r'^nfr_catalog:\s*"?([^"#\n]+?)"?\s*(?:#.*)?$', read(_common.find_config(root) or ""), re.M)
    return (m.group(1).strip() if m else "docs/nfr-catalog.md").replace("\\", "/").lstrip("./")


def shared_kind(root, rel):
    """"BR" for docs/business-rules.md, "NFR" for the NFR catalog, else None: one file, many locked entries."""
    if rel == "docs/business-rules.md":
        return "BR"
    return "NFR" if rel == nfr_catalog_path(root) else None


def entries(text, kind, prefix):
    """{entry ID: its text}: a rule line with its indented example lines (BR), or a ### section (NFR)."""
    out, cur = {}, None
    if kind == "BR":
        text = re.split(r"^##\s+Candidate missing rules", text, flags=re.M)[0]
    nfr = r"^###\s+((?:%s-)?NFR-\d+)" % re.escape(prefix) if prefix else r"^###\s+(NFR-\d+)"
    for line in text.splitlines():
        head = re.match(r"-\s+\*\*(BR-\d{3})\*\*", line) if kind == "BR" else re.match(nfr, line)
        if head:
            cur = head.group(1)
            out[cur] = [line]
        elif cur and (line.startswith((" ", "\t")) and line.strip() if kind == "BR" else not line.startswith("#")):
            out[cur].append(line)
        else:
            cur = None
    return {k: "\n".join(v).strip() for k, v in out.items()}


def entry_users(root, prefix, kind, ident):
    """UCs that apply the entry: the UC's own rules (trace_refresh.uc_rules) for a BR; for an NFR, the UC's
    file or its nfr-annotations/ file citing it."""
    import trace_refresh  # noqa: E402 (imports this module; loaded by the time this runs)
    base = os.path.join(root, "use-cases")
    users = []
    if not os.path.isdir(base):
        return users
    id_re = r"(?<![A-Za-z0-9-])%s(?![0-9.])" % re.escape(ident)
    notes = os.path.join(root, "nfr-annotations")
    for name in sorted(os.listdir(base)):
        uc = re.search(uc_pattern(prefix), name)
        if not uc:
            continue
        text = read(os.path.join(base, name))
        if kind == "BR":
            used = ident in trace_refresh.uc_rules(text, prefix, uc.group(1))
        else:
            used = bool(re.search(id_re, text)) or any(
                uc.group(1) in n and re.search(id_re, read(os.path.join(notes, n)))
                for n in (os.listdir(notes) if os.path.isdir(notes) else []))
        if used:
            users.append(uc.group(1))
    return users


def entry_lock(root, prefix, kind, ident):
    """(UC, reason) when the entry is applied by a UC the user approved at M2 and no change flow names either."""
    if change_open(root, ident):
        return None
    for uc in entry_users(root, prefix, kind, ident):
        if gate_state(root, uc).get("M2", ("", False))[1] and not change_open(root, uc):
            return uc, ("%s is applied by %s, approved at M2. %s past M2 changes only through a change flow "
                        "(its examples or values were confirmed): run /iconix-impact for %s (its change-impact "
                        "report carries **Status:** open until the gates are re-run)."
                        % (ident, uc, "A business rule" if kind == "BR" else "An NFR", ident))
    return None


def new_text(current, tool, inp):
    """The file text after the Edit / MultiEdit / Write, or None when it cannot be told."""
    if tool == "Write":
        return inp.get("content")
    edits = inp.get("edits") if tool == "MultiEdit" else [inp]
    text = current
    for e in edits or []:
        old, new = e.get("old_string", ""), e.get("new_string", "")
        if not old:
            return None
        text = text.replace(old, new) if e.get("replace_all") else text.replace(old, new, 1)
    return text


def check_shared_edit(root, rel, prefix, kind, tool, inp):
    """Deny reason when the edit changes or removes an entry that is locked; new entries are free (issue 60)."""
    current = read(os.path.join(root, rel))
    after = new_text(current, tool, inp)
    if after is None:
        return None
    old, new = entries(current, kind, prefix), entries(after, kind, prefix)
    reasons = [lock[1] for ident in sorted(old) if old[ident] != new.get(ident)
               for lock in [entry_lock(root, prefix, kind, ident)] if lock]
    return " ".join(reasons) or None


def shared_changed_after_approval(root, rel, prefix, kind):
    """Locked entries of a shared file that differ from the file at their approval commit, outside a change flow."""
    changed = git_time(root, rel)[0]
    if changed is None:
        return None
    current = entries(read(os.path.join(root, rel)), kind, prefix)
    reasons = []
    for ident in sorted(current):
        lock = entry_lock(root, prefix, kind, ident)
        report = approval_report(root, lock[0], "M2") if lock else None
        if not report or git_time(root, report)[1]:
            continue
        commit = subprocess.run(["git", "-C", root, "log", "-1", "--format=%H", "--", report],
                                stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=10).stdout.strip()
        then = subprocess.run(["git", "-C", root, "show", "%s:%s" % (commit, rel)], stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, timeout=10, encoding="utf-8", errors="replace")
        before = entries(then.stdout, kind, prefix) if commit and then.returncode == 0 else {}
        if ident in before and before[ident] != current[ident] and not change_after(root, [ident, lock[0]], changed):
            reasons.append("%s changed after the approval in %s, with no open change flow. %s" % (ident, report, lock[1]))
    return " ".join(reasons) or None


def check_artifact(root, rel, prefix):
    info = lock_info(root, rel, prefix)
    return info["reason"] if info else None


def git_time(root, rel):
    """(commit time of rel's last commit, or its file time when it has uncommitted changes; True when
    uncommitted). (None, False) outside git or for a file git does not know."""
    try:
        status = subprocess.run(["git", "-C", root, "status", "--porcelain", "--", rel], stdin=subprocess.DEVNULL,
                                capture_output=True, text=True, timeout=10)
        if status.returncode != 0:
            return None, False
        if status.stdout.strip():
            return os.path.getmtime(os.path.join(root, rel)), True
        log = subprocess.run(["git", "-C", root, "log", "-1", "--format=%ct", "--", rel], stdin=subprocess.DEVNULL,
                             capture_output=True, text=True, timeout=10)
        return (int(log.stdout.strip()), False) if log.returncode == 0 and log.stdout.strip() else (None, False)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None, False


def change_after(root, idents, when):
    """True when a change-impact report naming one of the IDs was last changed at or after `when`:
    the edit was made while that change flow ran (it is closed only after the edit)."""
    base = os.path.join(root, "change-impact")
    if not os.path.isdir(base):
        return False
    for name in os.listdir(base):
        rel = "change-impact/" + name
        text = read(os.path.join(base, name)) if name.endswith(".md") else ""
        if any(re.search(r"(?<![A-Za-z0-9-])%s(?![0-9])" % re.escape(i), text) for i in idents):
            t = git_time(root, rel)[0]
            if t is not None and t >= when:
                return True
    return False


def changed_after_approval(root, rel, prefix):
    """The lock reason when rel changed (commit or uncommitted change) after the approval it is locked by,
    outside a change flow: an edit made outside Claude Code, which the PreToolUse hook never saw (issue 41).
    An Accepted ADR has no approval report: only an uncommitted change counts."""
    info = lock_info(root, rel, prefix)
    if not info:
        return None
    changed, dirty = git_time(root, rel)
    if changed is None:
        return None
    if info["approval"] is None:
        return info["reason"] if dirty else None
    report = approval_report(root, *info["approval"])
    approved = git_time(root, report)[0] if report else None
    if approved is None or changed <= approved or change_after(root, info["idents"], changed):
        return None
    return "changed after the approval in %s, with no open change flow. %s" % (report, info["reason"])


LOCKED_FOLDERS = ("use-cases", "robustness", "sequence", "requirements", "adrs")


def check_files(root, prefix, rels):
    """[{"file", "reason"}] for the files changed after their approval outside a change flow."""
    out = []
    for rel in rels:
        rel = rel.replace(os.sep, "/")
        kind = shared_kind(root, rel)
        if kind and os.path.isfile(os.path.join(root, rel)):
            reason = shared_changed_after_approval(root, rel, prefix, kind)
            if reason:
                out.append({"file": rel, "reason": reason})
        elif rel.split("/", 1)[0] in LOCKED_FOLDERS and os.path.isfile(os.path.join(root, rel)):
            reason = changed_after_approval(root, rel, prefix)
            if reason:
                out.append({"file": rel, "reason": reason})
    return out


def changed_files(root, config):
    """Files changed on this branch (since the merge base with base_ref) or not yet committed."""
    rels = set()
    base = base_ref(root, config)
    if base:
        diff = subprocess.run(["git", "-C", root, "diff", "--name-only", base + "...HEAD"], stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, timeout=10)
        rels.update(diff.stdout.split())
    status = subprocess.run(["git", "-C", root, "status", "--porcelain", "-uall"], stdin=subprocess.DEVNULL,
                            capture_output=True, text=True, timeout=10)
    rels.update(line[3:].strip().strip('"').split(" -> ")[-1] for line in status.stdout.splitlines() if len(line) > 3)
    return sorted(rels)


def check_cli(args):
    """gate_guard.py --check [--staged] [--text] [<path> ...]: report approved artifacts changed outside a
    change flow (JSON, or one APPROVED_CHANGED line per file with --text).
    Used by the git pre-commit hook (.ci/hooks/pre-commit) and validate-traceability.sh. Exit 1 on findings."""
    config = _common.find_config(os.getcwd())
    if not config or not flag(config, "enabled") or not flag(config, "approved_artifacts"):
        _common.emit({"status": "skipped", "violations": []})
        return 0
    root = _common.artifact_root(config)
    rels = [a for a in args if a not in ("--staged", "--text")]
    if "--staged" in args:
        staged = subprocess.run(["git", "-C", root, "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
                                stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=10)
        rels += staged.stdout.split()
    found = check_files(root, _common.get_prefix(config), rels)
    if "--text" in args:
        for f in found:
            print("APPROVED_CHANGED: %s: %s" % (f["file"], f["reason"]))
    else:
        _common.emit({"status": "findings" if found else "ok", "violations": found})
    return 1 if found else 0


def tester_owned(root, rel):
    rows = read(os.path.join(root, "test-matrix.md"))
    for line in rows.splitlines():
        cells = [c.strip(" `") for c in line.split("|")]
        if len(cells) > 4 and re.search(r"TC-\d+", cells[1]) and cells[2].lower() not in ("unit", "type", ""):
            if any(rel == p.strip(" `") for p in re.split(r",|;|<br\s*/?>", cells[3]) if p.strip(" `")):
                return True
    return False


def find_bash():
    """Git for Windows' bash on Windows (System32 bash.exe is the WSL launcher); else bash on PATH."""
    if os.name == "nt":
        git = shutil.which("git")
        if git:
            base = os.path.dirname(os.path.dirname(os.path.realpath(git)))
            for cand in (os.path.join(base, "bin", "bash.exe"), os.path.join(base, "usr", "bin", "bash.exe")):
                if os.path.isfile(cand):
                    return cand
        found = shutil.which("bash")
        return found if found and "system32" not in found.lower() else None
    return shutil.which("bash")


def git_ok(root, *args):
    try:
        return subprocess.run(["git", "-C", root] + list(args), stdin=subprocess.DEVNULL, capture_output=True,
                              text=True, timeout=10).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def base_ref(root, config):
    """The branch a commit is checked against: git.integration_branch ({release} filled in), else
    git.default_branch, else main; origin/<branch> when fetched, else the local branch. '' when none exists."""
    integration = _common.config_value("git", "integration_branch", config)
    release = _common.config_value("project", "current_release", config)
    branches = [integration.replace("{release}", release)] if integration else []
    branches.append(_common.config_value("git", "default_branch", config) or "main")
    for branch in branches:
        for ref in ("origin/" + branch, branch):
            if git_ok(root, "rev-parse", "--verify", "--quiet", ref):
                return ref
    return ""


def wizard_answers(root):
    """(context, number of answered items) of the open wizard; None when none is open."""
    text = read(os.path.join(root, ".claude", "iconix-wizard.md"))
    if not re.match(r"Status:\s*open\b", text):
        return None
    context = re.search(r"^Context:\s*(.*)$", text, re.M)
    return (context.group(1).strip() if context else ""), len(re.findall(r"^\d+\.\s+\[x\]", text, re.M))


def check_bash(root, cmd, config):
    if flag(config, "wizard_ask") and re.search(r"wizard\.py\b.*\b(discard\b|open\b.*--replace\b)", cmd):
        open_wizard = wizard_answers(root)
        if open_wizard and open_wizard[1]:
            return decide("ask", "The open wizard (%s) holds %d answered item(s); discarding or replacing it drops "
                                 "those answers. Confirm only if they are recorded elsewhere or no longer needed."
                          % (open_wizard[0] or "no context", open_wizard[1]))
    if flag(config, "commit_validation") and re.search(r"(^|[;&|]\s*)git\s+(-C\s+\S+\s+)?commit\b", cmd):
        script = os.path.join(root, ".ci", "validate-traceability.sh")
        bash = find_bash()
        if os.path.isfile(script) and bash:
            base = base_ref(root, config)
            # against the base branch, staged files included; without any base branch, a full scan
            args = [base] if base else ["--full-scan"]
            env = dict(os.environ, ICONIX_INCLUDE_STAGED="1")
            try:
                res = subprocess.run([bash, ".ci/validate-traceability.sh"] + args, cwd=root, stdin=subprocess.DEVNULL,
                                     capture_output=True, text=True, timeout=300, env=env)
            except (OSError, subprocess.SubprocessError):
                res = None
            if res is not None and res.returncode != 0:
                tail = "\n".join((res.stdout + res.stderr).strip().splitlines()[-8:])
                return decide("deny", "validate-traceability.sh fails, so this commit is blocked. Fix the findings, "
                                      "then commit again:\n" + tail)
    if flag(config, "merge_ask"):
        default = _common.config_value("git", "default_branch", config) or "main"
        branch = ""
        try:
            branch = subprocess.run(["git", "-C", root, "branch", "--show-current"], stdin=subprocess.DEVNULL, capture_output=True,
                                    text=True, timeout=10).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            pass
        if (re.search(r"\bgit\s+merge\b", cmd) and branch == default) or re.search(r"\bgh\s+pr\s+merge\b", cmd) \
                or re.search(r"\baz\s+repos\s+pr\s+update\b.*--status\s+completed", cmd):
            return decide("ask", "Merge into %s: the kit asks a person to confirm every merge to the production "
                                 "branch (CI green, PR approved, gate reports approved)." % default)
        deploys = _common.config_value("hooks", "deploy_commands", config)
        for pat in re.findall(r'"([^"]+)"|\'([^\']+)\'', deploys):
            pat = pat[0] or pat[1]
            if pat and pat in cmd:
                return decide("ask", "Deploy command (%s): the kit asks a person to confirm every deploy "
                                     "(hooks.deploy_commands)." % pat)
    return None


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "--check":
        return check_cli(argv[1:])
    try:
        raw = sys.stdin.buffer.read() if hasattr(sys.stdin, "buffer") else sys.stdin.read()
        # the hook input is UTF-8 JSON; Windows' default stdin code page would garble non-ASCII text
        data = json.loads((raw.decode("utf-8", errors="replace") if isinstance(raw, bytes) else raw) or "{}")
    except ValueError:
        return 0
    root = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
    config = _common.find_config(root)
    if not config or not flag(config, "enabled"):
        return 0
    root = _common.artifact_root(config)
    tool, inp = data.get("tool_name", ""), data.get("tool_input") or {}
    out = None
    if tool in EDIT_TOOLS:
        path = inp.get("file_path") or inp.get("notebook_path") or ""
        rel = os.path.relpath(os.path.abspath(path), root).replace(os.sep, "/") if path else ""
        if rel and not rel.startswith(".."):
            prefix = _common.get_prefix(config)
            kind = shared_kind(root, rel)
            if not flag(config, "approved_artifacts"):
                reason = None
            elif kind:
                reason = check_shared_edit(root, rel, prefix, kind, tool, inp)
            else:
                reason = check_artifact(root, rel, prefix)
            if reason:
                out = decide("deny", reason)
            elif flag(config, "tester_tests") and data.get("agent_type") == "iconix-developer" and tester_owned(root, rel):
                out = decide("deny", "%s holds a Tester-owned test (non-unit TC in test-matrix.md). The Developer "
                                     "never edits it, so a fix cannot weaken its check: report the failing test to "
                                     "the Tester instead." % rel)
    elif tool == "Bash":
        out = check_bash(root, inp.get("command", ""), config)
    if out:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
