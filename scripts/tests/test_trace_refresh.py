"""Tests for trace_refresh.py — chain table, mechanical checks, TC status (issues 25, 37)."""

import json

import trace_refresh

REGISTRY = (
    "# ID Registry\n\n| ID | Slug | Path | Note |\n|---|---|---|---|\n"
    "| PRJ-REQ-001 | a | requirements/PRJ-REQ-001-a.md | |\n"
    "| PRJ-REQ-002 | b | requirements/PRJ-REQ-002-b.md | |\n"
    "| PRJ-UC-001 | a | use-cases/PRJ-UC-001-a.md | |\n"
    "| PRJ-UC-002 | b | use-cases/PRJ-UC-002-b.md | |\n"
    "| PRJ-UC-003 | c | (not drafted) | RESERVED |\n"
    "| PRJ-RB-001 | a | robustness/PRJ-RB-001-a.puml | |\n"
    "| PRJ-SD-001 | a | sequence/PRJ-SD-001-a.puml | |\n"
    "| PRJ-TC-001 | a | test-cases/PRJ-TC-001-a.md | |\n"
    "| PRJ-TC-002 | b | test-cases/PRJ-TC-002-b.md | |\n"
    "| PRJ-TC-003 | c | test-cases/PRJ-TC-003-c.md | |\n"
    "| PRJ-ADR-001 | a | adrs/PRJ-ADR-001-a.md | |\n"
    "| PRJ-ADR-002 | gone | adrs/PRJ-ADR-002-gone.md | |\n"
)

MATRIX = (
    "# Test Matrix\n\n"
    "| TC | Type | Test file(s) | Last run | Status |\n|---|---|---|---|---|\n"
    "| `PRJ-TC-001` | unit | `tests/a.test.ts` | - | pending (not implemented) |\n"
    "| `PRJ-TC-002` | unit | `tests/missing.test.ts` | 2026-12-27 | Pass |\n"
    "| `PRJ-TC-003` | system | - | - | not run |\n"
)


def put(root, rel, text):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def project(tmp_path):
    put(tmp_path, "iconix.config.yaml", "project:\n  prefix: \"PRJ\"\n")
    put(tmp_path, "ids.registry.md", REGISTRY)
    put(tmp_path, "requirements/PRJ-REQ-001-a.md", "# PRJ-REQ-001: A\n")
    put(tmp_path, "requirements/PRJ-REQ-002-b.md", "# PRJ-REQ-002: B\n")
    put(tmp_path, "use-cases/PRJ-UC-001-a.md",
        "# PRJ-UC-001: Search Books\n\n**Release:** R1\n\n## Traceability\n- **Requirements:** PRJ-REQ-001\n"
        "- **Robustness diagram:** PRJ-RB-001\n- **Sequence diagram:** PRJ-SD-001\n")
    put(tmp_path, "use-cases/PRJ-UC-002-b.md", "# PRJ-UC-002: View Cart\n\n**Release:** backlog\n\n## Traceability\n- none\n")
    put(tmp_path, "robustness/PRJ-RB-001-a.puml", "@startuml\n' PRJ-UC-001\nactor A\n@enduml\n")
    put(tmp_path, "sequence/PRJ-SD-001-a.puml", "@startuml\n' for PRJ-UC-001\nA -> B : x\n@enduml\n")
    for n, t in (("001-a", "unit"), ("002-b", "unit"), ("003-c", "system")):
        put(tmp_path, "test-cases/PRJ-TC-%s.md" % n,
            "# PRJ-TC-%s\n\n## Type\n%s\n\n## Traceability\n- **Use Case:** PRJ-UC-001 (course: basic)\n" % (n, t))
    put(tmp_path, "adrs/PRJ-ADR-001-a.md", "# PRJ-ADR-001\nAffected use cases: PRJ-UC-001\n")
    put(tmp_path, "test-matrix.md", MATRIX)
    put(tmp_path, "tests/a.test.ts", "// PRJ-TC-001\nit('x', () => {});\n")
    put(tmp_path, "tests/node_modules/x.js", "// PRJ-TC-002\n")
    return str(tmp_path / "iconix.config.yaml")


def run(argv, capsys, monkeypatch):
    monkeypatch.delenv("ICONIX_CONFIG_PATH", raising=False)
    try:
        code = trace_refresh.main(argv)
    except SystemExit as exc:
        code = exc.code
    out = capsys.readouterr().out
    return code, json.loads(out)


def test_chain_and_checks(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    code, out = run(["--config", cfg, "--date", "2026-12-27"], capsys, monkeypatch)
    assert code == 0 and out["status"] == "findings" and out["prefix"] == "PRJ"
    uc1 = out["uc_chain"][0]
    assert uc1["uc"] == "PRJ-UC-001" and uc1["title"] == "Search Books" and uc1["release"] == "R1"
    assert uc1["reqs"] == ["PRJ-REQ-001"] and uc1["rbs"] == ["PRJ-RB-001"] and uc1["sds"] == ["PRJ-SD-001"]
    assert len(uc1["tcs"]) == 3 and uc1["tc_types"] == {"system": 1, "unit": 2}
    assert uc1["adrs"] == ["PRJ-ADR-001"]
    c = out["checks"]
    assert c["req_without_uc"] == ["PRJ-REQ-002"]
    assert c["uc_without_req"] == ["PRJ-UC-002 (backlog)"]
    assert c["uc_without_rb"] == ["PRJ-UC-002 (backlog)"]
    assert c["registry_missing_file"] == ["PRJ-ADR-002 → adrs/PRJ-ADR-002-gone.md"]
    assert c["file_not_in_registry"] == []
    assert len(c["tc_status_stale"]) == 1 and c["tc_status_stale"][0].startswith("PRJ-TC-001")
    assert c["tc_claimed_no_code"] == ["PRJ-TC-002"]  # node_modules is skipped
    assert c["tc_missing_test_file"] == ["PRJ-TC-002 → tests/missing.test.ts"]


def test_course_keys():
    ck = trace_refresh.course_keys
    assert ck("PRJ-UC-001 (course: basic)") == ["basic"]
    assert ck("PRJ-UC-001 (course: basic / alt-C (C1) / alt-B (NFR load, burst model))") == ["basic", "alt-C", "alt-B"]
    assert ck("PRJ-UC-001 (courses: B2, C)") == ["alt-B", "alt-C"]
    assert ck("PRJ-UC-001") == ["?"]


def test_uc_size_and_page_checks(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    put(tmp_path, "iconix.config.yaml", "project:\n  prefix: \"PRJ\"\nuse_cases:\n  max_course_words: 20\n  split_signal_steps: 2\n  split_signal_alternates: 4\n")
    put(tmp_path, "use-cases/PRJ-UC-002-b.md",
        "# PRJ-UC-002: View Cart\n\n## Basic Course\n\n| User Action | System Response |\n|---|---|\n"
        "| 1. Customer clicks Cart. | 1. System shows the cart. |\n| 2. | 2. System totals it. |\n| 3. | 3. System shows the total. |\n\n"
        "## Alternate Course A: Empty\n\nA1. The cart is empty: System shows a note.\n\n## Traceability\n- PRJ-REQ-002\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    uc2 = [r for r in out["uc_chain"] if r["uc"] == "PRJ-UC-002"][0]
    assert uc2["size"]["basic_steps"] == 3 and uc2["size"]["alternates"] == 1 and uc2["size"]["words"] > 20
    assert out["checks"]["uc_over_one_page"][0].startswith("PRJ-UC-002:")
    assert out["checks"]["uc_split_signal"] == ["PRJ-UC-002: 3 basic steps, 1 alternate courses"]


def test_tc_courses_and_gate_runs(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    put(tmp_path, "milestone-reports/M2-2026-12-25.md",
        "# M2\n\n## Milestone\n- **Scope:** UCs: PRJ-UC-001. Not in scope: PRJ-UC-002\n\n## Recommendation\n\n**NOT READY**\n")
    put(tmp_path, "milestone-reports/M2-2026-12-25-r2.md",
        "# M2\n\n## Milestone\n- **Scope:** UCs: PRJ-UC-001, PRJ-UC-002\n- **Run kind:** fix\n\n## Recommendation\n\n**READY**\n")
    put(tmp_path, "milestone-reports/notes.md", "ignored")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    uc1, uc2 = out["uc_chain"][0], out["uc_chain"][1]
    assert out["max_runs"] == 3
    assert uc1["tc_courses"] == {"basic": 3}
    assert [(r["report"], r["verdict"]) for r in uc1["gate_runs"]] == [
        ("milestone-reports/M2-2026-12-25.md", "NOT READY"), ("milestone-reports/M2-2026-12-25-r2.md", "READY")]
    assert [r["report"] for r in uc2["gate_runs"]] == ["milestone-reports/M2-2026-12-25-r2.md"]
    assert [r["kind"] for r in uc1["gate_runs"]] == ["?", "fix"]


def test_gate_runs_scope_and_verdict_per_uc(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    put(tmp_path, "milestone-reports/M1-2026-12-29.md",
        "# M1\n\n## Milestone\n- **Scope:** UCs: PRJ-UC-001, PRJ-UC-002\n\n## Verdict per UC\n\n"
        "| UC | Verdict | Blockers |\n|---|---|---|\n| PRJ-UC-001 Search | **READY** | — |\n"
        "| PRJ-UC-002 Cart | NOT READY | B3 |\n\n## Recommendation\n\n**NOT READY**\n")
    put(tmp_path, "milestone-reports/M2-2026-12-29.md",
        "# M2\n\n## Milestone\n- **Scope:** PRJ-UC-002 only. PRJ-UC-001 has no RB yet, so it is out of scope "
        "(the M1 approval of PRJ-UC-001 is recorded elsewhere).\n\n## Recommendation\n\n**READY**\n")
    put(tmp_path, "milestone-reports/M2-2026-12-30.md",
        "# M2\n\n## Milestone\n- **Scope:** UCs: PRJ-UC-002 (shares a page with PRJ-UC-001)\n\n## Recommendation\n\n**READY**\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    uc1, uc2 = out["uc_chain"][0], out["uc_chain"][1]
    assert [(r["report"], r["verdict"]) for r in uc1["gate_runs"]] == [("milestone-reports/M1-2026-12-29.md", "READY")]
    assert [(r["report"], r["verdict"]) for r in uc2["gate_runs"]] == [
        ("milestone-reports/M1-2026-12-29.md", "NOT READY"), ("milestone-reports/M2-2026-12-29.md", "READY"),
        ("milestone-reports/M2-2026-12-30.md", "READY")]


def test_rule_examples(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    put(tmp_path, "docs/business-rules.md",
        "# Business Rules\n\n## Invariants\n"
        "- **BR-001** | Cart holds at most 10 copies. | Source: PO | DEFINED\n"
        "  - **BR-001.1** | add 1 to 9 copies → 10 copies | confirmed 2026-12-27\n"
        "  - **BR-001.2** (edge) | add 1 to 10 copies → refused | confirmed 2026-12-27\n"
        "- **BR-002** | One item per book. | Source: PO | DEFINED\n"
        "  - **BR-002.1** | add same book → quantity +1\n"
        "\n## Candidate missing rules\n- **BR-009** | maybe | AMBIGUOUS\n")
    put(tmp_path, "test-cases/PRJ-TC-009-ex.md",
        "# PRJ-TC-009\n\n## Type\nacceptance\n\n## Traceability\n- **Use Case:** PRJ-UC-001 (course: basic)\n- **Business rule examples:** BR-001.1, BR-001.2\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    c = out["checks"]
    assert c["br_without_examples"] == ["BR-002: 1 examples, no edge case"]
    assert c["example_unconfirmed"] == ["BR-002.1"]
    assert c["example_without_tc"] == ["BR-002.1"]


def test_rules_owned_per_uc(tmp_path, capsys, monkeypatch):
    """Issue 50: a rule named in a sentence with another UC belongs to that UC."""
    cfg = project(tmp_path)
    put(tmp_path, "docs/business-rules.md",
        "# Business Rules\n\n## Invariants\n"
        "- **BR-001** | Cart holds at most 10 copies. | Source: PO | DEFINED\n"
        "  - **BR-001.1** | 9 copies, add → 10 | confirmed 2026-12-27\n"
        "  - **BR-001.2** (edge) | 10 copies, add → refused | confirmed 2026-12-27\n"
        "- **BR-010** | Cart total = sum. | Source: PO | DEFINED\n"
        "  - **BR-010.1** | 2 x 12.50 → 25.00\n"
        "  - **BR-010.2** (edge) | empty cart → 0.00\n")
    put(tmp_path, "use-cases/PRJ-UC-001-a.md",
        "# PRJ-UC-001: Add\n\n## Basic Course\n| 1. | 1. System adds the book (BR-001). |\n\n"
        "## Business rules cross-reference\nBR-001. BR-010 (Cart Total) applies in PRJ-UC-002, which this UC invokes.\n\n"
        "## Traceability\n- PRJ-REQ-001\n")
    put(tmp_path, "use-cases/PRJ-UC-002-b.md",
        "# PRJ-UC-002: View\n\n## Basic Course\n| 1. | 1. System shows the total (BR-010). |\n\n## Traceability\n- PRJ-REQ-002\n")
    put(tmp_path, "test-cases/PRJ-TC-009-ex.md",
        "# PRJ-TC-009\n\n## Type\nacceptance\n\n## Traceability\n- **Use Case:** PRJ-UC-001 (course: basic)\n- **Business rule examples:** BR-001.1, BR-001.2\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    rows = {r["uc"]: r for r in out["uc_chain"]}
    assert rows["PRJ-UC-001"]["rules"] == ["BR-001"]
    assert rows["PRJ-UC-001"]["examples_without_tc"] == []
    assert rows["PRJ-UC-002"]["rules"] == ["BR-010"]
    assert rows["PRJ-UC-002"]["examples_without_tc"] == ["BR-010.1", "BR-010.2"]
    assert rows["PRJ-UC-002"]["examples_unconfirmed"] == ["BR-010.1", "BR-010.2"]
    assert out["checks"]["example_without_tc"] == ["BR-010.1", "BR-010.2"]


def test_tc_course_over_limit(tmp_path, capsys, monkeypatch):
    """Issue 52: more TCs on a course than max_tcs_per_course_step x its steps."""
    cfg = project(tmp_path)
    with open(cfg, "a", encoding="utf-8") as fh:
        fh.write("testing:\n  max_tcs_per_course_step: 2\n")
    put(tmp_path, "use-cases/PRJ-UC-001-a.md",
        "# PRJ-UC-001: Add\n\n## Basic Course\n| 1. | 1. a |\n| 2. | 2. b |\n\n"
        "## Alternate Course A: x\n| A1. At step 1, x | A1. y |\n\n## Traceability\n- PRJ-REQ-001\n")
    for n, course in [(11, "basic"), (12, "basic"), (13, "basic"), (14, "basic"), (15, "basic"),
                      (16, "alt-A"), (17, "alt-A"), (18, "alt-A")]:
        put(tmp_path, "test-cases/PRJ-TC-%03d-x.md" % n,
            "# PRJ-TC-%03d\n\n## Type\nunit\n\n## Traceability\n- **Use Case:** PRJ-UC-001 (course: %s)\n" % (n, course))
    code, out = run(["--config", cfg], capsys, monkeypatch)
    row = [r for r in out["uc_chain"] if r["uc"] == "PRJ-UC-001"][0]
    assert row["size"]["course_steps"] == {"basic": 2, "alt-A": 1}
    assert out["checks"]["tc_course_over_limit"] == [
        "PRJ-UC-001 alt-A: 3 TCs for 1 step(s) (max 2)",
        "PRJ-UC-001 basic: 8 TCs for 2 step(s) (max 4)"]  # 3 basic TCs come from project()


def test_tc_course_limit_keeps_tcs_before_m3(tmp_path, capsys, monkeypatch):
    """Issue 57: TCs dated on or before the UC's latest READY M3 raise the course's limit; it may not grow."""
    cfg = project(tmp_path)
    with open(cfg, "a", encoding="utf-8") as fh:
        fh.write("testing:\n  max_tcs_per_course_step: 1\n")
    put(tmp_path, "use-cases/PRJ-UC-001-a.md",
        "# PRJ-UC-001: Add\n\n## Basic Course\n| 1. | 1. a |\n\n## Traceability\n- PRJ-REQ-001\n")
    rows = "".join("| PRJ-TC-%03d | x | test-cases/PRJ-TC-%03d-x.md | created %s (Tester) |\n" % (n, n, d)
                   for n, d in ((1, "2026-12-20"), (2, "2026-12-20"), (3, "2026-12-25")))
    put(tmp_path, "ids.registry.md", REGISTRY.split("| PRJ-TC-001")[0] + rows + "| PRJ-ADR-001 | a | adrs/PRJ-ADR-001-a.md | |\n")
    put(tmp_path, "milestone-reports/M3-2026-12-25.md",
        "# M3\n\n## Milestone\n- **Scope:** UCs: PRJ-UC-001\n\n## Recommendation\n\n**READY**\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert not out["checks"]["tc_course_over_limit"]  # all 3 basic TCs are dated on or before the READY M3
    put(tmp_path, "test-cases/PRJ-TC-004-x.md",
        "# PRJ-TC-004\n\n## Type\nunit\n\n## Traceability\n- **Use Case:** PRJ-UC-001 (course: basic)\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert out["checks"]["tc_course_over_limit"] == [
        "PRJ-UC-001 basic: 4 TCs for 1 step(s) (max 3) (3 written before M3 of 2026-12-25)"]


def test_strict_exit(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    code, _ = run(["--config", cfg, "--strict"], capsys, monkeypatch)
    assert code == 1


def test_uc_filter(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    code, out = run(["--config", cfg, "--uc", "PRJ-UC-002"], capsys, monkeypatch)
    assert [r["uc"] for r in out["uc_chain"]] == ["PRJ-UC-002"]
    assert out["counts"]["req_without_uc"] == 1  # checks stay project-wide


def test_write_keeps_text_outside_block(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    put(tmp_path, "orphan-report.md", "# Orphan Report\n\n## Link defects\n\n| L1 | kept |\n")
    run(["--config", cfg, "--write", "--date", "2026-12-27"], capsys, monkeypatch)
    run(["--config", cfg, "--write", "--date", "2026-12-28"], capsys, monkeypatch)
    orphan = (tmp_path / "orphan-report.md").read_text(encoding="utf-8")
    assert orphan.count(trace_refresh.END) == 1
    assert "## Mechanical checks (generated 2026-12-28)" in orphan
    assert "| L1 | kept |" in orphan and orphan.startswith("# Orphan Report\n")
    matrix = (tmp_path / "traceability-matrix.md").read_text(encoding="utf-8")
    assert matrix.startswith("# Traceability Matrix\n") and "| PRJ-UC-001 | Search Books | R1 |" in matrix


def test_security_checks(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert all(out["counts"][k] == 0 for k in trace_refresh.SECURITY_CHECKS)  # pack off
    put(tmp_path, "iconix.config.yaml", 'project:\n  prefix: "PRJ"\nsecurity:\n  enabled: true\n  signoff_role: "Security Officer"\n')
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert out["checks"]["uc_security_unclassified"] == ["PRJ-UC-001"]  # backlog UC-002 skipped
    put(tmp_path, "use-cases/PRJ-UC-001-a.md",
        "# PRJ-UC-001: Login\n\n**Release:** R1\n- **Security relevant:** yes — adds authentication\n\n## Traceability\n- **Requirements:** PRJ-REQ-001\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert out["checks"]["threat_model_missing"] == ["PRJ-UC-001"]
    put(tmp_path, "threat-models/PRJ-UC-001-threats.md",
        "# PRJ-UC-001 Threat model\n\n- **Sign-off:** pending\n\n## Threats\n| ID | STRIDE | Threat | Control | Status |\n|---|---|---|---|---|\n"
        "| T1 | Spoofing | guess password | C1 | mitigated |\n| T2 | Denial of service | flood | | |\n| T3 | Repudiation | deny | | accepted by PO 2026-12-28: low value |\n\n"
        "## Controls\n| ID | Control | Where | Verified by TC |\n|---|---|---|---|\n| C1 | lockout | AuthService | PRJ-TC-003 |\n| C2 | audit | Log | |\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    c = out["checks"]
    assert c["threat_model_missing"] == [] and c["threat_without_control"] == ["PRJ-UC-001 T2"]
    assert c["security_signoff_missing"] == ["PRJ-UC-001"] and c["security_tc_missing"] == ["PRJ-UC-001 C2"]
    put(tmp_path, "test-cases/PRJ-TC-004-d.md", "# PRJ-TC-004\n\n## Type\nsecurity\n\n## Traceability\n- **Use Case:** PRJ-UC-001\n- **Security controls:** PRJ-UC-001 C2\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert out["checks"]["security_tc_missing"] == []


def test_provenance_and_policy(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    put(tmp_path, "iconix.config.yaml",
        'kit_version: "1.0.153"\nproject:\n  prefix: "PRJ"\npolicies:\n  sources:\n    - kind: mcp\n      server: "OCDS"\n'
        '      refs: ["DEL-DIR-007"]\n      use_for: [requirements, design]\n    - kind: file\n      path: p.md\n'
        'security:\n  enabled: false\n  policy_sources:\n    - kind: url\n      url: https://x\n')
    put(tmp_path, ".claude/agents/a.md", "---\nname: a\n---\n")
    put(tmp_path, "requirements/PRJ-REQ-001-a.md",
        "# PRJ-REQ-001: A\n\n## Traceability\n- **Policies:** DEL-DIR-007 Delivery v1.2 §3; OPS-DIR-006 Ops v1.3 §2\n"
        "- **Policy conflict:** DEL-DIR-007 §3 (owner: Delivery Lead) — ask wants X, policy says Y\n")
    put(tmp_path, "adrs/PRJ-ADR-001-a.md", "# PRJ-ADR-001\n- **Policies:** DEL-DIR-007 Delivery v1.2 §3\n- **Policy conflict:** <placeholder>\n")
    put(tmp_path, "requirements/PRJ-REQ-002-b.md", "# PRJ-REQ-002: B\n- **Policies:** none\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    p = out["provenance"]
    assert p["kit_version"] == "1.0.153" and p["agents"] == 1 and len(p["agents_fingerprint"]) == 12
    assert p["policy_sources"] == 2  # security.policy_sources is not a source place
    cites = {c["source"]: c["cited_by"] for c in out["policy"]["citations"]}
    assert cites["DEL-DIR-007 Delivery v1.2 §3"] == ["PRJ-ADR-001", "PRJ-REQ-001"]
    assert "OPS-DIR-006 Ops v1.3 §2" in cites and len(cites) == 2
    assert out["policy"]["conflicts"] == [{"artifact": "PRJ-REQ-001",
                                           "text": "DEL-DIR-007 §3 (owner: Delivery Lead) — ask wants X, policy says Y"}]


def test_data_migration_checks(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert all(out["counts"][k] == 0 for k in trace_refresh.DATA_CHECKS)  # pack off
    put(tmp_path, "iconix.config.yaml", 'project:\n  prefix: "PRJ"\ndata_migrations:\n  enabled: true\n  dir: "db/migrations"\n')
    put(tmp_path, "db/migrations/20261228_PRJ-UC-001_add_rating.sql", "ALTER TABLE x ADD y int;\n")
    put(tmp_path, "db/migrations/20261228_misc.sql", "--\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    c = out["checks"]
    assert c["migration_without_uc"] == ["db/migrations/20261228_misc.sql"]
    assert c["migration_without_tc"] == ["PRJ-UC-001"] and c["migration_without_adr"] == ["PRJ-UC-001"]
    put(tmp_path, "adrs/PRJ-ADR-001-a.md", "# PRJ-ADR-001\nAffected use cases: PRJ-UC-001\n\n## Data evolution\n- add column\n")
    put(tmp_path, "test-cases/PRJ-TC-003-c.md", "# PRJ-TC-003\n\n## Type\nmigration\n\n## Traceability\n- **Use Case:** PRJ-UC-001 (course: basic)\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert out["checks"]["migration_without_tc"] == [] and out["checks"]["migration_without_adr"] == []


def test_data_migration_dir_globs_traceignore_and_ef_names(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    put(tmp_path, "iconix.config.yaml", 'project:\n  prefix: "PRJ"\ndata_migrations:\n  enabled: true\n'
        '  dir: "src/Backend/*/Infrastructure/Migrations, db/extra"\n')
    m = "src/Backend/Backend.Cart/Infrastructure/Migrations/"
    put(tmp_path, m + "20261229_PRJ_UC_001_AddCategory.cs", "//\n")          # EF identifier name
    put(tmp_path, m + "20261229_PRJ_UC_001_AddCategory.Designer.cs", "//\n")  # tool-generated, ignored
    put(tmp_path, m + "CartDbContextModelSnapshot.cs", "//\n")               # tool-generated, ignored
    put(tmp_path, m + "20261227_CartInitial.cs", "//\n")                     # before the pack, ignored by name
    put(tmp_path, "src/Backend/Backend.Cart/Domain/Cart.cs", "//\n")          # not a migration folder
    put(tmp_path, "db/extra/20261229_misc.sql", "--\n")
    put(tmp_path, ".traceignore", "# generated\nsrc/**/Migrations/*.Designer.cs\nsrc/**/Migrations/*ModelSnapshot.cs\n"
        "src/Backend/Backend.Cart/Infrastructure/Migrations/20261227_CartInitial.cs\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    c = out["checks"]
    assert c["migration_without_uc"] == ["db/extra/20261229_misc.sql"], c
    assert c["migration_without_tc"] == ["PRJ-UC-001"]


def test_operations_checks(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert all(out["counts"][k] == 0 for k in trace_refresh.OPS_CHECKS)  # pack off
    put(tmp_path, "iconix.config.yaml", 'project:\n  prefix: "PRJ"\narchitecture:\n  containers:\n'
        '    - name: "WebAPI"   # api\n      stack: x\n    - name: Frontend\noperations:\n  enabled: true\n')
    put(tmp_path, "nfr-annotations/PRJ-UC-001-nfr.md",
        "# NFR\n\n## Applied NFRs\n\n| NFR ID | Category |\n|---|---|\n| `PRJ-NFR-001` | Perf |\n| `PRJ-NFR-002` | Avail |\n\n"
        "## Operational signals\n\n| NFR ID | Signal |\n|---|---|\n| `PRJ-NFR-001` | http.server.request.duration |\n")
    put(tmp_path, "docs/ops/runbook-WebAPI.md", "# Runbook\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert out["checks"]["nfr_without_signal"] == ["PRJ-UC-001 PRJ-NFR-002"]
    assert out["checks"]["container_without_runbook"] == ["Frontend"]
    assert out["checks"]["uc_without_observability_tc"] == ["PRJ-UC-001"]  # unit/system TCs, none observability


def test_pack_checks(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert all(out["counts"][k] == 0 for k in trace_refresh.PACK_CHECKS)  # packs off
    put(tmp_path, "iconix.config.yaml", 'project:\n  prefix: "PRJ"\nux:\n  enabled: true\nrisk:\n  enabled: true\n'
        'tracker:\n  kind: azure-devops\n')
    put(tmp_path, "robustness/PRJ-RB-001-a.puml", '@startuml\n\' PRJ-UC-001\nboundary "Search Page" as S\n'
        'boundary "Catalog API" as A <<api>>\nboundary "Cart Page\\nViews/Cart.cshtml" as C\n@enduml\n')
    put(tmp_path, "ui-sketches/PRJ-UC-001-search-page.puml", "@startuml\nsalt\n{\n [OK]\n}\n@enduml\n")
    put(tmp_path, "ui-sketches/PRJ-UC-009-ghost.puml", "@startuml\nsalt\n{\n [OK]\n}\n@enduml\n")
    put(tmp_path, "requirements/PRJ-REQ-001-a.md", "# PRJ-REQ-001: A\n\n- **Tracker:** none\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    c = out["checks"]
    assert c["boundary_without_sketch"] == ["PRJ-UC-001 Cart Page"]
    assert c["sketch_without_uc"] == ["ui-sketches/PRJ-UC-009-ghost.puml"]
    assert c["uc_without_risk"] == ["PRJ-UC-001"]  # PRJ-UC-002 is backlog
    assert c["req_without_tracker"] == ["PRJ-REQ-001"]
    put(tmp_path, "use-cases/PRJ-UC-001-a.md", "# PRJ-UC-001: Search Books\n\n**Release:** R1\n- **Risk:** critical\n\n"
        "## Traceability\n- **Requirements:** PRJ-REQ-001\n- **Robustness diagram:** PRJ-RB-001\n")
    put(tmp_path, "requirements/PRJ-REQ-001-a.md", "# PRJ-REQ-001: A\n\n- **Tracker:** AB#1234\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert out["checks"]["uc_without_risk"] == [] and out["checks"]["req_without_tracker"] == []


def test_runbook_check_is_advice(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    put(tmp_path, "iconix.config.yaml", 'project:\n  prefix: "PRJ"\narchitecture:\n  containers:\n    - name: Api\n'
        'operations:\n  enabled: true\n')
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert out["checks"]["container_without_runbook"] == ["Api"]
    without = dict(out["counts"], container_without_runbook=0)
    code2, out2 = run(["--config", cfg, "--strict"], capsys, monkeypatch)
    # the runbook check alone never makes a gate fail: strict status follows the other checks
    assert (out2["status"] == "findings") == any(v for k, v in without.items() if k not in trace_refresh.SIGNALS and v)


def test_e2e_evidence(tmp_path, capsys, monkeypatch):
    import subprocess
    cfg = project(tmp_path)
    git = lambda *a: subprocess.run(("git", "-C", str(tmp_path)) + a, check=True, capture_output=True,
                                    stdin=subprocess.DEVNULL)
    cycle = ("# Cycle\n\n## E2E evidence\n\n| Date | Commit | Engine / images | Runner | Passed / failed / skipped | Failing TCs |\n"
             "|---|---|---|---|---|---|\n{rows}\n## Exit\n- **Implementation merge commit:** {merge}\n")
    put(tmp_path, "phase9-cycles/UC-001-cycle.md", cycle.format(rows="", merge=""))
    put(tmp_path, "phase9-cycles/UC-002-cycle.md", cycle.format(rows="", merge="\x60abc1234\x60"))
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert out["checks"]["e2e_evidence_missing"] == []  # off by config
    put(tmp_path, "iconix.config.yaml", 'project:\n  prefix: "PRJ"\ntesting:\n  e2e:\n    enabled: true  # on\n    on_fail: block\n')
    git("init", "-q")
    git("-c", "user.email=t@t", "-c", "user.name=t", "add", "-A")
    git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "c1")
    sha = subprocess.run(("git", "-C", str(tmp_path), "rev-parse", "--short", "HEAD"), capture_output=True,
                         text=True, stdin=subprocess.DEVNULL).stdout.strip()
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert out["checks"]["e2e_evidence_missing"] == ["PRJ-UC-001: no passing E2E run",
                                                     "PRJ-UC-002: no passing E2E run (merged before E2E: backfill)"]
    assert out["status"] == "findings"
    put(tmp_path, "phase9-cycles/UC-001-cycle.md",
        cycle.format(rows="| 2026-12-31 | %s | podman | Playwright | 12 / 0 / 1 | |" % sha, merge=""))
    code, out = run(["--config", cfg, "--uc", "PRJ-UC-001"], capsys, monkeypatch)
    assert out["checks"]["e2e_evidence_missing"] == []  # only the cycle log (.md) changed since
    scoped = cycle.replace("| Commit | Engine", "| Commit | Scope (UC / all) | Engine").replace("|---|---|---|---|---|---|", "|---|---|---|---|---|---|---|")
    put(tmp_path, "phase9-cycles/UC-001-cycle.md",
        scoped.format(rows="| 2026-12-31 | %s | all | podman | Playwright | 12 / 0 / 1 | |" % sha, merge=""))
    code, out = run(["--config", cfg, "--uc", "PRJ-UC-001"], capsys, monkeypatch)
    assert out["checks"]["e2e_evidence_missing"] == []  # the Scope column (v1.0.202) moves the counts
    put(tmp_path, "phase9-cycles/UC-001-cycle.md",
        scoped.format(rows="| 2026-12-31 | %s | all | podman | Playwright | 11 / 1 / 1 | TC-009 |" % sha, merge=""))
    code, out = run(["--config", cfg, "--uc", "PRJ-UC-001"], capsys, monkeypatch)
    assert out["checks"]["e2e_evidence_missing"] == ["PRJ-UC-001: no passing E2E run"]
    put(tmp_path, "phase9-cycles/UC-001-cycle.md",
        cycle.format(rows="| 2026-12-31 | %s | podman | Playwright | 12 / 0 / 1 | |" % sha, merge=""))
    put(tmp_path, "src/app.py", "x = 1\n")
    assert out["checks"]["cycle_log_uncommitted"] == []  # UC-001 is in work: its log may be uncommitted
    put(tmp_path, "phase9-cycles/UC-002-cycle.md", cycle.format(rows="", merge="\x60abc1234\x60 (2026-12-31)"))
    code, out = run(["--config", cfg, "--uc", "PRJ-UC-001"], capsys, monkeypatch)
    assert out["checks"]["cycle_log_uncommitted"] == ["phase9-cycles/UC-002-cycle.md: not committed (M)"]
    git("add", "-A")  # staged, not committed: still code that the E2E run did not see
    code, out = run(["--config", cfg, "--uc", "PRJ-UC-001"], capsys, monkeypatch)
    assert out["checks"]["e2e_evidence_missing"] == [
        "PRJ-UC-001: code changed since the E2E run on %s (1 files, e.g. src/app.py)" % sha]
    # UC-002 reopened by a change flow: cycle 2 is in work until its own merge commit is in ## Exit
    reopened = cycle.format(rows="| 2026-12-31 | %s | podman | Playwright | 12 / 0 / 1 | |" % sha,
                            merge="`abc1234` (2026-12-31)").replace("## E2E evidence", "## Cycle 2 - CI-001\n\n## E2E evidence")
    put(tmp_path, "phase9-cycles/UC-002-cycle.md", reopened)
    code, out = run(["--config", cfg, "--uc", "PRJ-UC-002"], capsys, monkeypatch)
    assert out["checks"]["cycle_log_uncommitted"] == []  # cycle 2 in work: its log may be uncommitted
    assert out["checks"]["e2e_evidence_missing"] == [
        "PRJ-UC-002: code changed since the E2E run on %s (1 files, e.g. src/app.py)" % sha]  # the run is compared again
    put(tmp_path, "phase9-cycles/UC-002-cycle.md", reopened + "- **Cycle 2 merge commit:** `def5678` (2027-01-02)\n")
    code, out = run(["--config", cfg, "--uc", "PRJ-UC-002"], capsys, monkeypatch)
    assert out["checks"]["cycle_log_uncommitted"] == ["phase9-cycles/UC-002-cycle.md: not committed (MM)"]  # staged above, edited since
    assert out["checks"]["e2e_evidence_missing"] == []  # merged again: a passing run is enough


def test_package_rules(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    put(tmp_path, "class-model/class-model.puml", "@startuml\n"
        'package "WebAPI - PRJ-UC-001" {\n  class Endpoint {\n    + Map(r : Result) : string\n  }\n}\n'
        'package "Core.Application" {\n  class Service {\n    + Load(id : int) : Result   \' returns Details\n  }\n'
        '  class Result {\n    + Details : Details\n  }\n}\n'
        'package "Core.Domain" {\n  class "Entity" as DomEntity {\n    + Copy() : Entity\n  }\n  class Details {\n    + Title : string\n  }\n}\n'
        "Service ..> DomEntity : reads\n@enduml\n")
    put(tmp_path, "sequence/PRJ-SD-001-order.puml", "@startuml\n' PRJ-UC-001\n"
        'boundary "Endpoint\\n(WebAPI)" as E\ncontrol "Service" as S\nE -> S : Load(id)\nS --> E : Result(Found)\n@enduml\n')
    put(tmp_path, "docs/architecture/package-map.md", "# Package map\n\n## Package list\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert out["checks"]["package_rules_missing"] and out["checks"]["package_rule_violation"] == []
    rules = ("## Dependency rules (checked)\n\n| From | May use | Must not use | Exceptions (exact classes) |\n"
             "|---|---|---|---|\n| \x60WebAPI\x60 | | \x60Core.Domain\x60 | {exc} |\n| \x60Core.Domain\x60 | | \x60*\x60 | |\n")
    put(tmp_path, "docs/architecture/package-map.md", "# Package map\n\n" + rules.format(exc=""))
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert out["checks"]["package_rule_violation"] == [
        "Endpoint (WebAPI) uses Details (Core.Domain): Core.Domain; PRJ-UC-001"]  # through Result.Details
    assert out["checks"]["package_rules_missing"] == []
    put(tmp_path, "docs/architecture/package-map.md", "# Package map\n\n" + rules.format(exc="\x60Core.Domain.Details\x60"))
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert out["checks"]["package_rule_violation"] == []


def test_tc_doc_stale_and_cycle_conditions(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    put(tmp_path, "test-cases/PRJ-TC-001-a.md",
        "# PRJ-TC-001\n\n## Type\nunit\n\n## Traceability\n- **Use Case:** PRJ-UC-001 (course: basic)\n\n"
        "**Status** (pre-M3): no code and no test exists yet.\n- Planned file: `tests/a.test.ts`\n")
    put(tmp_path, "test-cases/PRJ-TC-003-c.md",
        "# PRJ-TC-003\n\n## Type\nsystem\n\n## Traceability\n- **Use Case:** PRJ-UC-001\n\nPlanned file: `tests/c.test.ts`\n")
    put(tmp_path, "phase9-cycles/UC-001-cycle.md",
        "# Phase 9 Cycle Log — UC-001\n\n## Gate conditions\n\n| ID | Condition | Owner | Report | Date |\n|---|---|---|---|---|\n"
        "| M3-C2 | <condition text> | Developer | done: `<file>` / handed back: <reason> | YYYY-MM-DD |\n"
        "| M3-C1 | shell first | Developer | | |\n"
        "| M3-R-1 | route | Developer + Tester | **Tester part done.** read the route | 2026-12-30 |\n"
        "| M3-C7 | thresholds | Architect + user | Architect: handed back to the release gate; user: decided | 2026-12-30 |\n"
        "| M3-N-2 | link | Product Owner | carried | |\n"
        "| M3-C6 | migration | Developer | done: `src/m.cs` | 2026-12-30 |\n\n## Iteration log\n\n| # | Date |\n|---|---|\n| 1 | x |\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    c = out["checks"]
    # TC-001 is cited by code and still states a plan; TC-003 states a plan but has no code yet
    assert c["tc_doc_stale"] == ["PRJ-TC-001: cited in tests/a.test.ts"]
    assert c["cycle_condition_open"] == ["UC-001 M3-C1: no report from Developer",
                                         "UC-001 M3-R-1: no report from Developer"]


def test_sd_operations(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    put(tmp_path, "class-model/class-model.puml", "@startuml\n"
        'package "App" {\n  interface Store {\n    + Save(x : Item) : void\n  }\n'
        '  class SqlStore implements Store {\n    + Price : decimal\n    + Run<T>(work : Func<T>) : T\n  }\n'
        '  class Book {\n    + Create(id : int) : Book\n  }\n  class "Book" as CatBook {\n    + Create(id : int, t : string) : Book\n  }\n}\n'
        "@enduml\n")
    sd = ("@startuml\n' PRJ-UC-001\ncontrol \"SqlStore\" as S\nentity \"Book\" as B\nactor User as U\n"
          "U -> S : click Save\nS -> S : Save(item)\nS -> S : Run(work)\nS -> S : Price (read)\nS -> B : Create(1)\n"
          "S --> U : Load(done)\nS -> S : Load(id)\n@enduml\n")
    put(tmp_path, "sequence/PRJ-SD-001-order.puml", sd)
    code, out = run(["--config", cfg, "--uc", "PRJ-UC-009"], capsys, monkeypatch)  # not filtered by --uc
    assert out["checks"]["sd_operation_missing"] == [
        "sequence/PRJ-SD-001-order.puml:12 SqlStore.Load: not in the class model (SD of PRJ-UC-001)"]
    put(tmp_path, "sequence/PRJ-SD-001-order.puml", sd.replace("S -> S : Load(id)\n", ""))
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert out["checks"]["sd_operation_missing"] == []  # parent operation, generic, property, shared name
    model = (tmp_path / "class-model/class-model.puml").read_text(encoding="utf-8")
    put(tmp_path, "class-model/class-model.puml", model.replace("+ Save(x : Item) : void", "+ Store(x : Item) : void"))
    code, out = run(["--config", cfg, "--strict"], capsys, monkeypatch)
    assert code == 1 and out["checks"]["sd_operation_missing"] == [
        "sequence/PRJ-SD-001-order.puml:7 SqlStore.Save: not in the class model (SD of PRJ-UC-001)"]


def test_rb_connections(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    rb = ("@startuml\n' PRJ-UC-001 robustness\nactor \"User\" as U\nboundary \"Order Page\" as Page\n"
          "rectangle \"Receipt\" as Rcpt <<boundary>>\ncontrol \"Place Order\" as Place\nentity Order\n"
          "usecase \"Pay (Billing)\" as PayUC\n"
          "U --> Page : 1: click Place\nPage --> Place\nPlace --> Order\nPlace --> PayUC\nRcpt <-- Place\n"
          "' Page --> Order (a comment is not a link)\n@enduml\n")
    put(tmp_path, "robustness/PRJ-RB-001-order.puml", rb)
    code, out = run(["--config", cfg, "--uc", "PRJ-UC-009"], capsys, monkeypatch)  # not filtered by --uc
    assert out["checks"]["rb_connection_violation"] == []
    put(tmp_path, "robustness/PRJ-RB-001-order.puml", rb.replace(
        "@enduml", "Order <-- Page\nU -> Place\nPage .> Rcpt\nOrder -- Order\n@enduml"))
    code, out = run(["--config", cfg, "--strict"], capsys, monkeypatch)
    assert code == 1 and out["checks"]["rb_connection_violation"] == [
        "robustness/PRJ-RB-001-order.puml:%d %s: needs a controller between (RB of PRJ-UC-001)" % (n, pair)
        for n, pair in ((15, "Order (entity) - Page (boundary)"), (16, "U (actor) - Place (control)"),
                        (17, "Page (boundary) - Rcpt (boundary)"), (18, "Order (entity) - Order (entity)"))]


def test_class_name_duplicate(tmp_path, capsys, monkeypatch):
    cfg = project(tmp_path)
    model = ("@startuml\npackage Shop.Catalogue {\n  class \"Book\" as CatBook {\n    +Title : string\n  }\n}\n"
             "package Shop.Cart {\n  class Book {\n    +Create() : Book\n  }\n  class CartItem\n}\n"
             "package Shop.Web {\n  class CartItem\n}\nclass CartItem\n@enduml\n")
    put(tmp_path, "class-model/class-model.puml", model.replace("class CartItem\n}\n@", "}\n@"))
    sd = "@startuml\n' PRJ-UC-002 sequence\nparticipant \"Book\" as B\nparticipant CartItem\nCartItem -> B : Create()\n@enduml\n"
    put(tmp_path, "sequence/PRJ-SD-001-a.puml", sd)
    code, out = run(["--config", cfg, "--uc", "PRJ-UC-009"], capsys, monkeypatch)  # not filtered by --uc
    assert out["checks"]["class_name_duplicate"] == [
        "Book: 2 classes, in Shop.Cart (Book), Shop.Catalogue (CatBook); SDs of PRJ-UC-002",
        "CartItem: 2 classes, in Shop.Cart (CartItem), Shop.Web (CartItem); SDs of PRJ-UC-002"]
    put(tmp_path, "class-model/class-model.puml", model.replace('"Book" as CatBook', '"CatalogueBook" as CatBook')
        .replace("package Shop.Web {\n  class CartItem\n}\n", ""))
    code, out = run(["--config", cfg], capsys, monkeypatch)  # a class also drawn outside any package is one class
    assert out["checks"]["class_name_duplicate"] == []


def test_multi_repo_code(tmp_path, capsys, monkeypatch):
    """TC citations and test-matrix files in a container's own repository (path:) count (multi-repo trial)."""
    cfg = project(tmp_path / "meta")
    put(tmp_path, "meta/iconix.config.yaml", "project:\n  prefix: \"PRJ\"\narchitecture:\n  containers:\n"
        "    - name: \"Api\"   # the service\n      path: \"../svc\"\n      src_dir: \"src/Api\"\n      test_dir: \"tests\"\n"
        "      stack:\n        language: \"typescript\"\n    - name: \"Db\"\n")
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert out["checks"]["tc_claimed_no_code"] == ["PRJ-TC-002"]
    assert out["checks"]["tc_missing_test_file"] == ["PRJ-TC-002 → tests/missing.test.ts"]
    put(tmp_path, "svc/tests/missing.test.ts", "// PRJ-TC-002\nit('y', () => {});\n")
    put(tmp_path, "svc/src/Api/node_modules/z.js", "// PRJ-TC-003\n")
    put(tmp_path, "svc/src/Other/w.ts", "// PRJ-TC-003\n")  # not the container's src_dir
    code, out = run(["--config", cfg], capsys, monkeypatch)
    assert out["checks"]["tc_claimed_no_code"] == [] and out["checks"]["tc_missing_test_file"] == []
    assert not any("PRJ-TC-003" in s for s in out["checks"]["tc_status_stale"])
