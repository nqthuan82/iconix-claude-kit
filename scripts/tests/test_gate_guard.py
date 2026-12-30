"""Tests for gate_guard.py — PreToolUse guardrails behind the gates (backlog F1)."""

import io
import json

import gate_guard

M2 = ("# Milestone M2\n\n## Milestone\n- **Scope:** UCs: PRJ-UC-001\n\n## Recommendation\n\n**READY**\n\n"
      "## Dispositions\n\n| Date | Blocker | Decision | Decided by |\n|---|---|---|---|\n"
      "| 2026-12-28 | Gate M2 | Approved by user | User (\"approve\") |\n")


def put(root, rel, text):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.encode("utf-8"))


def project(tmp_path, hooks=""):
    put(tmp_path, "iconix.config.yaml", 'project:\n  prefix: "PRJ"\ngit:\n  default_branch: "main"\n' + hooks)
    put(tmp_path, "use-cases/PRJ-UC-001-a.md", "# PRJ-UC-001\n")
    put(tmp_path, "robustness/PRJ-RB-001-a.puml", "@startuml\n' PRJ-UC-001\n@enduml\n")
    put(tmp_path, "sequence/PRJ-SD-001-a.puml", "@startuml\n' PRJ-UC-001\n@enduml\n")
    put(tmp_path, "adrs/PRJ-ADR-001-a.md", "# PRJ-ADR-001\n\n## Status\nAccepted by PO, 2026-12-28\n")
    put(tmp_path, "adrs/PRJ-ADR-002-b.md", "# PRJ-ADR-002\n\n## Status\nProposed\n")
    return tmp_path


def run(tmp_path, payload, capsys, monkeypatch):
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(tmp_path))
    monkeypatch.delenv("ICONIX_CONFIG_PATH", raising=False)
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload)))
    assert gate_guard.main() == 0
    out = capsys.readouterr().out.strip()
    return json.loads(out)["hookSpecificOutput"] if out else None


def edit(tmp_path, rel, agent=None):
    d = {"tool_name": "Edit", "tool_input": {"file_path": str(tmp_path / rel)}}
    if agent:
        d["agent_type"] = agent
    return d


def test_unapproved_artifacts_are_free(tmp_path, capsys, monkeypatch):
    project(tmp_path)
    assert run(tmp_path, edit(tmp_path, "use-cases/PRJ-UC-001-a.md"), capsys, monkeypatch) is None
    assert run(tmp_path, edit(tmp_path, "adrs/PRJ-ADR-002-b.md"), capsys, monkeypatch) is None


def test_approved_m2_locks_uc_and_rb_until_change_flow(tmp_path, capsys, monkeypatch):
    project(tmp_path)
    put(tmp_path, "milestone-reports/M2-2026-12-28.md", M2)
    for rel in ("use-cases/PRJ-UC-001-a.md", "robustness/PRJ-RB-001-a.puml"):
        out = run(tmp_path, edit(tmp_path, rel), capsys, monkeypatch)
        assert out["permissionDecision"] == "deny" and "/iconix-impact" in out["permissionDecisionReason"]
    assert run(tmp_path, edit(tmp_path, "sequence/PRJ-SD-001-a.puml"), capsys, monkeypatch) is None  # M3 not approved
    put(tmp_path, "change-impact/CI-2026-12-29.md", "# CI\n- **Status:** open\n- PRJ-UC-001\n")
    assert run(tmp_path, edit(tmp_path, "use-cases/PRJ-UC-001-a.md"), capsys, monkeypatch) is None


def test_m3_not_ready_reopens_and_phase9_cycle(tmp_path, capsys, monkeypatch):
    project(tmp_path)
    put(tmp_path, "milestone-reports/M2-2026-12-28.md", M2)
    put(tmp_path, "milestone-reports/M3-2026-12-29.md", "## Milestone\n- **Scope:** UCs: PRJ-UC-001\n\n## Recommendation\n\n**NOT READY**\n")
    assert run(tmp_path, edit(tmp_path, "robustness/PRJ-RB-001-a.puml"), capsys, monkeypatch) is None
    put(tmp_path, "milestone-reports/M3-2026-12-30.md", M2.replace("M2", "M3"))
    assert run(tmp_path, edit(tmp_path, "sequence/PRJ-SD-001-a.puml"), capsys, monkeypatch)["permissionDecision"] == "deny"
    put(tmp_path, "phase9-cycles/UC-001-cycle.md", "## Exit\n- **Implementation merge commit:** <SHA, date>\n")
    assert run(tmp_path, edit(tmp_path, "sequence/PRJ-SD-001-a.puml"), capsys, monkeypatch) is None
    put(tmp_path, "phase9-cycles/UC-001-cycle.md", "## Exit\n- **Implementation merge commit:** abc1234, 2026-12-31\n")
    assert run(tmp_path, edit(tmp_path, "sequence/PRJ-SD-001-a.puml"), capsys, monkeypatch)["permissionDecision"] == "deny"


def test_accepted_adr_and_disable(tmp_path, capsys, monkeypatch):
    project(tmp_path)
    out = run(tmp_path, edit(tmp_path, "adrs/PRJ-ADR-001-a.md"), capsys, monkeypatch)
    assert out["permissionDecision"] == "deny" and "supersedes" in out["permissionDecisionReason"]
    project(tmp_path, "hooks:\n  enabled: false\n")
    assert run(tmp_path, edit(tmp_path, "adrs/PRJ-ADR-001-a.md"), capsys, monkeypatch) is None


def test_tester_owned_tests(tmp_path, capsys, monkeypatch):
    project(tmp_path)
    put(tmp_path, "test-matrix.md", "| TC | Type | Test file(s) | Status |\n|---|---|---|---|\n"
        "| PRJ-TC-001 | unit | `tests/u.py` | Pass |\n| PRJ-TC-002 | system | `tests/s.py` | Pass |\n")
    out = run(tmp_path, edit(tmp_path, "tests/s.py", "iconix-developer"), capsys, monkeypatch)
    assert out["permissionDecision"] == "deny"
    assert run(tmp_path, edit(tmp_path, "tests/u.py", "iconix-developer"), capsys, monkeypatch) is None
    assert run(tmp_path, edit(tmp_path, "tests/s.py", "iconix-tester"), capsys, monkeypatch) is None
    assert run(tmp_path, edit(tmp_path, "tests/s.py"), capsys, monkeypatch) is None


def test_bash_merge_and_deploy_ask(tmp_path, capsys, monkeypatch):
    project(tmp_path, 'hooks:\n  deploy_commands: ["helm upgrade", "kubectl apply"]\n')
    bash = lambda c: {"tool_name": "Bash", "tool_input": {"command": c}}
    assert run(tmp_path, bash("gh pr merge 12 --squash"), capsys, monkeypatch)["permissionDecision"] == "ask"
    assert run(tmp_path, bash("helm upgrade app ./chart"), capsys, monkeypatch)["permissionDecision"] == "ask"
    assert run(tmp_path, bash("git status"), capsys, monkeypatch) is None


def test_commit_blocked_when_validator_fails(tmp_path, capsys, monkeypatch):
    project(tmp_path)
    put(tmp_path, ".ci/validate-traceability.sh", "echo 'FAIL: x.cs has no Traceability comment'; exit 1\n")
    out = run(tmp_path, {"tool_name": "Bash", "tool_input": {"command": "git add -A && git commit -m x"}}, capsys, monkeypatch)
    assert out["permissionDecision"] == "deny" and "no Traceability comment" in out["permissionDecisionReason"]
    put(tmp_path, ".ci/validate-traceability.sh", "exit 0\n")
    assert run(tmp_path, {"tool_name": "Bash", "tool_input": {"command": "git commit -m x"}}, capsys, monkeypatch) is None


def test_commit_check_uses_integration_branch_and_staged_files(tmp_path, capsys, monkeypatch):
    import subprocess
    project(tmp_path, hooks="")
    cfg = tmp_path / "iconix.config.yaml"
    cfg.write_text('project:\n  prefix: "PRJ"\n  current_release: "R1"\ngit:\n  default_branch: "master"\n'
                   '  integration_branch: "RC/{release}"\n', encoding="utf-8")
    put(tmp_path, ".ci/validate-traceability.sh", 'echo "args=$* staged=$ICONIX_INCLUDE_STAGED" > .ci/called.txt; exit 0\n')
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    for c in (["git", "init", "-q", "-b", "RC/R1"], ["git", "add", "-A"], git + ["commit", "-q", "-m", "x"]):
        subprocess.run(c, cwd=tmp_path, capture_output=True, stdin=subprocess.DEVNULL)
    if not gate_guard.find_bash():
        return
    assert run(tmp_path, {"tool_name": "Bash", "tool_input": {"command": "git commit -m y"}}, capsys, monkeypatch) is None
    assert (tmp_path / ".ci" / "called.txt").read_text().strip() == "args=RC/R1 staged=1"


def test_uc_named_only_under_not_in_scope_is_not_approved(tmp_path, capsys, monkeypatch):
    project(tmp_path)
    put(tmp_path, "robustness/PRJ-RB-003-c.puml", "@startuml\n' PRJ-UC-003\n@enduml\n")
    put(tmp_path, "use-cases/PRJ-UC-003-c.md", "# PRJ-UC-003\n")
    put(tmp_path, "milestone-reports/M2-2026-12-28.md",
        M2.replace("UCs: PRJ-UC-001", "UCs: PRJ-UC-001. Not in scope: PRJ-UC-003 (no M2 run yet)"))
    payload = {"tool_name": "Edit", "tool_input": {"file_path": str(tmp_path / "robustness/PRJ-RB-003-c.puml")}}
    assert run(tmp_path, payload, capsys, monkeypatch) is None
    payload = {"tool_name": "Edit", "tool_input": {"file_path": str(tmp_path / "robustness/PRJ-RB-001-a.puml")}}
    put(tmp_path, "robustness/PRJ-RB-001-a.puml", "@startuml\n' PRJ-UC-001\n@enduml\n")
    assert run(tmp_path, payload, capsys, monkeypatch)["permissionDecision"] == "deny"


def test_wizard_discard_asks_when_answers_would_be_lost(tmp_path, capsys, monkeypatch):
    project(tmp_path)
    bash = lambda c: {"tool_name": "Bash", "tool_input": {"command": c}}
    put(tmp_path, ".claude/iconix-wizard.md", "Status: open 2026-12-29\nContext: M1 UC-003\n1. [x] A → 1\n2. [ ] B → 2\n")
    out = run(tmp_path, bash("python3 .claude/scripts/wizard.py discard"), capsys, monkeypatch)
    assert out["permissionDecision"] == "ask" and "1 answered" in out["permissionDecisionReason"]
    out = run(tmp_path, bash("python3 .claude/scripts/wizard.py open --replace --context x --item 'a|1'"), capsys, monkeypatch)
    assert out["permissionDecision"] == "ask"
    assert run(tmp_path, bash("python3 .claude/scripts/wizard.py settle 2"), capsys, monkeypatch) is None
    put(tmp_path, ".claude/iconix-wizard.md", "Status: open 2026-12-29\nContext: x\n1. [ ] A → 1\n")
    assert run(tmp_path, bash("python3 .claude/scripts/wizard.py discard"), capsys, monkeypatch) is None
    put(tmp_path, ".claude/iconix-wizard.md", "Status: open 2026-12-29\n1. [x] A → 1\n")
    project(tmp_path, "hooks:\n  wizard_ask: false\n")
    assert run(tmp_path, bash("python3 .claude/scripts/wizard.py discard"), capsys, monkeypatch) is None


def test_requirement_cited_by_uc_past_m2_needs_change_flow(tmp_path, capsys, monkeypatch):
    """Issue 58: a REQ a UC approved at M2 cites changes only in a change flow."""
    project(tmp_path)
    put(tmp_path, "requirements/PRJ-REQ-001-a.md", "# PRJ-REQ-001\n")
    put(tmp_path, "requirements/PRJ-REQ-002-b.md", "# PRJ-REQ-002\n")
    put(tmp_path, "use-cases/PRJ-UC-001-a.md", "# PRJ-UC-001\n\n## Traceability\n- **Requirements:** PRJ-REQ-001\n")
    assert run(tmp_path, edit(tmp_path, "requirements/PRJ-REQ-001-a.md"), capsys, monkeypatch) is None  # no M2 yet
    put(tmp_path, "milestone-reports/M2-2026-12-28.md", M2)
    out = run(tmp_path, edit(tmp_path, "requirements/PRJ-REQ-001-a.md"), capsys, monkeypatch)
    assert out["permissionDecision"] == "deny" and "PRJ-UC-001" in out["permissionDecisionReason"]
    assert run(tmp_path, edit(tmp_path, "requirements/PRJ-REQ-002-b.md"), capsys, monkeypatch) is None  # no UC cites it
    put(tmp_path, "change-impact/CI-2026-12-29.md", "# CI\n- **Status:** open\n- PRJ-REQ-001\n")
    assert run(tmp_path, edit(tmp_path, "requirements/PRJ-REQ-001-a.md"), capsys, monkeypatch) is None


def test_multi_uc_report_uses_the_uc_row_and_first_scope_sentence(tmp_path, capsys, monkeypatch):
    """Issues 54/55: the UC's own verdict row; a UC named after the first Scope sentence is not in scope."""
    project(tmp_path)
    put(tmp_path, "use-cases/PRJ-UC-002-b.md", "# PRJ-UC-002\n")
    put(tmp_path, "milestone-reports/M2-2026-12-28.md", M2.replace(
        "UCs: PRJ-UC-001", "PRJ-UC-001 only. PRJ-UC-002 has no RB yet, so it is out of scope").replace(
        "## Recommendation", "## Verdict per UC\n\n| UC | Verdict |\n|---|---|\n| PRJ-UC-001 | READY |\n\n## Recommendation"))
    assert run(tmp_path, edit(tmp_path, "use-cases/PRJ-UC-002-b.md"), capsys, monkeypatch) is None
    assert run(tmp_path, edit(tmp_path, "use-cases/PRJ-UC-001-a.md"), capsys, monkeypatch)["permissionDecision"] == "deny"


def git(root, *args, date=None):
    import os
    import subprocess
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@t")
    if date:
        env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
    subprocess.run(["git", "-C", str(root)] + list(args), check=True, capture_output=True, env=env,
                   stdin=subprocess.DEVNULL)


def test_check_finds_approved_artifact_changed_outside_a_change_flow(tmp_path, capsys, monkeypatch):
    """Issue 41: an approved UC changed and committed after its approval, outside a change flow."""
    project(tmp_path)
    put(tmp_path, "milestone-reports/M2-2026-12-28.md", M2)
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "approved", date="2026-12-28T10:00:00")
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("ICONIX_CONFIG_PATH", raising=False)
    assert gate_guard.main(["--check", "use-cases/PRJ-UC-001-a.md"]) == 0
    capsys.readouterr()
    put(tmp_path, "use-cases/PRJ-UC-001-a.md", "# PRJ-UC-001\nedited in an editor\n")
    git(tmp_path, "commit", "-q", "-am", "edit", date="2026-12-29T10:00:00")
    assert gate_guard.main(["--check", "use-cases/PRJ-UC-001-a.md", "sequence/PRJ-SD-001-a.puml"]) == 1
    out = json.loads(capsys.readouterr().out)
    assert [v["file"] for v in out["violations"]] == ["use-cases/PRJ-UC-001-a.md"]
    assert "M2-2026-12-28.md" in out["violations"][0]["reason"]
    put(tmp_path, "change-impact/CI-2026-12-29.md", "# CI\n- **Status:** closed 2026-12-29\n- PRJ-UC-001\n")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "flow", date="2026-12-29T11:00:00")
    assert gate_guard.main(["--check", "use-cases/PRJ-UC-001-a.md"]) == 0  # edited while that flow ran


def test_check_staged_accepted_adr(tmp_path, capsys, monkeypatch):
    project(tmp_path)
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "init", date="2026-12-28T10:00:00")
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("ICONIX_CONFIG_PATH", raising=False)
    put(tmp_path, "adrs/PRJ-ADR-001-a.md", "# PRJ-ADR-001\n\n## Status\nAccepted by PO, 2026-12-28\nedited\n")
    git(tmp_path, "add", "adrs/PRJ-ADR-001-a.md")
    assert gate_guard.main(["--check", "--staged"]) == 1
    assert json.loads(capsys.readouterr().out)["violations"][0]["file"] == "adrs/PRJ-ADR-001-a.md"


BR_FILE = ("# Business Rules\n\n## Invariants\n- **BR-001** | At most 10 copies. | DEFINED\n"
           "  - **BR-001.1** (edge) | 10 copies; add one → refused. | confirmed 2026-12-28\n"
           "- **BR-002** | Total in euro. | DEFINED\n\n## Candidate missing rules\n- BR-009 maybe\n")


def shared_project(tmp_path):
    project(tmp_path)
    put(tmp_path, "docs/business-rules.md", BR_FILE)
    put(tmp_path, "docs/nfr-catalog.md", "# NFR\n\n## NFRs\n\n### PRJ-NFR-001 — Search time\np95 ≤ 1 s\n\n"
                                          "### PRJ-NFR-002 — Uptime\n99%\n")
    put(tmp_path, "use-cases/PRJ-UC-001-a.md", "# PRJ-UC-001\n\nBR-001 (copy limit). BR-002 applies in PRJ-UC-002.\n")
    put(tmp_path, "nfr-annotations/PRJ-UC-001-nfr.md", "# NFR\n- PRJ-NFR-001\n")
    put(tmp_path, "milestone-reports/M2-2026-12-28.md", M2)


def shared_edit(tmp_path, rel, old, new):
    return {"tool_name": "Edit", "tool_input": {"file_path": str(tmp_path / rel), "old_string": old, "new_string": new}}


def test_rule_and_nfr_entries_applied_by_uc_past_m2_are_locked(tmp_path, capsys, monkeypatch):
    """Issue 60: a BR or NFR entry a UC approved at M2 applies changes only in a change flow; new entries are free."""
    shared_project(tmp_path)
    out = run(tmp_path, shared_edit(tmp_path, "docs/business-rules.md", "add one → refused", "add one → allowed"),
              capsys, monkeypatch)
    assert out["permissionDecision"] == "deny" and "BR-001" in out["permissionDecisionReason"]
    assert run(tmp_path, shared_edit(tmp_path, "docs/business-rules.md", "Total in euro.", "Total in EUR."),
               capsys, monkeypatch) is None  # BR-002 is owned by PRJ-UC-002 (named in the same sentence)
    assert run(tmp_path, shared_edit(tmp_path, "docs/business-rules.md", "\n\n## Candidate", "\n- **BR-003** | New. | DEFINED\n\n## Candidate"),
               capsys, monkeypatch) is None  # a new rule
    out = run(tmp_path, shared_edit(tmp_path, "docs/nfr-catalog.md", "p95 ≤ 1 s", "p95 ≤ 2 s"), capsys, monkeypatch)
    assert out["permissionDecision"] == "deny" and "PRJ-NFR-001" in out["permissionDecisionReason"]
    assert run(tmp_path, shared_edit(tmp_path, "docs/nfr-catalog.md", "99%", "99.9%"), capsys, monkeypatch) is None
    put(tmp_path, "change-impact/CI-2026-12-29.md", "# CI\n- **Status:** open\n- BR-001\n")
    assert run(tmp_path, shared_edit(tmp_path, "docs/business-rules.md", "add one → refused", "add one → allowed"),
               capsys, monkeypatch) is None


def test_check_finds_rule_changed_after_approval(tmp_path, capsys, monkeypatch):
    shared_project(tmp_path)
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "approved", date="2026-12-28T10:00:00")
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("ICONIX_CONFIG_PATH", raising=False)
    put(tmp_path, "docs/business-rules.md", BR_FILE.replace("refused", "allowed").replace("in euro", "in EUR")
        .replace("\n\n## Candidate", "\n- **BR-003** | New. | DEFINED\n\n## Candidate"))
    git(tmp_path, "commit", "-q", "-am", "edit", date="2026-12-29T10:00:00")
    assert gate_guard.main(["--check", "docs/business-rules.md"]) == 1
    reason = json.loads(capsys.readouterr().out)["violations"][0]["reason"]
    assert "BR-001 changed after the approval" in reason and "BR-002" not in reason and "BR-003" not in reason
