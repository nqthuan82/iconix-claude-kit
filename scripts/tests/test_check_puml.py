"""Tests for check_puml.py — content rule, renderer lookup, status and exit codes."""

import json
import subprocess

import check_puml

GOOD = "@startuml\nactor Customer\nboundary Page\nCustomer --> Page\n@enduml\n"
EMPTY = "@startuml\n' only a comment\n' class Hidden\n@enduml\n"


def run(argv, capsys):
    try:
        code = check_puml.main(argv)
    except SystemExit as exc:
        code = exc.code
    out = capsys.readouterr().out
    return code, (json.loads(out) if out.strip() else None)


def put(tmp_path, rel, text):
    p = tmp_path / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return str(p)


def test_has_content():
    assert check_puml.has_content(GOOD)
    assert not check_puml.has_content(EMPTY)
    assert check_puml.has_content("@startuml\nA -> B : x\n@enduml")


def test_no_renderer_is_unavailable(tmp_path, capsys, monkeypatch):
    monkeypatch.delenv("PLANTUML_JAR", raising=False)
    monkeypatch.setattr(check_puml.shutil, "which", lambda name: None)
    f = put(tmp_path, "robustness/PRJ-RB-001-a.puml", GOOD)
    code, out = run([f], capsys)
    assert code == 0
    assert out["status"] == "unavailable" and out["renderer"] is None
    assert out["files"][0]["syntax"] == "skipped" and out["files"][0]["content"] is True


def test_empty_diagram_fails_even_without_renderer(tmp_path, capsys, monkeypatch):
    monkeypatch.delenv("PLANTUML_JAR", raising=False)
    monkeypatch.setattr(check_puml.shutil, "which", lambda name: None)
    f = put(tmp_path, "robustness/PRJ-RB-001-a.puml", EMPTY)
    code, out = run([f], capsys)
    assert code == 1 and out["status"] == "errors"
    assert "no declaration or arrow" in out["files"][0]["message"]


def fake_run(returncode, stdout=""):
    def _run(cmd, **kwargs):
        return subprocess.CompletedProcess(cmd, returncode, stdout=stdout, stderr="")
    return _run


def test_renderer_ok(tmp_path, capsys, monkeypatch):
    monkeypatch.delenv("PLANTUML_JAR", raising=False)
    monkeypatch.setattr(check_puml.shutil, "which", lambda name: "/usr/bin/plantuml" if name == "plantuml" else None)
    monkeypatch.setattr(check_puml.subprocess, "run", fake_run(0))
    f = put(tmp_path, "sequence/PRJ-SD-001-a.puml", GOOD)
    code, out = run([f], capsys)
    assert code == 0 and out["status"] == "ok" and out["renderer"] == "plantuml"
    assert out["files"][0]["syntax"] == "ok"


def test_syntax_error_from_output(tmp_path, capsys, monkeypatch):
    monkeypatch.delenv("PLANTUML_JAR", raising=False)
    monkeypatch.setattr(check_puml.shutil, "which", lambda name: "/usr/bin/plantuml" if name == "plantuml" else None)
    monkeypatch.setattr(check_puml.subprocess, "run", fake_run(0, "Error line 3 in file: x\nSyntax Error?"))
    f = put(tmp_path, "sequence/PRJ-SD-001-a.puml", GOOD)
    code, out = run([f], capsys)
    assert code == 1 and out["files"][0]["syntax"] == "error"
    assert "Syntax Error" in out["files"][0]["message"]


def test_jar_uses_java(tmp_path, capsys, monkeypatch):
    jar = put(tmp_path, "tools/plantuml.jar", "x")
    monkeypatch.setenv("PLANTUML_JAR", jar)
    monkeypatch.setattr(check_puml.shutil, "which", lambda name: "/usr/bin/java" if name == "java" else None)
    seen = {}

    def _run(cmd, **kwargs):
        seen["cmd"] = cmd
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr(check_puml.subprocess, "run", _run)
    f = put(tmp_path, "domain-model/domain-model.puml", GOOD)
    code, out = run([f], capsys)
    assert code == 0
    assert seen["cmd"][:3] == ["/usr/bin/java", "-jar", jar]
    assert out["renderer"] == "java -jar " + jar


def test_default_folders_from_artifact_root(tmp_path, capsys, monkeypatch):
    monkeypatch.delenv("PLANTUML_JAR", raising=False)
    monkeypatch.setenv("ICONIX_CONFIG_PATH", str(tmp_path))
    monkeypatch.setattr(check_puml.shutil, "which", lambda name: None)
    put(tmp_path, "robustness/PRJ-RB-001-a.puml", GOOD)
    put(tmp_path, "use-case-packages/pkg.puml", GOOD)
    put(tmp_path, "docs/other.puml", GOOD)  # not an artifact folder
    code, out = run([], capsys)
    assert code == 0
    paths = [f["path"] for f in out["files"]]
    assert len(paths) == 2 and not any("docs/" in p for p in paths)


def test_missing_path_is_io_error(tmp_path, capsys):
    code, out = run([str(tmp_path / "nope.puml")], capsys)
    assert code == 2 and out is None


def test_subprocess_uses_utf8(tmp_path, capsys, monkeypatch):
    # On Windows the default code page (cp1252) cannot encode box-drawing
    # characters; piping such a file to `-syntax` hung the command (v1.0.104).
    monkeypatch.delenv("PLANTUML_JAR", raising=False)
    monkeypatch.setattr(check_puml.shutil, "which", lambda name: "/usr/bin/plantuml" if name == "plantuml" else None)
    seen = []

    def _run(cmd, **kw):
        seen.append(kw)
        if "-syntax" in cmd:
            return subprocess.CompletedProcess(cmd, 0, stdout="ERROR\n2\nSyntax Error?", stderr="")
        return subprocess.CompletedProcess(cmd, 1, stdout="Syntax Error?", stderr="")

    monkeypatch.setattr(check_puml.subprocess, "run", _run)
    p = tmp_path / "sd.puml"
    p.write_text("@startuml\n' ── box ──\nA -> B\n@enduml\n", encoding="utf-8")
    check_puml.main([str(p)])
    assert seen and all(kw.get("encoding") == "utf-8" for kw in seen)


def test_salt_row_starting_with_keyword_fails(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(check_puml, "find_renderer", lambda jar=None: None)
    bad = put(tmp_path, "ui-sketches/a.puml", "@startuml\nsalt\n{\n  {#\n    Title | Author | Price\n    a | b | c\n  }\n}\n@enduml\n")
    good = put(tmp_path, "ui-sketches/b.puml", "@startuml\nsalt\n{\n  {#\n    cover | title | author\n    a | b | c\n  }\n}\n@enduml\n")
    code, out = run([bad, good], capsys)
    by = {f["path"].rsplit("/", 1)[1]: f for f in out["files"]}
    assert code != 0 and "diagram keyword" in by["a.puml"]["message"] and by["b.puml"]["message"] == ""
