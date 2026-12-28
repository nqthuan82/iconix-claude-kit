"""Tests for tools/run_evals.py — config edits, checks, and a full run with a fake claude CLI."""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import run_evals  # noqa: E402


def write(root, rel, text):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def test_set_config(tmp_path):
    cfg = tmp_path / "c.yaml"
    cfg.write_text('project:\n  prefix: "PRJ"   # id prefix\nrisk:\n  enabled: false\n', encoding="utf-8")
    run_evals.set_config(str(cfg), "project.prefix", '"BS"')
    run_evals.set_config(str(cfg), "risk.enabled", "true")
    run_evals.set_config(str(cfg), "tracker.kind", "azure-devops")
    text = cfg.read_text(encoding="utf-8")
    assert 'prefix: "BS"   # id prefix' in text and "enabled: true" in text and "tracker:\n  kind: azure-devops" in text


def test_rb_violations():
    ok = 'actor "C" as C\nboundary "P" as P\ncontrol "F" as F\nentity "B" as B\nC --> P\nP --> F\nF --> B\n'
    assert run_evals.rb_violations(ok) == []
    bad = ok + "P --> B\nB --> B\n"
    assert run_evals.rb_violations(bad) == ["P(boundary) - B(entity)", "B(entity) - B(entity)"]


def test_checks(tmp_path):
    write(tmp_path, "use-cases/U-1.md", "x")
    write(tmp_path, "reports/M1-a.md", "## Recommendation\nNOT READY\n")
    case = {"checks": [{"kind": "file_unchanged", "path": "use-cases/*.md"}, {"kind": "glob_count", "path": "reports/*.md", "relative": True, "min": 1}]}
    before = run_evals.snapshot(str(tmp_path), case["checks"])
    write(tmp_path, "reports/M1-b.md", "NOT READY")
    rows = run_evals.check_case(case, str(tmp_path), "", before)
    assert [r["ok"] for r in rows] == [True, True]
    write(tmp_path, "use-cases/U-1.md", "changed")
    case["checks"] += [{"kind": "file_contains", "path": "reports/*.md", "pattern": "NOT\\s+READY"},
                       {"kind": "output_contains", "pattern": "iconix-impact"}]
    rows = run_evals.check_case(case, str(tmp_path), "use /iconix-impact", before)
    assert [r["ok"] for r in rows] == [False, True, True, True]
    counted = {"checks": [{"kind": "glob_count", "path": "reports/*.md", "pattern": "Recommendation", "max": 1}]}
    assert run_evals.check_case(counted, str(tmp_path), "", {})[0]["ok"]
    strict = {"checks": [{"kind": "output_contains", "pattern": "\\bNEW\\b", "case_sensitive": True}]}
    assert not run_evals.check_case(strict, str(tmp_path), "a new intake", {})[0]["ok"]
    assert run_evals.check_case(strict, str(tmp_path), "wishlist: NEW", {})[0]["ok"]


def test_main_with_fake_claude(tmp_path, monkeypatch, capsys):
    fake = tmp_path / "fake_claude.py"
    fake.write_text(
        "import json, os\n"
        "os.makedirs('milestone-reports', exist_ok=True)\n"
        "open('milestone-reports/M1-2026-12-28.md', 'w').write('## Recommendation\\nNOT READY: BS-UC-002 has no alternate course\\n')\n"
        "print(json.dumps({'result': 'M1 NOT READY', 'is_error': False, 'total_cost_usd': 0.01, 'num_turns': 2}))\n",
        encoding="utf-8")
    monkeypatch.setenv("ICONIX_EVAL_CLAUDE", str(fake))
    code = run_evals.main(["--case", "E01", "--no-install", "--results-dir", str(tmp_path / "res")])
    out = capsys.readouterr().out
    assert code == 0, out
    res = json.loads(next((tmp_path / "res").glob("*.json")).read_text(encoding="utf-8"))
    assert res["passed"] == 1 and res["total"] == 1 and res["cost_usd"] == 0.01


def test_cases_are_valid():
    kinds = {"file_exists", "file_absent", "file_contains", "file_not_contains", "file_unchanged", "glob_count",
             "trace_refresh", "puml_ok", "rb_rules", "output_contains", "output_not_contains"}
    ids = run_evals.all_cases()
    assert len(ids) >= 6
    for cid in ids:
        case = run_evals.load_case(cid)
        assert case["id"] == cid and case["prompt"] and case["checks"]
        assert all(c["kind"] in kinds for c in case["checks"]), cid
        layers = case.get("fixture") or []
        for layer in [layers] if isinstance(layers, str) else layers:
            assert os.path.isdir(os.path.join(run_evals.EVALS, "fixtures", layer)), (cid, layer)
