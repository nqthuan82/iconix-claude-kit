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
