#!/usr/bin/env python3
"""check_puml.py — syntax- and content-check a project's PlantUML artifacts.

Lets Traceability verify diagrams at M2 / M3 instead of reading them by eye. For
each file it runs `plantuml -checkonly` (or `java -jar <jar> -checkonly`) and the
same content rule as the kit's own CI: at least one declaration or arrow, so a
file whose body is all comments (renders nothing) is caught.

Renderer lookup (needs `java` on PATH for a jar): --jar P, config
`diagrams.plantuml_jar`, $PLANTUML_JAR, <project>/tools/plantuml.jar,
<project>/plantuml.jar, ~/.claude/tools/plantuml.jar, the newest VS Code PlantUML
extension jar; else `plantuml` on PATH. With no renderer the syntax check is skipped (status "unavailable") but
the content check still runs; the caller reports the diagrams as not
syntax-checked.

Usage
  check_puml.py [--jar P] [PATH ...]
    PATH: .puml files or folders. Default: the artifact folders
    (robustness/, sequence/, domain-model/, class-model/, use-case-packages/)
    under the artifact root.

Output JSON
  {"renderer": "plantuml" | "java -jar <jar>" | null,
   "status": "ok" | "errors" | "unavailable",
   "files": [{"path": str, "syntax": "ok" | "error" | "skipped",
              "content": bool, "message": str}]}

Exit codes: 0 ok / unavailable (no content errors) · 1 any error · 2 bad path.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common  # noqa: E402

DEFAULT_FOLDERS = ("robustness", "sequence", "domain-model", "class-model", "use-case-packages", "ui-sketches")

# Same rule as the validate-plantuml job in the kit's CI workflow.
_DECL_RE = re.compile(
    r"^[ \t]*(class|abstract|interface|enum|actor|usecase|boundary|entity|control|"
    r"rectangle|package|database|note|state|participant|component|object|frame|"
    r"cloud|node|artifact)[ \t]+|^[ \t]*salt[ \t]*$",
    re.M,
)
_ARROW_RE = re.compile(r"(-+>|<-+|\.\.>|<\.\.|--\|>|--o |--\* )")
_ERROR_RE = re.compile(r"syntax error|error: ", re.I)
TIMEOUT_S = 120


# In a Salt sketch, a row starting with a diagram keyword becomes the page title (the
# column is lost): "Title | Author | Price" renders as the title "| Author | Price".
_SALT_KEYWORD_ROW_RE = re.compile(r"^[ \t]*(title|header|footer|caption|legend)\b[^\n]*\|", re.I | re.M)


def salt_keyword_rows(text):
    """Rows of a Salt sketch that PlantUML reads as a diagram keyword instead of a table row."""
    if not re.search(r"^[ \t]*salt[ \t]*$", text, re.M):
        return []
    body = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("'"))
    return [m.group(0).strip() for m in _SALT_KEYWORD_ROW_RE.finditer(body)]


def has_content(text):
    """True when the diagram has at least one non-comment declaration or arrow."""
    body = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("'"))
    return bool(_DECL_RE.search(body) or _ARROW_RE.search(body))


def find_renderer(jar=None):
    """Return the command prefix for a PlantUML renderer, or None.

    A local jar (see _common.find_plantuml_jar) run with `java` comes first, then
    `plantuml` on PATH.
    """
    jar = _common.find_plantuml_jar(jar)
    java = shutil.which("java")
    if jar and java:
        return [java, "-jar", jar]
    exe = shutil.which("plantuml")
    return [exe] if exe else None


def collect(paths, root):
    """Expand files/folders into a sorted list of .puml paths. Raises FileNotFoundError."""
    if not paths:
        paths = [os.path.join(root, d) for d in DEFAULT_FOLDERS if os.path.isdir(os.path.join(root, d))]
    found = []
    for p in paths:
        if os.path.isfile(p):
            found.append(p)
        elif os.path.isdir(p):
            for dirpath, _dirs, names in os.walk(p):
                found.extend(os.path.join(dirpath, n) for n in names if n.endswith(".puml"))
        else:
            raise FileNotFoundError(p)
    return sorted(set(found))


def check_syntax(cmd, path):
    """Run -checkonly. Returns (ok, message)."""
    try:
        proc = subprocess.run(cmd + ["-checkonly", path], capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=TIMEOUT_S)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, "renderer failed: %s" % exc
    output = ((proc.stdout or "") + (proc.stderr or "")).strip()
    if proc.returncode != 0 or _ERROR_RE.search(output):
        return False, (output or "plantuml exited %d" % proc.returncode) + _error_line(cmd, path)
    return True, ""


def _error_line(cmd, path):
    """Best effort: ask `-syntax` (reads stdin) for the failing line number."""
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as fh:
            proc = subprocess.run(cmd + ["-syntax"], input=fh.read(), capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", timeout=TIMEOUT_S)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    lines = [l.strip() for l in (proc.stdout or "").splitlines() if l.strip()]
    if lines and lines[0] == "ERROR" and len(lines) > 1 and lines[1].isdigit():
        return " (line %d: %s)" % (int(lines[1]) + 1, lines[2] if len(lines) > 2 else "error")
    return ""


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check PlantUML artifacts (syntax + content).")
    parser.add_argument("--jar", help="path to plantuml.jar (default: config diagrams.plantuml_jar, $PLANTUML_JAR, a local or VS Code jar, else plantuml on PATH)")
    parser.add_argument("paths", nargs="*")
    args = parser.parse_args(argv)

    try:
        files = collect(args.paths, _common.artifact_root())
    except FileNotFoundError as exc:
        _common.die("path not found: %s" % exc)

    cmd = find_renderer(args.jar)
    results, failed = [], False
    for path in files:
        with open(path, encoding="utf-8-sig", errors="replace") as fh:
            text = fh.read()
        content = has_content(text)
        keyword_rows = salt_keyword_rows(text)
        entry = {"path": path.replace(os.sep, "/"), "content": content, "syntax": "skipped", "message": ""}
        if cmd:
            ok, message = check_syntax(cmd, path)
            entry["syntax"] = "ok" if ok else "error"
            entry["message"] = message
            failed = failed or not ok
        if not content:
            entry["message"] = (entry["message"] + "; " if entry["message"] else "") + "no declaration or arrow"
            failed = True
        if keyword_rows:
            entry["message"] = (entry["message"] + "; " if entry["message"] else "") + (
                "Salt row read as a diagram keyword (start the row with another column): " + "; ".join(keyword_rows))
            failed = True
        results.append(entry)

    status = "errors" if failed else ("ok" if cmd else "unavailable")
    renderer = None if not cmd else ("plantuml" if len(cmd) == 1 else "java -jar " + cmd[2])
    _common.emit({"renderer": renderer, "status": status, "files": results})
    return _common.EXIT_GATE if failed else _common.EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
