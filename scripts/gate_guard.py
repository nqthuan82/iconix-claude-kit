#!/usr/bin/env python3
"""PreToolUse hook: deterministic guardrails behind the ICONIX gates (backlog F1).

Installed by iconix-init into .claude/settings.json (settings_merge.py). Reads the hook
JSON on stdin and answers with a permission decision on stdout. Every deny or ask names
the reason and the route to approval. Settings live in iconix.config.yaml `hooks:`;
`hooks.enabled: false` turns every check off.

Checks
  approved_artifacts  Edit/Write of an artifact whose gate the user approved:
                      use-cases/ and robustness/ after M2, a requirements/ file a
                      UC approved at M2 cites, sequence/ after M3 (open again
                      while the UC's Phase 9 cycle is open), adrs/ with Status Accepted.
                      Allowed while a change-impact report citing the UC or ADR is open
                      (`**Status:** open`), or while the UC's latest gate run is NOT READY.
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


def gate_state(root, uc):
    """{gate: (latest verdict, approved)} for the UC, from milestone-reports/."""
    state = {}
    base = os.path.join(root, "milestone-reports")
    if not os.path.isdir(base):
        return state
    for name in sorted(os.listdir(base)):
        m = re.match(r"(M[123])-(\d{4}-\d{2}-\d{2})(?:-r(\d+))?\.md$", name)
        if not m:
            continue
        text = read(os.path.join(base, name))
        # only the UCs the run covers, as in trace_refresh.py (_common.scope_text)
        uc_re = r"(?<![A-Za-z0-9-])%s(?![0-9])" % re.escape(uc)
        if not re.search(uc_re, _common.scope_text(text)):
            continue
        rec = re.search(r"## Recommendation\s+\**\s*(NOT READY|READY)", text)
        own = [v for first, v in _common.verdict_rows(text) if re.search(uc_re, first)]
        verdict = own[0] if own else (rec.group(1) if rec else "")
        disp = text.split("## Dispositions", 1)[1] if "## Dispositions" in text else ""
        approved = verdict == "READY" and any(
            re.search(r"approv", cells[3], re.I) and re.match(r"\s*user", cells[4], re.I)
            for cells in (row.split("|") for row in disp.splitlines()) if len(cells) >= 6)
        key = (m.group(2), int(m.group(3) or 1))
        if m.group(1) not in state or key >= state[m.group(1)][2]:
            prev = state.get(m.group(1), ("", False, key))[1]
            state[m.group(1)] = (verdict, approved or prev, key)
    return {g: (v, a) for g, (v, a, _) in state.items()}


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


def check_artifact(root, rel, prefix):
    folder = rel.split("/", 1)[0]
    text = read(os.path.join(root, rel))
    if folder == "adrs":
        status = re.search(r"## Status\s+(\S+)", text)
        adr = re.search(r"([A-Z]+-)?ADR-\d+", os.path.basename(rel))
        if status and status.group(1).lower().startswith("accepted") and adr and not change_open(root, adr.group(0)):
            return ("%s is Accepted. Change an accepted decision by writing a new ADR that supersedes it, "
                    "or open a change flow (/iconix-impact; change-impact report with **Status:** open citing %s)."
                    % (rel, adr.group(0)))
        return None
    if folder == "requirements":
        return check_requirement(root, rel, prefix)
    gate = {"use-cases": "M2", "robustness": "M2", "sequence": "M3"}.get(folder)
    if not gate:
        return None
    if folder == "use-cases":
        m = re.search(r"((?:%s-)?UC-\d+)" % re.escape(prefix) if prefix else r"(UC-\d+)", os.path.basename(rel))
    else:
        m = re.search(r"((?:%s-)?UC-\d+)" % re.escape(prefix) if prefix else r"(UC-\d+)", text)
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
    return ("%s belongs to %s, approved at %s. Approved artifacts change only through a change flow: run "
            "/iconix-impact for %s (its change-impact report carries **Status:** open until the gates are re-run)."
            % (rel, uc, gate, uc))


def check_requirement(root, rel, prefix):
    """A REQ cited by a UC the user approved at M2 changes only in a change flow (issue 58)."""
    m = re.search(r"((?:%s-)?REQ-\d+)" % re.escape(prefix) if prefix else r"(REQ-\d+)", os.path.basename(rel))
    base = os.path.join(root, "use-cases")
    if not m or not os.path.isdir(base) or change_open(root, m.group(1)):
        return None
    req = m.group(1)
    for name in sorted(os.listdir(base)):
        uc = re.search(r"((?:%s-)?UC-\d+)" % re.escape(prefix) if prefix else r"(UC-\d+)", name)
        if not uc or not re.search(r"(?<![A-Za-z0-9-])%s(?![0-9])" % re.escape(req), read(os.path.join(base, name))):
            continue
        if gate_state(root, uc.group(1)).get("M2", ("", False))[1] and not change_open(root, uc.group(1)):
            return ("%s is cited by %s, approved at M2. A requirement past M2 changes only through a change flow, "
                    "notes and closed open points included: run /iconix-impact for %s (its change-impact report "
                    "carries **Status:** open until the gates are re-run)." % (rel, uc.group(1), req))
    return None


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
    try:
        data = json.loads(sys.stdin.read() or "{}")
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
            reason = check_artifact(root, rel, _common.get_prefix(config)) if flag(config, "approved_artifacts") else None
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
