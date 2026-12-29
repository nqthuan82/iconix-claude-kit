#!/usr/bin/env python3
"""wizard.py — keep the pending-wizard file `.claude/iconix-wizard.md` in step.

The Orchestrator calls this script instead of editing the file by hand, so the file
always states where a wizard is (a trial left it at "Status: open" after its submit had
run). File layout:

    Status: open 2026-12-27
    Branch: feature/UC-003-add-book-to-cart
    Updated: 2026-12-27T14:25
    Context: <one line>
    1. [ ] <summary> → <proposed value>
    2. [x] <summary> → <settled value>

Subcommands (all print JSON of the file after the change)
  open    --context TEXT --item 'summary|value' [--item ...] [--settled-item 'summary|value' ...] [--replace]
              start a wizard; an empty value becomes "(needs your answer)".
              --settled-item adds an item already settled (a Confirmation applied
              under wizard.auto_confirm: low; the user can still change it).
              Exit 1 when a wizard is still open and --replace is not given.
  settle  N|LIST|all [--value V]
              mark item N settled (optionally with a new value); LIST is
              ranges and commas (1-5,8), as in a 'yes 1-5,8' reply; all settles
              every item with a proposed value (a 'all yes' reply) and leaves
              items that still need an answer open. --value needs a single N.
  submit                    Status: submitted <date> (all items must be settled, else exit 1)
  done                      Status: done <date> (after the submitted items were executed)
  discard                   Status: discarded <date>
  show                      print the file as JSON; {"status": "none"} when absent

Branch and Updated: open records the git branch of the checkout; every change stamps
Updated. settle, submit and done exit 1 on another branch (the wizard belongs to the
work on its branch); discard always works. show adds branch_matches and
minutes_since_update so the Orchestrator can warn that another session may own it.

Options: --file P (default <artifact root>/.claude/iconix-wizard.md), --date YYYY-MM-DD.
Exit codes: 0 ok · 1 gate (wizard state does not allow the step) · 2 IO / parse error.
"""

import argparse
import datetime
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common  # noqa: E402

NEEDS = "(needs your answer)"
_ITEM_RE = re.compile(r"^(\d+)\.\s+\[( |x)\]\s+(.*?)\s+→\s+(.*)$")
_STATUS_RE = re.compile(r"^Status:\s*(\w+)\s*(.*)$")
_META_RE = re.compile(r"^(Branch|Updated):\s*(.*)$")


def default_path():
    return os.path.join(_common.artifact_root(), ".claude", "iconix-wizard.md")


def parse(path):
    if not os.path.isfile(path):
        return {"status": "none", "date": "", "context": "", "items": []}
    state = {"status": "unknown", "date": "", "branch": "", "updated": "", "context": "", "items": [], "notes": []}
    with open(path, encoding="utf-8-sig") as fh:
        for line in fh.read().splitlines():
            m = _STATUS_RE.match(line)
            if m and state["status"] == "unknown":
                state["status"], state["date"] = m.group(1).lower(), m.group(2).strip()
                continue
            m = _META_RE.match(line)
            if m:
                state[m.group(1).lower()] = m.group(2).strip()
                continue
            if line.startswith("Context:"):
                state["context"] = line[len("Context:"):].strip()
                continue
            m = _ITEM_RE.match(line)
            if m:
                state["items"].append({"n": int(m.group(1)), "settled": m.group(2) == "x",
                                       "summary": m.group(3), "value": m.group(4)})
            elif line.strip():
                state["notes"].append(line)
    return state


def render(state):
    lines = ["Status: %s %s" % (state["status"], state["date"]) if state["date"] else "Status: %s" % state["status"]]
    for key in ("branch", "updated"):
        if state.get(key):
            lines.append("%s: %s" % (key.capitalize(), state[key]))
    if state.get("context"):
        lines.append("Context: " + state["context"])
    for it in state["items"]:
        lines.append("%d. [%s] %s → %s" % (it["n"], "x" if it["settled"] else " ", it["summary"], it["value"]))
    lines.extend(state.get("notes", []))
    return "\n".join(lines) + "\n"


def save(path, state):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render(state))


def current_branch(path):
    """The checked-out branch of the checkout that holds the wizard file; '' outside git."""
    folder = os.path.dirname(os.path.abspath(path))
    while not os.path.isdir(folder):
        folder = os.path.dirname(folder)
    try:
        res = subprocess.run(["git", "-C", folder, "branch", "--show-current"], stdin=subprocess.DEVNULL,
                             capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return ""
    return res.stdout.strip() if res.returncode == 0 else ""


def now():
    return datetime.datetime.now().isoformat(timespec="minutes")


def annotate(state, branch):
    """Add branch_matches and minutes_since_update for show/emit."""
    out = dict(state)
    if state.get("branch") and branch:
        out["branch_matches"] = state["branch"] == branch
        out["current_branch"] = branch
    try:
        delta = datetime.datetime.now() - datetime.datetime.fromisoformat(state.get("updated", ""))
        out["minutes_since_update"] = int(delta.total_seconds() // 60)
    except ValueError:
        pass
    return out


def targets(spec, items):
    """Item numbers for 'all', 'N' or '1-5,8'; also whether it was 'all'."""
    if spec.strip().lower() == "all":
        return [it["n"] for it in items], True
    numbers = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        m = re.fullmatch(r"(\d+)(?:\s*-\s*(\d+))?", part)
        if not m or int(m.group(2) or m.group(1)) < int(m.group(1)):
            _common.die("bad item list: %s (use N, 1-5,8 or all)" % spec)
        numbers.extend(range(int(m.group(1)), int(m.group(2) or m.group(1)) + 1))
    if not numbers:
        _common.die("bad item list: %s (use N, 1-5,8 or all)" % spec)
    return numbers, False


def gate(message, state):
    out = dict(state)
    out["error"] = message
    _common.emit(out)
    return _common.EXIT_GATE


def main(argv=None):
    parser = argparse.ArgumentParser(description="Keep .claude/iconix-wizard.md in step.")
    parser.add_argument("--file")
    parser.add_argument("--date")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_open = sub.add_parser("open")
    p_open.add_argument("--context", default="")
    p_open.add_argument("--item", action="append", default=[])
    p_open.add_argument("--settled-item", action="append", default=[])
    p_open.add_argument("--replace", action="store_true")
    p_settle = sub.add_parser("settle")
    p_settle.add_argument("n")
    p_settle.add_argument("--value")
    for name in ("submit", "done", "discard", "show"):
        sub.add_parser(name)
    args = parser.parse_args(argv)

    path = args.file or default_path()
    today = args.date or datetime.date.today().isoformat()
    state = parse(path)
    branch = current_branch(path)

    if args.cmd == "show":
        _common.emit(annotate(state, branch))
        return _common.EXIT_OK

    if args.cmd in ("settle", "submit", "done") and state.get("branch") and branch and state["branch"] != branch:
        return gate("the wizard belongs to branch %s; you are on %s: switch back to %s, or discard it "
                    "(wizard.py discard) once its answers are recorded elsewhere" % (state["branch"], branch, state["branch"]), state)

    if args.cmd == "open":
        if state["status"] == "open" and not args.replace:
            return gate("a wizard is still open: resume it, discard it, or pass --replace", state)
        raw_items = [(r, False) for r in args.item] + [(r, True) for r in args.settled_item]
        if not raw_items:
            _common.die("open needs at least one --item 'summary|value'")
        items = []
        for i, (raw, settled) in enumerate(raw_items, 1):
            summary, _, value = raw.partition("|")
            if not summary.strip():
                _common.die("item %d has no summary" % i)
            if settled and not value.strip():
                _common.die("settled item %d needs a value" % i)
            items.append({"n": i, "settled": settled, "summary": summary.strip(), "value": value.strip() or NEEDS})
        state = {"status": "open", "date": today, "branch": branch, "updated": "", "context": args.context.strip(),
                 "items": items, "notes": []}
    elif state["status"] == "none":
        return gate("no wizard file", state)
    elif args.cmd == "settle":
        if state["status"] != "open":
            return gate("the wizard is %s, not open" % state["status"], state)
        numbers, every = targets(args.n, state["items"])
        if args.value is not None and len(numbers) != 1:
            _common.die("--value needs a single item number")
        by_n = {it["n"]: it for it in state["items"]}
        missing = [n for n in numbers if n not in by_n]
        if missing:
            _common.die("no item %s" % ", ".join(map(str, missing)))
        if args.value is not None:
            by_n[numbers[0]]["value"] = args.value.strip()
        empty = [n for n in numbers if by_n[n]["value"] == NEEDS]
        if empty and not every:
            return gate("item %s has no value yet: pass --value" % ", ".join(map(str, empty)), state)
        for n in numbers:
            if by_n[n]["value"] != NEEDS:
                by_n[n]["settled"] = True
    elif args.cmd == "submit":
        if state["status"] != "open":
            return gate("the wizard is %s, not open" % state["status"], state)
        unsettled = [it["n"] for it in state["items"] if not it["settled"]]
        if unsettled:
            return gate("items not settled: %s" % ", ".join(map(str, unsettled)), state)
        state["status"], state["date"] = "submitted", today
    elif args.cmd == "done":
        if state["status"] not in ("submitted", "open"):
            return gate("the wizard is %s" % state["status"], state)
        state["status"], state["date"] = "done", today
    elif args.cmd == "discard":
        state["status"], state["date"] = "discarded", today

    state["updated"] = now()
    save(path, state)
    _common.emit(annotate(parse(path), branch))
    return _common.EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
