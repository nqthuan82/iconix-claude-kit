import json
import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "build_agent_docs", Path(__file__).resolve().parents[1] / "build_agent_docs.py")
bad = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bad)

HTML = ('<html><script type="application/json" id="agent-docs">[]</script>'
        '<script type="application/json" id="command-docs">[]</script>'
        '<script type="application/json" id="i18n-en">{}</script>'
        '<script type="application/json" id="i18n-vi">{}</script>'
        "<script>T('ui.hello')</script><b data-t=\"ui.bye\"></b></html>")


def make(tmp: Path, body="---\nname: iconix-x\nmodel: sonnet\n---\nHello </script> world\n"):
    (tmp / "agents").mkdir()
    (tmp / "docs" / "vi" / "agents").mkdir(parents=True)
    (tmp / "agents" / "iconix-x.md").write_bytes(body.encode("utf-8"))
    (tmp / "docs" / "iconix-state-machine.html").write_text(HTML, encoding="utf-8")


def test_missing_translation_is_reported(tmp_path, capsys):
    make(tmp_path)
    assert bad.main(["--check"], root=tmp_path) == 0
    out = capsys.readouterr().out
    assert "agents/iconix-x: translation missing" in out
    assert "out of date" in out


def test_strict_fails_on_findings(tmp_path):
    make(tmp_path)
    assert bad.main(["--check", "--strict"], root=tmp_path) == 1


def test_stamp_build_then_check_is_clean(tmp_path, capsys):
    make(tmp_path)
    (tmp_path / "docs/vi/agents/iconix-x.md").write_text("Xin chào\n", encoding="utf-8")
    bad.main(["--stamp", "iconix-x"], root=tmp_path)
    bad.main([], root=tmp_path)
    capsys.readouterr()
    assert bad.main(["--check", "--strict"], root=tmp_path) == 0
    html = (tmp_path / "docs/iconix-state-machine.html").read_text(encoding="utf-8")
    assert "Hello <\\/script> world" in html          # escaped inside <script>
    assert '"state":"current"' in html and '"model":"sonnet"' in html


def test_source_change_makes_translation_stale(tmp_path, capsys):
    make(tmp_path)
    (tmp_path / "docs/vi/agents/iconix-x.md").write_text("Xin chào\n", encoding="utf-8")
    bad.main(["--stamp", "iconix-x"], root=tmp_path)
    (tmp_path / "agents/iconix-x.md").write_bytes(b"---\nname: iconix-x\n---\nChanged\n")
    bad.main(["--check"], root=tmp_path)
    assert "iconix-x: translation stale" in capsys.readouterr().out


def test_crlf_source_hashes_like_lf(tmp_path, capsys):
    make(tmp_path)
    (tmp_path / "docs/vi/agents/iconix-x.md").write_text("Xin chào\n", encoding="utf-8")
    bad.main(["--stamp", "iconix-x"], root=tmp_path)
    src = tmp_path / "agents/iconix-x.md"
    src.write_bytes(src.read_bytes().replace(b"\n", b"\r\n"))
    bad.main([], root=tmp_path)
    capsys.readouterr()
    assert bad.main(["--check", "--strict"], root=tmp_path) == 0


def test_commands_stamped_and_embedded_separately(tmp_path, capsys):
    make(tmp_path)
    (tmp_path / "commands").mkdir()
    (tmp_path / "docs" / "vi" / "commands").mkdir(parents=True)
    (tmp_path / "commands" / "iconix-x.md").write_bytes(b"---\ndescription: run x\nargument-hint: <ID>\n---\nRun\n")
    (tmp_path / "docs/vi/agents/iconix-x.md").write_text("Agent VI\n", encoding="utf-8")
    (tmp_path / "docs/vi/commands/iconix-x.md").write_text("Command VI\n", encoding="utf-8")
    bad.main(["--stamp", "iconix-x", "commands/iconix-x"], root=tmp_path)
    assert (tmp_path / "docs/vi/commands/iconix-x.md").read_text(encoding="utf-8").startswith(
        "<!-- vi-source: commands/iconix-x.md sha256=")
    bad.main([], root=tmp_path)
    capsys.readouterr()
    assert bad.main(["--check", "--strict"], root=tmp_path) == 0
    html = (tmp_path / "docs/iconix-state-machine.html").read_text(encoding="utf-8")
    cmd = bad.embedded(html, "commands")
    assert '"file":"commands/iconix-x.md"' in cmd and '"args":"<ID>"' in cmd and "Command VI" in cmd
    assert "Command VI" not in bad.embedded(html, "agents")


def test_header_version_must_match_changelog(tmp_path, capsys):
    make(tmp_path)
    (tmp_path / "docs/vi/agents/iconix-x.md").write_text("Xin chào\n", encoding="utf-8")
    bad.main(["--stamp", "iconix-x"], root=tmp_path)
    html_path = tmp_path / "docs/iconix-state-machine.html"
    html_path.write_text(html_path.read_text(encoding="utf-8").replace(
        "<html>", "<html><code>iconix-kit v1.0.1</code>"), encoding="utf-8")
    bad.main([], root=tmp_path)
    (tmp_path / "CHANGELOG.md").write_text("# Changelog\n\n## [1.0.2] — x\n\n## [1.0.1] — y\n", encoding="utf-8")
    capsys.readouterr()
    assert bad.main(["--check", "--strict"], root=tmp_path) == 1
    assert "header says v1.0.1 but CHANGELOG's newest entry is 1.0.2" in capsys.readouterr().out
    html_path.write_text(html_path.read_text(encoding="utf-8").replace("v1.0.1", "v1.0.2"), encoding="utf-8")
    assert bad.main(["--check", "--strict"], root=tmp_path) == 0


def write_i18n(tmp, en, vi):
    d = tmp / "docs" / "i18n"
    d.mkdir(parents=True, exist_ok=True)
    (d / "state-machine.en.json").write_text(json.dumps(en), encoding="utf-8")
    (d / "state-machine.vi.json").write_text(json.dumps(vi), encoding="utf-8")


def test_page_strings_stamp_embed_and_staleness(tmp_path, capsys):
    make(tmp_path)
    (tmp_path / "docs/vi/agents/iconix-x.md").write_text("Xin chào\n", encoding="utf-8")
    bad.main(["--stamp", "iconix-x"], root=tmp_path)
    write_i18n(tmp_path, {"ui.hello": "Hello", "ui.bye": "Bye"},
               {"ui.hello": {"src": "", "text": "Xin chào"}, "ui.bye": {"src": "", "text": "Tạm biệt"}})
    capsys.readouterr()
    bad.main(["--check"], root=tmp_path)
    out = capsys.readouterr().out
    assert "i18n ui.hello: Vietnamese stale" in out
    bad.main(["--stamp-i18n", "ui.*"], root=tmp_path)
    bad.main([], root=tmp_path)
    capsys.readouterr()
    assert bad.main(["--check", "--strict"], root=tmp_path) == 0
    html = (tmp_path / "docs/iconix-state-machine.html").read_text(encoding="utf-8")
    assert '"ui.bye":"Bye"' in bad.embedded_id(html, "i18n-en")
    assert "Tạm biệt" in bad.embedded_id(html, "i18n-vi")
    en_p = tmp_path / "docs/i18n/state-machine.en.json"
    en_p.write_text(json.dumps({"ui.hello": "Hello!", "ui.bye": "Bye"}), encoding="utf-8")
    capsys.readouterr()
    assert bad.main(["--check", "--strict"], root=tmp_path) == 1
    assert "i18n ui.hello: Vietnamese stale (English changed)" in capsys.readouterr().out


def test_page_string_used_but_missing_from_english(tmp_path, capsys):
    make(tmp_path)
    write_i18n(tmp_path, {"ui.hello": "Hello"}, {"ui.hello": {"src": "", "text": "Xin chào"}})
    capsys.readouterr()
    bad.main(["--check"], root=tmp_path)
    assert "i18n ui.bye: used in the HTML but missing from state-machine.en.json" in capsys.readouterr().out


def test_coverage_flags_missing_artifact_folder_and_switch(tmp_path, capsys):
    make(tmp_path, "---\nname: iconix-x\n---\n# Artifacts you produce\n- `spikes/<ID>/RESULTS.md` — results\n- `sequence/SD.puml`\n# Workflow\n")
    html_p = tmp_path / "docs/iconix-state-machine.html"
    html_p.write_text(HTML.replace("</html>", "<script>AGMAP={'iconix-x':['Dev']};</script></html>"), encoding="utf-8")
    (tmp_path / "templates").mkdir()
    (tmp_path / "templates/iconix.config.yaml").write_text(
        "security:\n  enabled: false\ntesting:\n  contract:\n    enabled: false  # x\n", encoding="utf-8")
    write_i18n(tmp_path, {"ui.hello": "h", "ui.bye": "b", "ST.Dev.html": "Writes sequence/ files; testing.contract.enabled"}, {})
    capsys.readouterr()
    bad.main(["--check"], root=tmp_path)
    out = capsys.readouterr().out
    assert "page iconix-x: writes spikes/ but its states (Dev) do not mention it" in out
    assert "writes sequence/" not in out
    assert "config switch security.enabled is not mentioned" in out
    assert "testing.contract.enabled is not mentioned" not in out


def test_config_switches_nested():
    assert bad.config_switches("a:\n  enabled: true\nb:\n  c:\n    enabled: false\n  d: 1\ne: x\n") == ["a.enabled", "b.c.enabled"]


def test_command_syntax_lines_follow_argument_hint(tmp_path, capsys):
    (tmp_path / "commands").mkdir()
    (tmp_path / "commands" / "iconix-go.md").write_text(
        "---\ndescription: go\nargument-hint: \"<path, or 'all'>\"   # optional: a note\n---\nGo\n", encoding="utf-8")
    (tmp_path / "commands" / "iconix-stay.md").write_text("---\ndescription: stay\n---\nStay\n", encoding="utf-8")
    page = HTML.replace("</html>", "<script>const CMD = {\n go:{n:'/iconix-go',a:'[old]',on:[]},\n stay:{n:'/iconix-stay',on:[]}\n};</script></html>")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "iconix-state-machine.html").write_text(page, encoding="utf-8")
    bad.main(["--check"], root=tmp_path)
    assert "command syntax lines differ from argument-hint" in capsys.readouterr().out
    bad.main([], root=tmp_path)
    assert "\"args\":\"<path, or 'all'>\"" in bad.embedded((tmp_path / "docs/iconix-state-machine.html").read_text(encoding="utf-8"), "commands")
    html = (tmp_path / "docs/iconix-state-machine.html").read_text(encoding="utf-8")
    assert "go:{n:'/iconix-go',a:'<path, or \\'all\\'>',on:[]}" in html and "stay:{n:'/iconix-stay',a:'',on:[]}" in html
    capsys.readouterr()
    bad.main(["--check"], root=tmp_path)
    assert "command syntax lines" not in capsys.readouterr().out
