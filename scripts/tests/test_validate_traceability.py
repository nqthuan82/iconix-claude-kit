"""Tests for templates/git-integration/generic/validate-traceability.sh (the CI traceability gate)."""

import os
import subprocess

import pytest

import gate_guard

KIT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPT = os.path.join(KIT, "templates", "git-integration", "generic", "validate-traceability.sh")
BASH = gate_guard.find_bash()


def put(root, rel, text):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.encode("utf-8"))


def scan(root):
    subprocess.run(["git", "init", "-q"], cwd=root, capture_output=True, stdin=subprocess.DEVNULL)
    res = subprocess.run([BASH, SCRIPT, "--full-scan"], cwd=root, capture_output=True, text=True,
                         stdin=subprocess.DEVNULL)
    return res.returncode, res.stdout + res.stderr


@pytest.mark.skipif(not BASH, reason="bash not available")
def test_req_files_with_or_without_slug_and_strict_ids(tmp_path):
    put(tmp_path, "iconix.config.yaml", 'project:\n  prefix: "BS"\n')
    put(tmp_path, "requirements/BS-REQ-015-keep-search-text-out-of-logs.md", "# BS-REQ-015\n")
    put(tmp_path, "requirements/BS-REQ-017.md", "# BS-REQ-017\n")
    put(tmp_path, "test-cases/BS-TC-116-search.md", "# BS-TC-116\n")
    # slugged REQ, a TC range and a placeholder in a comment: all fine
    put(tmp_path, "src/A.cs", "// Traceability: BS-REQ-015 | TC: BS-TC-116..125\n// scenario comment # BS-TC-1xx\nclass A {}\n")
    # REQ file without a slug (older projects): fine
    put(tmp_path, "src/B.cs", "// Traceability: BS-REQ-017\nclass B {}\n")
    code, out = scan(tmp_path)
    assert code == 0, out
    # a REQ that does not exist is still caught
    put(tmp_path, "src/C.cs", "// Traceability: BS-REQ-016\nclass C {}\n")
    code, out = scan(tmp_path)
    assert code == 1 and "BS-REQ-016" in out and "BS-TC-1 " not in out and "BS-REQ-015" not in out, out
