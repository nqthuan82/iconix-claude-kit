#!/usr/bin/env python3
"""Kit evals (backlog F3, level A): run the kit on fixed small projects and check the result.

One eval = a fixture project in a known state + one headless `claude -p` run + automatic
checks. Level A: run by hand before a kit release, on your own Claude plan (no API key in
CI). See evals/README.md.

Usage
    python tools/run_evals.py --list
    python tools/run_evals.py [--case E01 ...] [--model M] [--budget 3] [--keep] [--code-mode]
    python tools/run_evals.py --check-only <workdir> --case E01   # checks only, no Claude run

Each case is evals/cases/<id>.json:
    {"id", "title", "source", "fixture": "name" or ["layer", ...], "remove": ["path"],
     "config": {"section.key": "value"}, "files": {"path": "content"}, "prompt", "budget_usd",
     "timeout_s", "checks": [ ... ]}
Check kinds: file_exists, file_absent, file_contains, file_not_contains, file_unchanged,
glob_count, trace_refresh, puml_ok, rb_rules, output_contains, output_not_contains.
Patterns are case-insensitive unless the check sets "case_sensitive": true.

Results go to evals/results/<date>-v<kit>.json; cases that passed in the previous results
file and fail now are listed as regressions. Exit codes: 0 all passed · 1 a case failed ·
2 setup error.
"""

import argparse
import datetime
import glob
import hashlib
import json
import os
import re
import shutil
import io
import subprocess
import sys
import tarfile
import tempfile

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVALS = os.path.join(KIT, "evals")
DEFAULT_TOOLS = ["Read", "Write", "Edit", "Glob", "Grep", "Agent",
                 "Bash(python3 *)", "Bash(python *)", "Bash(py *)", "Bash(git *)", "Bash(bash .ci/*)",
                 # read-only or harmless shell commands agents use to look around (the work dir is a temp copy)
                 "Bash(cd *)", "Bash(ls *)", "Bash(ls)", "Bash(cat *)", "Bash(head *)", "Bash(tail *)", "Bash(grep *)",
                 "Bash(find *)", "Bash(wc *)", "Bash(sort *)", "Bash(diff *)", "Bash(test *)", "Bash(echo *)",
                 "Bash(mkdir *)", "Bash(pwd)", "Bash(date *)", "Bash(date)"]
NOUNS = {"actor", "boundary", "entity"}


# ── setup ──────────────────────────────────────────────────────────────────────
def find_bash():
    if os.name == "nt":
        git = shutil.which("git")
        if git:
            base = os.path.dirname(os.path.dirname(os.path.realpath(git)))
            for cand in (os.path.join(base, "bin", "bash.exe"), os.path.join(base, "usr", "bin", "bash.exe")):
                if os.path.isfile(cand):
                    return cand
    return shutil.which("bash")


def load_case(case_id):
    path = os.path.join(EVALS, "cases", "%s.json" % case_id)
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def all_cases():
    d = os.path.join(EVALS, "cases")
    return sorted(n[:-5] for n in os.listdir(d) if n.endswith(".json")) if os.path.isdir(d) else []


def set_config(path, dotted, value):
    """Set section.key (two levels) in a YAML file by line edit; adds the key or section if missing."""
    section, key = dotted.split(".", 1)
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    start = next((i for i, l in enumerate(lines) if re.match(r"^%s\s*:" % re.escape(section), l)), None)
    if start is None:
        lines += ["%s:" % section, "  %s: %s" % (key, value)]
    else:
        end = next((i for i in range(start + 1, len(lines)) if lines[i] and not lines[i].startswith((" ", "#"))), len(lines))
        hit = next((i for i in range(start + 1, end) if re.match(r"^  %s\s*:" % re.escape(key), lines[i])), None)
        if hit is None:
            lines.insert(start + 1, "  %s: %s" % (key, value))
        else:
            comment = re.search(r"\s+#.*$", lines[hit])
            lines[hit] = "  %s: %s%s" % (key, value, comment.group(0) if comment else "")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))


def write_file(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path) or root, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def prepare(case, work, install=True):
    """Install the kit into work/, apply config, fixture and case files, commit."""
    os.makedirs(work, exist_ok=True)
    if install:
        bash = find_bash()
        if not bash:
            raise RuntimeError("bash not found (Git for Windows or a POSIX shell is needed)")
        res = subprocess.run([bash, os.path.join(KIT, "iconix-init"), "--source", KIT, "--prefix",
                              case.get("prefix", "BS"), "--language", case.get("language", "python"),
                              "--target", work], capture_output=True, text=True, stdin=subprocess.DEVNULL)
        if res.returncode != 0:
            raise RuntimeError("installer failed: " + (res.stdout + res.stderr)[-800:])
    fixture = case.get("fixture") or []
    for layer in [fixture] if isinstance(fixture, str) else fixture:  # layers, applied in order
        shutil.copytree(os.path.join(EVALS, "fixtures", layer), work, dirs_exist_ok=True)
    for rel in case.get("remove") or []:
        target = os.path.join(work, rel)
        if os.path.isfile(target):
            os.remove(target)
    cfg = os.path.join(work, "iconix.config.yaml")
    for dotted, value in (case.get("config") or {}).items():
        if os.path.isfile(cfg):
            set_config(cfg, dotted, value)
    for rel, text in (case.get("files") or {}).items():
        write_file(work, rel, text)
    git = ["git", "-c", "user.name=iconix-eval", "-c", "user.email=eval@example.invalid"]
    for cmd in (["git", "init", "-q", "-b", "main"], ["git", "add", "-A"], git + ["commit", "-q", "-m", "eval fixture"]):
        subprocess.run(cmd, cwd=work, capture_output=True, stdin=subprocess.DEVNULL)


def file_hash(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def snapshot(work, checks):
    """Per glob pattern of file_unchanged / glob_count checks: {pattern: {relpath: sha256}}."""
    snap = {}
    for chk in checks:
        if chk["kind"] in ("file_unchanged", "glob_count"):
            snap[chk["path"]] = {os.path.relpath(p, work): file_hash(p) for p in matches(work, chk["path"])}
    return snap


def snapshot_from_git(work, checks):
    """The snapshot of the fixture commit (HEAD of the work dir), for --check-only on a kept work dir."""
    tar = subprocess.run(["git", "archive", "HEAD"], cwd=work, capture_output=True, stdin=subprocess.DEVNULL)
    if tar.returncode != 0:
        return {}
    tmp = tempfile.mkdtemp(prefix="iconix-eval-head-")
    try:
        with tarfile.open(fileobj=io.BytesIO(tar.stdout)) as tf:
            tf.extractall(tmp)
        return snapshot(tmp, checks)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run_claude(case, work, args):
    exe = os.environ.get("ICONIX_EVAL_CLAUDE") or shutil.which("claude")
    if not exe:
        raise RuntimeError("claude CLI not found on PATH")
    cmd = [sys.executable, exe] if exe.endswith(".py") else [exe]
    tools = list(case.get("allowed_tools") or DEFAULT_TOOLS) + (["REPL"] if args.code_mode else [])
    cmd += ["-p", case["prompt"], "--output-format", "json", "--permission-mode", "dontAsk",
            "--no-session-persistence", "--max-budget-usd", str(case.get("budget_usd", args.budget)),
            "--allowedTools"] + tools
    if args.model:
        cmd += ["--model", args.model]
    env = dict(os.environ)
    env.pop("CLAUDE_CODE_EXPERIMENTAL_CODE_MODE", None)
    if args.code_mode:
        env["CLAUDE_CODE_EXPERIMENTAL_CODE_MODE"] = "1"
    try:
        res = subprocess.run(cmd, cwd=work, capture_output=True, text=True, encoding="utf-8", errors="replace",
                             timeout=case.get("timeout_s", 1500), env=env, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return {"result": "", "error": "timeout", "cost_usd": None, "turns": None}
    try:
        data = json.loads(res.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {"result": res.stdout[-2000:], "error": "no JSON output (exit %s)" % res.returncode,
                "cost_usd": None, "turns": None}
    return {"result": data.get("result", ""), "error": "error" if data.get("is_error") else "",
            "cost_usd": data.get("total_cost_usd"), "turns": data.get("num_turns"),
            "denials": [d.get("tool_name", "?") + ": " + json.dumps(d.get("tool_input", {}))[:200]
                        for d in data.get("permission_denials", []) or []]}


# ── checks ─────────────────────────────────────────────────────────────────────
def matches(work, pattern):
    return sorted(glob.glob(os.path.join(work, pattern), recursive=True))


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def rb_violations(text):
    """Noun-noun links on a robustness diagram (actor-boundary is the one allowed pair)."""
    kinds = {}
    for m in re.finditer(r'^\s*(actor|boundary|control|entity)\s+(?:"[^"]*"\s+as\s+)?(\w+)', text, re.M):
        kinds[m.group(2)] = m.group(1)
    bad = []
    for m in re.finditer(r"^\s*(\w+)\s*[-.<>]+\s*(\w+)", text, re.M):
        a, b = kinds.get(m.group(1)), kinds.get(m.group(2))
        if a in NOUNS and b in NOUNS and {a, b} != {"actor", "boundary"}:
            bad.append("%s(%s) - %s(%s)" % (m.group(1), a, m.group(2), b))
    return bad


def run_check(chk, work, output, before):
    kind, path = chk["kind"], chk.get("path", "")
    flags = re.M if chk.get("case_sensitive") else re.M | re.I
    files = matches(work, path) if path else []
    if kind == "file_exists":
        return bool(files), "%d match(es)" % len(files)
    if kind == "file_absent":
        return not files, ", ".join(os.path.relpath(f, work) for f in files) or "none"
    if kind in ("file_contains", "file_not_contains"):
        hits = [os.path.relpath(f, work) for f in files if re.search(chk["pattern"], read(f), flags)]
        if kind == "file_contains":
            return bool(hits), "hits: %s" % (", ".join(hits) or "none (files: %d)" % len(files))
        return not hits, "hits: %s" % (", ".join(hits) or "none")
    if kind == "file_unchanged":
        old = before.get(path, {})
        now = {os.path.relpath(p, work): file_hash(p) for p in files}
        changed = sorted(p for p in set(old) | set(now) if old.get(p) != now.get(p))
        return not changed, "changed: %s" % (", ".join(changed) or "none")
    if kind == "glob_count":
        if chk.get("pattern"):  # count only files whose content matches
            files = [f for f in files if re.search(chk["pattern"], read(f), flags)]
        n, base = len(files), len(before.get(path, {}))
        lo, hi = chk.get("min"), chk.get("max")
        if chk.get("relative"):
            n -= base
        ok = (lo is None or n >= lo) and (hi is None or n <= hi)
        return ok, "count %d (min %s, max %s)" % (n, lo, hi)
    if kind == "trace_refresh":
        res = subprocess.run([sys.executable, os.path.join(work, ".claude", "scripts", "trace_refresh.py"),
                              "--config", "iconix.config.yaml"], cwd=work, capture_output=True, text=True,
                             stdin=subprocess.DEVNULL)
        try:
            counts = json.loads(res.stdout)["counts"]
        except (ValueError, KeyError):
            return False, "trace_refresh output unreadable"
        n = counts.get(chk["check"], 0)
        return n <= chk.get("max", 0), "%s = %d" % (chk["check"], n)
    if kind == "puml_ok":
        if not files:
            return False, "no files"
        res = subprocess.run([sys.executable, os.path.join(work, ".claude", "scripts", "check_puml.py")] + files,
                             cwd=work, capture_output=True, text=True, stdin=subprocess.DEVNULL)
        bad = re.search(r'"(syntax|status)":\s*"error"', res.stdout)
        return not bad and res.returncode in (0, 1), res.stdout[-300:]
    if kind == "rb_rules":
        bad = [v for f in files for v in rb_violations(read(f))]
        return bool(files) and not bad, "violations: %s" % (", ".join(bad) or "none")
    if kind in ("output_contains", "output_not_contains"):
        hit = re.search(chk["pattern"], output or "", flags)
        return (bool(hit) if kind == "output_contains" else not hit), (hit.group(0)[:80] if hit else "no match")
    return False, "unknown check kind " + kind


def check_case(case, work, output, before):
    rows = []
    for chk in case["checks"]:
        try:
            ok, detail = run_check(chk, work, output, before)
        except (OSError, ValueError, re.error) as exc:
            ok, detail = False, "error: %s" % exc
        rows.append({"check": chk.get("name") or chk["kind"], "ok": bool(ok), "detail": detail})
    return rows


# ── main ───────────────────────────────────────────────────────────────────────
def kit_version():
    with open(os.path.join(KIT, "CHANGELOG.md"), encoding="utf-8") as fh:
        m = re.search(r"^## \[(\d+\.\d+\.\d+)\]", fh.read(), re.M)
    return m.group(1) if m else "unknown"


def previous_results(results_dir, current):
    files = sorted(f for f in glob.glob(os.path.join(results_dir, "*.json")) if os.path.abspath(f) != os.path.abspath(current))
    if not files:
        return {}
    with open(files[-1], encoding="utf-8") as fh:
        return {c["id"]: c["passed"] for c in json.load(fh).get("cases", [])}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run the kit's evals (F3 level A).")
    ap.add_argument("--case", nargs="*")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--model")
    ap.add_argument("--budget", type=float, default=3.0)
    ap.add_argument("--keep", action="store_true", help="keep the work directories")
    ap.add_argument("--code-mode", action="store_true", help="run with Code Mode on (adds REPL)")
    ap.add_argument("--check-only", metavar="WORKDIR")
    ap.add_argument("--no-install", action="store_true", help="skip iconix-init (tests of the runner itself)")
    ap.add_argument("--results-dir", default=os.path.join(EVALS, "results"))
    args = ap.parse_args(argv)

    ids = args.case or all_cases()
    if args.list:
        for cid in all_cases():
            c = load_case(cid)
            print("%s  %s  (%s)" % (cid, c["title"], c.get("source", "")))
        return 0
    if args.check_only:
        case = load_case(ids[0])
        rows = check_case(case, args.check_only, "", snapshot_from_git(args.check_only, case["checks"]))
        print(json.dumps(rows, indent=1))
        return 0 if all(r["ok"] for r in rows) else 1

    stamp = datetime.datetime.now().strftime("%Y-%m-%d-%H%M")
    out_path = os.path.join(args.results_dir, "%s-v%s%s.json" % (stamp, kit_version(), "-cm" if args.code_mode else ""))
    results = []
    for cid in ids:
        case = load_case(cid)
        # realpath: Windows can hand out 8.3 short names (THUAN~1.QUA) that Claude Code treats as outside the project
        work = os.path.join(os.path.realpath(tempfile.mkdtemp(prefix="iconix-eval-%s-" % cid)), "project")
        try:
            prepare(case, work, install=not args.no_install)
            before = snapshot(work, case["checks"])
            run = run_claude(case, work, args)
            rows = check_case(case, work, run["result"], before)
        except (RuntimeError, OSError) as exc:
            print("SETUP ERROR %s: %s" % (cid, exc), file=sys.stderr)
            return 2
        passed = all(r["ok"] for r in rows) and not run["error"]
        results.append({"id": cid, "title": case["title"], "passed": passed, "error": run["error"],
                        "cost_usd": run["cost_usd"], "turns": run["turns"], "checks": rows,
                        "answer": (run["result"] or "")[-4000:], "denials": run.get("denials", []),
                        "workdir": work if args.keep else None})
        print("%s %s  %s  $%s" % ("PASS" if passed else "FAIL", cid, case["title"], run["cost_usd"]))
        for r in rows:
            if not r["ok"]:
                print("     - %s: %s" % (r["check"], r["detail"]))
        if not args.keep:
            shutil.rmtree(os.path.dirname(work), ignore_errors=True)
    os.makedirs(args.results_dir, exist_ok=True)
    prev = previous_results(args.results_dir, out_path)
    regressions = [r["id"] for r in results if prev.get(r["id"]) and not r["passed"]]
    summary = {"kit_version": kit_version(), "date": stamp, "model": args.model, "code_mode": args.code_mode,
               "passed": sum(r["passed"] for r in results), "total": len(results),
               "cost_usd": round(sum(r["cost_usd"] or 0 for r in results), 4),
               "regressions": regressions, "cases": results}
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1)
    print("\nEvals v%s: %d/%d passed, $%.2f%s -> %s" % (summary["kit_version"], summary["passed"], summary["total"],
          summary["cost_usd"], ("; REGRESSIONS: " + ", ".join(regressions)) if regressions else "", out_path))
    return 0 if summary["passed"] == summary["total"] else 1


if __name__ == "__main__":
    sys.exit(main())
