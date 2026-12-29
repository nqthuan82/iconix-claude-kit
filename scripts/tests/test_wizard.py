"""Tests for wizard.py — open, settle, submit, done, discard, show (issue 28)."""

import json
import subprocess

import wizard


def run(argv, capsys):
    try:
        code = wizard.main(argv)
    except SystemExit as exc:
        code = exc.code
    out = capsys.readouterr().out
    return code, (json.loads(out) if out.strip() else None)


def base(tmp_path):
    return ["--file", str(tmp_path / ".claude" / "iconix-wizard.md"), "--date", "2026-12-27"]


def test_show_without_file(tmp_path, capsys):
    code, out = run(base(tmp_path) + ["show"], capsys)
    assert code == 0 and out["status"] == "none"


def test_full_cycle(tmp_path, capsys):
    b = base(tmp_path)
    code, out = run(b + ["open", "--context", "M3 BS-UC-001", "--item", "Read timeout|1.5 s", "--item", "Backstop|"], capsys)
    assert code == 0 and out["status"] == "open" and out["date"] == "2026-12-27"
    assert out["items"][1]["value"] == wizard.NEEDS
    code, out = run(b + ["submit"], capsys)
    assert code == 1 and "not settled: 1, 2" in out["error"]
    code, out = run(b + ["settle", "2"], capsys)
    assert code == 1 and "no value" in out["error"]
    assert run(b + ["settle", "1"], capsys)[0] == 0
    code, out = run(b + ["settle", "2", "--value", "4 s"], capsys)
    assert code == 0 and out["items"][1] == {"n": 2, "settled": True, "summary": "Backstop", "value": "4 s"}
    code, out = run(b + ["submit"], capsys)
    assert code == 0 and out["status"] == "submitted"
    code, out = run(b + ["done"], capsys)
    assert code == 0 and out["status"] == "done"
    text = (tmp_path / ".claude" / "iconix-wizard.md").read_text(encoding="utf-8")
    text = "".join(l for l in text.splitlines(True) if not l.startswith(("Updated:", "Branch:")))
    assert text.startswith("Status: done 2026-12-27\nContext: M3 BS-UC-001\n1. [x] Read timeout → 1.5 s\n")


def test_settled_items_count_as_answered(tmp_path, capsys):
    b = base(tmp_path)
    code, out = run(b + ["open", "--item", "[Decision][business] Scope|R1", "--settled-item", "[Confirmation][technical] Name|x"], capsys)
    assert code == 0 and [it["settled"] for it in out["items"]] == [False, True]
    code, out = run(b + ["submit"], capsys)
    assert code == 1 and "not settled: 1" in out["error"]
    run(b + ["settle", "1"], capsys)
    assert run(b + ["submit"], capsys)[0] == 0


def test_open_refuses_while_open(tmp_path, capsys):
    b = base(tmp_path)
    run(b + ["open", "--item", "A|1"], capsys)
    code, out = run(b + ["open", "--item", "B|2"], capsys)
    assert code == 1 and "still open" in out["error"]
    code, out = run(b + ["open", "--replace", "--item", "B|2"], capsys)
    assert code == 0 and out["items"][0]["summary"] == "B"


def test_discard_and_settle_after_close(tmp_path, capsys):
    b = base(tmp_path)
    run(b + ["open", "--item", "A|1"], capsys)
    code, out = run(b + ["discard"], capsys)
    assert code == 0 and out["status"] == "discarded"
    code, out = run(b + ["settle", "1"], capsys)
    assert code == 1 and "not open" in out["error"]


def test_parse_keeps_extra_lines(tmp_path, capsys):
    path = tmp_path / "w.md"
    path.write_text("Status: open 2026-12-26\n1. [ ] A → 1\n(Previous wizard: done)\n", encoding="utf-8")
    code, out = run(["--file", str(path), "--date", "2026-12-27", "settle", "1"], capsys)
    assert code == 0
    assert path.read_text(encoding="utf-8").endswith("1. [x] A → 1\n(Previous wizard: done)\n")


def test_settle_all_and_lists(tmp_path, capsys):
    b = base(tmp_path)
    items = ["--item", "A|1", "--item", "B|2", "--item", "C|", "--item", "D|4", "--item", "E|5"]
    assert run(b + ["open", "--context", "x"] + items, capsys)[0] == 0
    code, out = run(b + ["settle", "all"], capsys)
    assert code == 0
    assert [it["settled"] for it in out["items"]] == [True, True, False, True, True]
    code, out = run(b + ["submit"], capsys)
    assert code == 1 and "3" in out["error"]
    code, out = run(b + ["settle", "3", "--value", "three"], capsys)
    assert code == 0 and run(b + ["submit"], capsys)[1]["status"] == "submitted"


def test_settle_list_needs_values(tmp_path, capsys):
    b = base(tmp_path)
    items = ["--item", "A|1", "--item", "B|2", "--item", "C|", "--item", "D|4"]
    run(b + ["open", "--context", "x"] + items, capsys)
    code, out = run(b + ["settle", "1-2,4"], capsys)
    assert code == 0 and [it["settled"] for it in out["items"]] == [True, True, False, True]
    code, out = run(b + ["settle", "2-3"], capsys)
    assert code == 1 and "3" in out["error"]
    assert run(b + ["settle", "1,2", "--value", "v"], capsys)[0] == 2
    assert run(b + ["settle", "9"], capsys)[0] == 2
    assert run(b + ["settle", "3-1"], capsys)[0] == 2


def git_repo(tmp_path, branch):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "symbolic-ref", "HEAD", "refs/heads/" + branch], check=True)


def test_branch_and_updated_recorded_and_checked(tmp_path, capsys):
    git_repo(tmp_path, "feature/UC-003-a")
    b = base(tmp_path)
    code, out = run(b + ["open", "--context", "x", "--item", "A|1", "--item", "B|2"], capsys)
    assert code == 0 and out["branch"] == "feature/UC-003-a" and out["updated"]
    assert out["branch_matches"] is True and out["minutes_since_update"] <= 1
    text = (tmp_path / ".claude" / "iconix-wizard.md").read_text(encoding="utf-8")
    assert "Branch: feature/UC-003-a" in text and "Updated: " in text
    subprocess.run(["git", "-C", str(tmp_path), "symbolic-ref", "HEAD", "refs/heads/feature/UC-005-b"], check=True)
    code, out = run(b + ["show"], capsys)
    assert code == 0 and out["branch_matches"] is False
    code, out = run(b + ["settle", "1"], capsys)
    assert code == 1 and "feature/UC-003-a" in out["error"]
    assert run(b + ["submit"], capsys)[0] == 1
    assert run(b + ["discard"], capsys)[0] == 0


def test_old_file_without_branch_still_works(tmp_path, capsys):
    path = tmp_path / ".claude" / "iconix-wizard.md"
    path.parent.mkdir(parents=True)
    path.write_text("Status: open 2026-12-27\nContext: x\n1. [ ] A → 1\n", encoding="utf-8")
    git_repo(tmp_path, "main")
    b = base(tmp_path)
    code, out = run(b + ["settle", "1"], capsys)
    assert code == 0 and out["items"][0]["settled"] and out["updated"]
