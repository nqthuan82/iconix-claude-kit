"""Tests for progress_report.py — the HTML progress report (backlog: Progress report)."""

import json
import shutil
import subprocess

import progress_report as pr

APPROVED = ("# Milestone {g}\n\n## Milestone\n- **Scope:** UCs: PRJ-UC-001\n\n## Recommendation\n\n**READY**\n\n"
            "## Dispositions\n\n| Date | Blocker | Decision | Decided by |\n|---|---|---|---|\n"
            "| 2026-12-28 | Gate {g} | Approved by user | User (\"approve\") |\n")
NOT_APPROVED = "# Milestone {g}\n\n## Milestone\n- **Scope:** UCs: PRJ-UC-001\n\n## Recommendation\n\n**READY**\n"


def put(root, rel, text):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.encode("utf-8"))


def project(tmp_path):
    put(tmp_path, "iconix.config.yaml", 'project:\n  name: "Demo"\n  prefix: "PRJ"\n  current_release: "R1"\n')
    put(tmp_path, "use-cases/PRJ-UC-001-order.md",
        "# PRJ-UC-001: Place Order\n\n## Metadata\n- **Release:** R1\n\nCites PRJ-REQ-001.\n")
    put(tmp_path, "use-cases/PRJ-UC-002-later.md", "# PRJ-UC-002: Later\n\n## Metadata\n- **Release:** backlog\n")
    put(tmp_path, "requirements/PRJ-REQ-001-order.md", "# PRJ-REQ-001\n")
    put(tmp_path, "requirements/PRJ-REQ-009-other.md", "# PRJ-REQ-009\n")
    put(tmp_path, "robustness/PRJ-RB-001-order.puml", "@startuml PRJ-RB-001\n' PRJ-UC-001: Place Order\n@enduml\n")
    put(tmp_path, "robustness/PRJ-RB-002-other.puml", "@startuml\n' PRJ-UC-003: Other, invokes PRJ-UC-001\n@enduml\n")
    put(tmp_path, "test-cases/PRJ-TC-001-a.md", "# PRJ-TC-001\n\n## Traceability\n- **Use Case:** PRJ-UC-001\n")
    put(tmp_path, "test-cases/PRJ-TC-002-b.md",
        "# PRJ-TC-002\n\n## Traceability\n- **Use Case:** PRJ-UC-003\n\nOn the page of PRJ-UC-001.\n")
    return tmp_path


def states(tmp_path, uc="PRJ-UC-001"):
    data = pr.build(str(tmp_path), content=False)
    return {u["uc"]: u for u in data["ucs"]}[uc]


def test_steps_follow_gates_and_cycle(tmp_path):
    project(tmp_path)
    u = states(tmp_path)
    assert u["current"] == "req" and u["states"]["m1"][0] == "todo"
    put(tmp_path, "milestone-reports/M1-2026-12-28.md", NOT_APPROVED.format(g="M1"))
    u = states(tmp_path)
    assert u["current"] == "m1" and u["states"]["m1"] == ["current", "waiting:milestone-reports/M1-2026-12-28.md"]
    put(tmp_path, "milestone-reports/M1-2026-12-28-r2.md", APPROVED.format(g="M1"))
    put(tmp_path, "milestone-reports/M2-2026-12-29.md", APPROVED.format(g="M2"))
    put(tmp_path, "milestone-reports/M3-2026-12-30.md", APPROVED.format(g="M3"))
    u = states(tmp_path)
    assert u["current"] == "p91" and u["states"]["p91"][1] == "no_cycle"
    put(tmp_path, "phase9-cycles/UC-001-cycle.md", "## Iteration log\n| 1 | 2026-12-30 | x | y | REQUEST CHANGES — R-1 | r |\n")
    assert states(tmp_path)["current"] == "p93"
    put(tmp_path, "phase9-cycles/UC-001-cycle.md",
        "## Iteration log\n| 1 | 2026-12-30 | x | y | APPROVE WITH NOTES | r |\n\n## Exit\n"
        "- **Implementation merge commit:** abc1234 on RC/R1\n")
    u = states(tmp_path)
    assert u["current"] == "done" and u["states"]["p93"][0] == "skipped" and u["states"]["p94"] == ["done", "merged:abc1234"]


def test_missing_approval_is_inferred_from_later_work_and_backlog_is_greyed(tmp_path):
    project(tmp_path)
    put(tmp_path, "milestone-reports/M1-2026-12-28.md", NOT_APPROVED.format(g="M1"))  # older kit: no Dispositions
    put(tmp_path, "milestone-reports/M2-2026-12-29.md", APPROVED.format(g="M2"))
    u = states(tmp_path)
    assert u["states"]["m1"] == ["inferred", "no_approval"] and u["states"]["m2"][0] == "done"
    assert u["current"] == "cdr"
    b = states(tmp_path, "PRJ-UC-002")
    assert b["current"] == "backlog" and {s[0] for s in b["states"].values()} == {"todo"}


def test_artifacts_belong_to_the_uc_they_are_written_for(tmp_path):
    project(tmp_path)
    a = states(tmp_path)["artifacts"]
    assert a["req"] == ["use-cases/PRJ-UC-001-order.md", "requirements/PRJ-REQ-001-order.md"]
    assert a["pd"] == ["robustness/PRJ-RB-001-order.puml"]  # RB-002 only mentions the UC
    assert a["cdr"] == ["test-cases/PRJ-TC-001-a.md"]  # TC-002 is written for UC-003


def test_compare_with_the_approved_commit(tmp_path):
    if not shutil.which("git"):
        return
    project(tmp_path)
    put(tmp_path, "milestone-reports/M1-2026-12-28.md", APPROVED.format(g="M1"))
    put(tmp_path, "milestone-reports/M2-2026-12-29.md", APPROVED.format(g="M2"))
    for cmd in (["init", "-q"], ["add", "-A"],
                ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "-m", "m2"]):
        subprocess.run(["git", "-C", str(tmp_path)] + cmd, check=True, capture_output=True, stdin=subprocess.DEVNULL)
    put(tmp_path, "robustness/PRJ-RB-001-order.puml", "@startuml PRJ-RB-001\n' PRJ-UC-001: Place Order\nA -> B\n@enduml\n")
    put(tmp_path, "test-cases/PRJ-TC-003-c.md", "# PRJ-TC-003\n\n## Traceability\n- **Use Case:** PRJ-UC-001\n")
    u = states(tmp_path)
    assert u["baseline"]["gate"] == "M2"
    c = u["compare"]
    assert c["robustness/PRJ-RB-001-order.puml"]["state"] == "changed" and "+A -> B" in c["robustness/PRJ-RB-001-order.puml"]["diff"]
    assert c["test-cases/PRJ-TC-003-c.md"]["state"] == "new"
    assert c["use-cases/PRJ-UC-001-order.md"]["state"] == "same"


def test_change_and_bug_loops(tmp_path):
    project(tmp_path)
    put(tmp_path, "use-cases/PRJ-UC-003-other.md", "# PRJ-UC-003: Other\n\n## Metadata\n- **Release:** R1\n")
    put(tmp_path, "change-impact/CI-2026-12-29.md",
        "# CI\n\n- **Status:** open\n\n## Trigger\n- **Changed artifact:** PRJ-REQ-001; PRJ-UC-001\n\n"
        "## Affected artifacts\n| ID | Type |\n|---|---|\n| PRJ-UC-003 | Use Case |\n")
    u = states(tmp_path)
    assert u["states"]["chg"] == ["current", "open:1"] and u["current"] == "chg"
    assert states(tmp_path, "PRJ-UC-003")["artifacts"]["chg"] == []  # blast radius only
    put(tmp_path, "change-impact/CI-2026-12-29.md", "# CI\n\n- **Status:** closed 2026-12-30\n\n## Trigger\n"
        "- **Changed artifact:** PRJ-UC-001\n")
    put(tmp_path, "bug-reports/BUG-2026-12-30-total.md", "# Bug\nPRJ-UC-001 shows a wrong total\n")
    u = states(tmp_path)
    assert u["states"]["chg"] == ["done", "closed:1"] and u["states"]["bug"] == ["current", "untriaged:1"]
    put(tmp_path, "reviews/REVIEW-2026-12-30-bug-total.md",
        "# Review\n\n## Bug triage\n- **Type:** Type 1\n- **Affected UC:** PRJ-UC-001\n- Source: BUG-2026-12-30-total\n")
    u = states(tmp_path)
    assert u["states"]["bug"] == ["done", "bugs:Type 1 x1"] and u["counts"] == {"chg": 1, "bug": 1}
    assert "reviews/REVIEW-2026-12-30-bug-total.md" not in u["artifacts"]["p92"]


def test_change_flows_are_rows_of_their_own(tmp_path):
    project(tmp_path)
    put(tmp_path, "change-impact/CI-2026-12-29.md",
        "# CI\n\n- **Status:** closed (2026-12-29)\n- **Closing reason:** M2 re-run and approved.\n\n## Trigger\n"
        "- **Changed artifact:** PRJ-RB-001 (design change)\n- **Change summary:** Split the controller.\n\n"
        "## Affected artifacts\n| ID | Type | File |\n|---|---|---|\n| PRJ-UC-001 | UC | \x60use-cases/PRJ-UC-001-order.md\x60 |\n")
    put(tmp_path, "milestone-reports/M2-2026-12-29.md", APPROVED.format(g="M2"))
    data = pr.build(str(tmp_path), content=False)
    f = {x["id"]: x for x in data["flows"]}["CI-2026-12-29"]
    assert f["kind"] == "design" and f["ucs"] == ["PRJ-UC-001"] and not f["open"]
    steps = {s[0]: s[1] for s in f["steps"]}
    assert steps == {"in": "done", "imp": "done", "m1": "skipped", "m2": "done", "m3": "skipped", "close": "done"}
    assert f["artifacts"]["m2"] == ["milestone-reports/M2-2026-12-29.md"]


def test_bugs_are_rows_with_steps_by_type(tmp_path):
    project(tmp_path)
    put(tmp_path, "bug-reports/BUG-2026-12-30-total.md", "# Wrong total\nPRJ-UC-001\n")
    put(tmp_path, "bug-reports/BUG-2026-12-30-label.md", "# Wrong label\nPRJ-UC-001\n")
    put(tmp_path, "reviews/REVIEW-2026-12-30-bug-label.md",
        "# R\n\n## Bug triage\n- **Type:** Type 2\n- **Affected UC:** PRJ-UC-001\n- Report: BUG-2026-12-30-label\n")
    put(tmp_path, "change-impact/CI-2026-12-31.md",
        "# CI\n\n- **Status:** open\n\n## Trigger\n- **Changed artifact:** PRJ-UC-001\n- Source: BUG-2026-12-30-label\n")
    rows = {x["id"]: x for x in pr.build(str(tmp_path), content=False)["flows"]}
    total, label = rows["BUG-2026-12-30-total"], rows["BUG-2026-12-30-label"]
    assert total["kind"] == "bug" and [s[1] for s in total["steps"]] == ["done", "current"]
    assert label["kind"] == "bug2" and label["steps"][2] == ["chg", "current", "linked:CI-2026-12-31"]
    assert "reviews/REVIEW-2026-12-30-bug-label.md" not in rows


def test_translations_are_listed_stamped_and_embedded(tmp_path, capsys):
    project(tmp_path)
    assert pr.main(["--root", str(tmp_path), "--translate-list", "vi"]) == 0
    listed = json.loads(capsys.readouterr().out)
    assert {"rel": "use-cases/PRJ-UC-001-order.md", "out": "translations/vi/use-cases/PRJ-UC-001-order.md",
            "chars": len("# PRJ-UC-001: Place Order\n\n## Metadata\n- **Release:** R1\n\nCites PRJ-REQ-001.\n")} in listed["missing"]
    put(tmp_path, "translations/vi/use-cases/PRJ-UC-001-order.md", "# PRJ-UC-001: Đặt hàng\n")
    assert pr.main(["--root", str(tmp_path), "--translate-stamp", "vi", "use-cases/PRJ-UC-001-order.md"]) == 0
    capsys.readouterr()
    text = (tmp_path / "translations/vi/use-cases/PRJ-UC-001-order.md").read_text(encoding="utf-8")
    assert text.startswith("<!-- translation-source: use-cases/PRJ-UC-001-order.md sha256=") and "Đặt hàng" in text
    data = pr.build(str(tmp_path))
    tr = data["trans"]["vi"]["use-cases/PRJ-UC-001-order.md"]
    assert "Đặt hàng" in tr["html"] and tr["stale"] is False
    listed = pr.translate_list(str(tmp_path), "vi", pr.report_rels(data))
    assert "use-cases/PRJ-UC-001-order.md" not in [i["rel"] for i in listed["missing"] + listed["stale"]]
    put(tmp_path, "use-cases/PRJ-UC-001-order.md", "# PRJ-UC-001: Place Order (changed)\n\n- **Release:** R1\n")
    assert pr.build(str(tmp_path))["trans"]["vi"]["use-cases/PRJ-UC-001-order.md"]["stale"] is True
    put(tmp_path, "test-matrix.md", "PRJ-UC-001\n")
    data = pr.build(str(tmp_path), content=False)
    assert "test-matrix.md" not in pr.report_rels(data) and "use-cases/PRJ-UC-001-order.md" in pr.report_rels(data)
    assert "use-cases/PRJ-UC-001-order.md" not in pr.report_rels(data, ["requirements"])


def test_markdown_subset():
    out = pr.markdown("# Title\n\nSome **bold** and \x60code\x60 <x>.\n\n- a\n- b\n\n| A | B |\n|---|---|\n| 1 | 2 |\n\n\x60\x60\x60\nraw <tag>\n\x60\x60\x60\n")
    assert "<h3>Title</h3>" in out and "<b>bold</b>" in out and "<code>code</code>" in out and "&lt;x&gt;" in out
    assert "<ul><li>a</li><li>b</li></ul>" in out and "<th>A</th>" in out and "<td>2</td>" in out
    assert "<pre>raw &lt;tag&gt;</pre>" in out


def test_main_writes_a_bilingual_page(tmp_path, capsys):
    project(tmp_path)
    out = tmp_path / "report.html"
    assert pr.main(["--root", str(tmp_path), "--out", str(out), "--lang", "vi", "--no-svg"]) == 0
    summary = json.loads(capsys.readouterr().out)
    assert summary["status"] == "ok" and summary["ucs"][0]["current"] == "req"
    page = out.read_text(encoding="utf-8")
    assert "Báo cáo tiến độ ICONIX" in page and "ICONIX progress report" in page and "'vi'" in page
    assert "</script>" not in page.split('id="data">', 1)[1].split("</script>", 1)[0]


def test_no_config_is_an_error(tmp_path, capsys):
    assert pr.main(["--root", str(tmp_path)]) == 2


def test_concurrent_touch_and_escalation(tmp_path):
    project(tmp_path)
    u = states(tmp_path)
    assert u["states"]["ct"][0] == "todo" and u["states"]["esc"][0] == "todo"
    put(tmp_path, "change-impact/CT-2026-12-28.md",
        "# CT\n\n## In-flight UCs\n\n- **PRJ-UC-001** (M2)\n- PRJ-UC-004 (M1)\n- **Out of the set:** PRJ-UC-002 (done)\n\n"
        "## Conflicts detected\n\n### CT-1 page [HIGH] [ACCEPTED — CT-ACCEPT-007]\nPRJ-UC-001 and PRJ-UC-004 share a page.\n"
        "### CT-2 other\nPRJ-UC-004 and PRJ-UC-005: CT-ACCEPT-008\n")
    u = states(tmp_path)
    assert u["states"]["ct"] == ["current", "ct_open:1; CT-ACCEPT-007"]
    assert u["artifacts"]["ct"] == ["change-impact/CT-2026-12-28.md"]
    assert states(tmp_path, "PRJ-UC-002")["states"]["ct"][0] == "todo"  # backlog, and only "out of the set"
    put(tmp_path, "milestone-reports/M1-2026-12-28.md", APPROVED.format(g="M1"))
    put(tmp_path, "milestone-reports/M2-2026-12-29.md", APPROVED.format(g="M2"))
    assert states(tmp_path)["states"]["ct"][0] == "done"
    put(tmp_path, "phase9-cycles/UC-001-cycle.md",
        "# Cycle\n\n## Iteration log\n\n| # | Verdict |\n|---|---|\n| 1 | BLOCK MERGE |\n\n## Exit\n- **Cap hit?** No\n")
    u = states(tmp_path)
    assert u["states"]["esc"] == ["current", "esc:block"] and u["artifacts"]["esc"] == ["phase9-cycles/UC-001-cycle.md"]
