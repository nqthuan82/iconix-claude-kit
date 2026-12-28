"""Tests for maintain_detect.py — Western Electric rules, hard limits, signal intakes (backlog F6)."""

import json

import maintain_detect


def series(values):
    return [["2026-12-%02dT00:%02d" % (1 + i // 60, i % 60), v] for i, v in enumerate(values)]


BASE = [10, 11, 9, 10, 12, 8, 10, 11, 9, 10] * 3  # mean 10, sd ~1.1


def rules(values, band=None):
    return [r for r, *_ in maintain_detect.judge([(t, float(v)) for t, v in series(values)], band or {"window": 30})]


def test_rules():
    assert rules(BASE + [10] * 7 + [10]) == []
    assert "we1" in rules(BASE + [10] * 7 + [20])
    assert "we2" in rules(BASE + [10] * 5 + [13, 10, 13])
    assert "we3" in rules(BASE + [10] * 3 + [11.5, 11.5, 10, 11.5, 11.5])
    assert "we4" in rules(BASE + [10.5] * 8)
    assert rules(BASE + [10.5] * 8, {"window": 30, "rules": [1]}) == []
    assert rules([5, 50], {"window": 30, "max": 40}) == ["max"]


def test_cli_writes_intake(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "s.json").write_text(json.dumps({"http.server.request.duration": series(BASE + [10] * 7 + [25]),
                                                 "ok.metric": series(BASE + [10] * 8)}), encoding="utf-8")
    (tmp_path / "b.json").write_text(json.dumps({"http.server.request.duration": {"owner_uc": "PRJ-UC-001"}}), encoding="utf-8")
    code = maintain_detect.main(["--samples", "s.json", "--bands", "b.json", "--write-intake", "--date", "2026-12-28"])
    out = json.loads(capsys.readouterr().out)
    assert code == 0 and {f["signal"] for f in out["findings"]} == {"http.server.request.duration"}
    assert out["intakes"] == ["intake/2026-12-28-signal-http-server-request-duration.md"]
    text = (tmp_path / out["intakes"][0]).read_text(encoding="utf-8")
    assert "**Type:** signal" in text and "PRJ-UC-001" in text and "we1" in text
