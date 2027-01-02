"""Tests for settings_merge.py — recommended permissions, additive merge (backlog F2)."""

import json

import pytest

import settings_merge


def run(argv, capsys):
    code = settings_merge.main(argv)
    return code, json.loads(capsys.readouterr().out)


def test_creates_settings_with_language_rules(tmp_path, capsys):
    s = tmp_path / ".claude" / "settings.json"
    code, out = run(["--settings", str(s), "--language", "csharp"], capsys)
    data = json.loads(s.read_text(encoding="utf-8"))
    assert code == 0 and out["created"] is True
    assert data["$schema"].endswith("claude-code-settings.json")
    assert "Bash(python3 .claude/scripts/*)" in data["permissions"]["allow"]
    assert "Bash(dotnet test *)" in data["permissions"]["allow"]
    assert "Read(./.env)" in data["permissions"]["deny"]


def test_merge_is_additive_and_idempotent(tmp_path, capsys):
    s = tmp_path / "settings.json"
    s.write_text(json.dumps({"env": {"X": "1"}, "permissions": {"allow": ["Bash(make *)"], "deny": ["Read(./.env)"]},
                             "hooks": {}}), encoding="utf-8")
    code, out = run(["--settings", str(s), "--language", "go"], capsys)
    data = json.loads(s.read_text(encoding="utf-8"))
    assert data["env"] == {"X": "1"} and list(data["hooks"]) == ["PreToolUse"]
    assert data["permissions"]["allow"][0] == "Bash(make *)" and "Bash(go test *)" in data["permissions"]["allow"]
    assert data["permissions"]["deny"].count("Read(./.env)") == 1 and "Read(./.env)" not in out["added_deny"]
    before = s.read_text(encoding="utf-8")
    code, out = run(["--settings", str(s), "--language", "go"], capsys)
    assert out["added_allow"] == [] and out["added_deny"] == [] and s.read_text(encoding="utf-8") == before


def test_language_from_config_and_dry_run(tmp_path, capsys, monkeypatch):
    monkeypatch.delenv("ICONIX_CONFIG_PATH", raising=False)
    cfg = tmp_path / "iconix.config.yaml"
    cfg.write_text('stack:\n  language: "python"   # x\n', encoding="utf-8")
    s = tmp_path / "settings.json"
    code, out = run(["--settings", str(s), "--config", str(cfg), "--dry-run"], capsys)
    assert out["language"] == "python" and "Bash(pytest *)" in out["added_allow"] and not s.exists()


def test_invalid_json_left_untouched(tmp_path, capsys):
    s = tmp_path / "settings.json"
    s.write_text("{ not json", encoding="utf-8")
    with pytest.raises(SystemExit) as exc:
        settings_merge.main(["--settings", str(s), "--language", "go"])
    assert exc.value.code == 2 and s.read_text(encoding="utf-8") == "{ not json"


def test_hook_added_once_and_disabled_by_config(tmp_path, capsys):
    s = tmp_path / "settings.json"
    code, out = run(["--settings", str(s), "--language", "go"], capsys)
    data = json.loads(s.read_text(encoding="utf-8"))
    assert out["added_hook"] is True and "gate_guard.py" in data["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
    code, out = run(["--settings", str(s), "--language", "go"], capsys)
    assert out["added_hook"] is False and len(json.loads(s.read_text(encoding="utf-8"))["hooks"]["PreToolUse"]) == 1
    cfg = tmp_path / "iconix.config.yaml"
    cfg.write_text("hooks:\n  enabled: false\n", encoding="utf-8")
    s2 = tmp_path / "s2.json"
    code, out = run(["--settings", str(s2), "--language", "go", "--config", str(cfg)], capsys)
    assert out["added_hook"] is False and "hooks" not in json.loads(s2.read_text(encoding="utf-8"))


def test_kit_never_asks_agents_for_a_denied_path():
    """A file the kit tells agents to write must not match a deny rule (BS trial: .env.example)."""
    import fnmatch
    import re
    from pathlib import Path
    kit = Path(settings_merge.__file__).resolve().parent.parent
    patterns = [r[len("Read(./"):-1].replace("**/", "") for r in settings_merge.DENY]
    texts = list((kit / "agents").glob("*.md")) + list((kit / "commands").glob("*.md")) \
        + list((kit / "docs" / "iconix" / "templates").glob("*.md"))
    hits = []
    for f in texts:
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for tok in re.findall(r"`([^`\s]+)`", line):
                if "*" in tok:  # a glob naming the rule itself, not a path to write
                    continue
                name = tok.rstrip("/").split("/")[-1]
                if any(fnmatch.fnmatch(name, p) for p in patterns):
                    hits.append(f"{f.name}:{n} {tok}")
    assert hits == []
