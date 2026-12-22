import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "build_agent_docs", Path(__file__).resolve().parents[1] / "build_agent_docs.py")
bad = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bad)

HTML = ('<html><script type="application/json" id="agent-docs">[]</script>'
        '<script type="application/json" id="command-docs">[]</script></html>')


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
