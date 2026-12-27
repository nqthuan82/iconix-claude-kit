"""Tests for _common.config_value and _common.find_plantuml_jar (issue 31)."""

import os

import _common
import check_puml


def make_project(tmp_path, config=""):
    (tmp_path / "proj").mkdir()
    cfg = tmp_path / "proj" / "iconix.config.yaml"
    cfg.write_text(config, encoding="utf-8")
    return str(cfg)


def isolate(monkeypatch, tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.delenv("PLANTUML_JAR", raising=False)
    monkeypatch.delenv("ICONIX_CONFIG_PATH", raising=False)
    return home


def touch(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("jar", encoding="utf-8")
    return str(path)


def test_emit_falls_back_on_legacy_console(monkeypatch):
    import io
    import json
    import sys

    buf = io.BytesIO()
    console = io.TextIOWrapper(buf, encoding="cp1252", errors="strict")
    monkeypatch.setattr(sys, "stdout", console)
    _common.emit({"v": "1 → 2"})
    console.flush()
    assert json.loads(buf.getvalue().decode("cp1252")) == {"v": "1 → 2"}


def test_config_value_reads_one_section(tmp_path):
    cfg = make_project(tmp_path, (
        "project:\n  prefix: \"BS\"\n"
        "diagrams:\n  format: \"plantuml\"   # comment\n  plantuml_jar: \"tools/p.jar\"\n"
        "other:\n  plantuml_jar: \"wrong\"\n"))
    assert _common.config_value("diagrams", "plantuml_jar", cfg) == "tools/p.jar"
    assert _common.config_value("diagrams", "format", cfg) == "plantuml"
    assert _common.config_value("diagrams", "missing", cfg) == ""
    assert _common.config_value("nosuch", "plantuml_jar", cfg) == ""


def test_config_value_empty_is_blank(tmp_path):
    cfg = make_project(tmp_path, "diagrams:\n  plantuml_jar: \"\"   # empty\n")
    assert _common.config_value("diagrams", "plantuml_jar", cfg) == ""


def test_jar_none_when_nothing_found(tmp_path, monkeypatch):
    isolate(monkeypatch, tmp_path)
    cfg = make_project(tmp_path)
    assert _common.find_plantuml_jar(None, cfg) is None


def test_jar_from_config_relative_to_project(tmp_path, monkeypatch):
    isolate(monkeypatch, tmp_path)
    cfg = make_project(tmp_path, "diagrams:\n  plantuml_jar: \"lib/plantuml.jar\"\n")
    jar = touch(tmp_path / "proj" / "lib" / "plantuml.jar")
    assert os.path.samefile(_common.find_plantuml_jar(None, cfg), jar)


def test_jar_env_then_project_tools(tmp_path, monkeypatch):
    isolate(monkeypatch, tmp_path)
    cfg = make_project(tmp_path)
    tools_jar = touch(tmp_path / "proj" / "tools" / "plantuml.jar")
    assert os.path.samefile(_common.find_plantuml_jar(None, cfg), tools_jar)
    env_jar = touch(tmp_path / "elsewhere" / "plantuml.jar")
    monkeypatch.setenv("PLANTUML_JAR", env_jar)
    assert os.path.samefile(_common.find_plantuml_jar(None, cfg), env_jar)


def test_jar_newest_vscode_extension(tmp_path, monkeypatch):
    home = isolate(monkeypatch, tmp_path)
    cfg = make_project(tmp_path)
    touch(home / ".vscode" / "extensions" / "jebbs.plantuml-2.9.0" / "plantuml.jar")
    newest = touch(home / ".vscode" / "extensions" / "jebbs.plantuml-2.18.1" / "plantuml.jar")
    assert os.path.samefile(_common.find_plantuml_jar(None, cfg), newest)


def test_renderer_uses_found_jar_with_java(tmp_path, monkeypatch):
    isolate(monkeypatch, tmp_path)
    jar = touch(tmp_path / "x" / "plantuml.jar")
    monkeypatch.setattr(check_puml.shutil, "which", lambda name: "/usr/bin/java" if name == "java" else None)
    assert check_puml.find_renderer(jar) == ["/usr/bin/java", "-jar", jar]


def test_renderer_falls_back_to_path_without_java(tmp_path, monkeypatch):
    isolate(monkeypatch, tmp_path)
    jar = touch(tmp_path / "x" / "plantuml.jar")
    monkeypatch.setattr(check_puml.shutil, "which", lambda name: "/usr/bin/plantuml" if name == "plantuml" else None)
    assert check_puml.find_renderer(jar) == ["/usr/bin/plantuml"]
