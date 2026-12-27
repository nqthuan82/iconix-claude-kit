#!/usr/bin/env python3
"""ids.py — allocate permanent ICONIX IDs from ids.registry.md (never reuse).

Replaces the model-driven "read the registry, find the highest ID, add one" step in
`iconix-traceability.md` and is imported by `promote.py` to batch-allocate IDs for a
run of DRAFT promotions.

ID format: `<PREFIX>-<TYPE>-<NNN>` (TYPE ∈ REQ/UC/RB/SD/TC/ADR), zero-padded to 3
digits; CLS is not allocated (a class is `<PREFIX>-CLS-<ClassName>`), PREFIX from `project.prefix` in iconix.config.yaml. Allocation is **highest + 1
per type** — gaps left by deleted IDs are never refilled, so a retired ID is never
reissued.

Subcommands
  next   --type UC [--type RB ...] [--registry P] [--config P]
             → JSON {"UC": "PRJ-UC-007", "RB": "PRJ-RB-004", ...}
  append --registry P --row 'ID|slug|path|note'
             → append one ledger row, creating the file + header if absent

Exit codes: 0 ok · 2 IO / parse error.
"""

import argparse
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common  # noqa: E402

REGISTRY_HEADER = (
    "# ID Registry\n"
    "\n"
    "Canonical ledger of issued ICONIX IDs. IDs are **never reused**, even after a\n"
    "deletion — allocation is always highest-seen + 1 per type. Maintained by the\n"
    "Traceability agent and `.claude/scripts/ids.py` / `promote.py`.\n"
    "\n"
    "| ID | Slug | Path | Note |\n"
    "|---|---|---|---|\n"
)


def scan_registry(registry_path):
    """Return {TYPE: highest_int_seen} parsed from the registry's ID column.

    Only the ID column of pipe-table rows is inspected (via a full-cell match), so an
    ID appearing in a free-text Note cell — e.g. "promoted from UC-DRAFT-001" — is not
    miscounted. A missing registry yields an empty map (everything starts at 001).
    """
    if not registry_path or not os.path.isfile(registry_path):
        return {}
    with open(registry_path, encoding="utf-8-sig") as fh:
        return scan_registry_text(fh.read())


def scan_registry_text(text, highest=None):
    """{TYPE: highest_int_seen} from registry text, merged into `highest`."""
    highest = {} if highest is None else highest
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.split("|")]
        body = cells[1:]  # drop the empty cell before the leading pipe
        # Read the ID *column* (first cell), matching read_rows — NOT the first
        # non-empty cell, which on a blank-ID row would wrongly match a slug/note.
        id_cell = body[0] if body else ""
        match = _common.ID_RE.fullmatch(id_cell)
        if not match:
            continue
        typ = match.group(2).upper()
        num = int(match.group(3))
        if num > highest.get(typ, 0):
            highest[typ] = num
    return highest


def read_rows(registry_path):
    """Return [{'id','slug','path','note'}] for each valid ledger row.

    Used by promote.py / migration_preflight.py to know which slugs are already
    promoted. Rows whose first non-empty cell is not a valid ID are skipped (headers,
    separators).
    """
    rows = []
    if not registry_path or not os.path.isfile(registry_path):
        return rows
    with open(registry_path, encoding="utf-8-sig") as fh:
        for line in fh:
            if not line.strip().startswith("|"):
                continue
            cells = [c.strip() for c in line.split("|")]
            cells = [c for c in cells]  # keep positions; leading/trailing '' from split
            body = cells[1:]  # drop the empty cell before the first pipe
            if not body or not _common.ID_RE.fullmatch(body[0]):
                continue
            rows.append({
                "id": body[0],
                "slug": body[1] if len(body) > 1 else "",
                "path": body[2] if len(body) > 2 else "",
                "note": body[3] if len(body) > 3 else "",
            })
    return rows


def _git(args, cwd):
    try:
        out = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL,
                             encoding="utf-8", errors="replace", timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout if out.returncode == 0 else None


def scan_other_branches(registry_path, highest):
    """Merge the registry of every branch and worktree into `highest`; return sources read."""
    sources = []
    reg = os.path.abspath(registry_path)
    cwd = os.path.dirname(reg)
    if not os.path.isdir(cwd):
        return sources
    top = _git(["rev-parse", "--show-toplevel"], cwd)
    if not top:
        return sources
    top = os.path.normpath(top.strip())
    rel = os.path.relpath(reg, top).replace(os.sep, "/")
    if rel.startswith(".."):
        return sources
    refs = _git(["for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes"], top) or ""
    for ref in refs.split():
        if ref.endswith("/HEAD"):
            continue
        text = _git(["show", "%s:%s" % (ref, rel)], top)
        if text:
            scan_registry_text(text, highest)
            sources.append(ref)
    wts = _git(["worktree", "list", "--porcelain"], top) or ""
    for line in wts.splitlines():
        if line.startswith("worktree "):
            path = os.path.join(line[len("worktree "):].strip(), rel)
            if os.path.isfile(path) and os.path.normpath(path) != os.path.normpath(reg):
                with open(path, encoding="utf-8-sig") as fh:
                    scan_registry_text(fh.read(), highest)
                sources.append("worktree:" + line[len("worktree "):].strip())
    return sources


def format_id(prefix, typ, number):
    """`PRJ-UC-007` (or `UC-007` when the project has no prefix)."""
    body = f"{typ.upper()}-{number:03d}"
    return f"{prefix}-{body}" if prefix else body


def next_ids(types, registry_path, prefix, across_branches=False, sources=None):
    """Allocate one id per requested type as a {TYPE: id} dict (highest + 1)."""
    highest = scan_registry(registry_path)
    if across_branches:
        found = scan_other_branches(registry_path, highest)
        if sources is not None:
            sources.extend(found)
    out = {}
    for typ in types:
        key = typ.upper()
        out[key] = format_id(prefix, key, highest.get(key, 0) + 1)
    return out


def cmd_next(args):
    registry = args.registry or os.path.join(_common.artifact_root(args.config), "ids.registry.md")
    prefix = _common.get_prefix(args.config)
    types = []
    for typ in args.type:
        key = typ.upper()
        if key == "CLS":
            _common.die("ids: CLS is not allocated; a class ID is its class-model name, <PREFIX>-CLS-<ClassName>")
        if key not in _common.NUMBERED_TYPES:
            _common.die(f"ids: unknown type '{typ}' (expected one of {', '.join(_common.NUMBERED_TYPES)})")
        if key not in types:
            types.append(key)
    sources = []
    out = next_ids(types, registry, prefix, across_branches=not args.this_branch_only, sources=sources)
    if args.sources:
        out["_sources"] = sources
    _common.emit(out)
    return _common.EXIT_OK


def _ledger_end(lines):
    """Index just after the last row of the ledger table (the table whose
    header starts with `| ID |`), so a section written after the table
    (e.g. `## Notes`) stays below the ledger. None when no ledger header."""
    for i, line in enumerate(lines):
        if line.lstrip().startswith("| ID |"):
            j = i + 1
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                j += 1
            return j
    return None


def cmd_append(args):
    parts = [p.strip() for p in args.row.split("|")]
    while len(parts) < 4:
        parts.append("")
    ident, slug, path, note = parts[0], parts[1], parts[2], parts[3]
    if not ident:
        _common.die("ids: --row must start with an ID (ID|slug|path|note)")
    new_file = not os.path.isfile(args.registry)
    os.makedirs(os.path.dirname(os.path.abspath(args.registry)) or ".", exist_ok=True)
    row = f"| {ident} | {slug} | {path} | {note} |\n"
    if new_file:
        with open(args.registry, "w", encoding="utf-8") as fh:
            fh.write(REGISTRY_HEADER + row)
    else:
        with open(args.registry, encoding="utf-8") as fh:
            lines = fh.readlines()
        at = _ledger_end(lines)
        if at is None:
            if lines and not lines[-1].endswith("\n"):
                lines[-1] += "\n"
            lines.append(row)
        else:
            lines.insert(at, row)
        with open(args.registry, "w", encoding="utf-8") as fh:
            fh.writelines(lines)
    _common.emit({"appended": ident, "registry": args.registry, "created": new_file})
    return _common.EXIT_OK


def build_parser():
    parser = argparse.ArgumentParser(description="ICONIX ID allocator")
    sub = parser.add_subparsers(dest="command", required=True)

    p_next = sub.add_parser("next", help="allocate the next ID per type")
    p_next.add_argument("--type", action="append", required=True, metavar="TYPE")
    p_next.add_argument("--registry", default=None)
    p_next.add_argument("--config", default=None)
    p_next.add_argument("--this-branch-only", action="store_true")
    p_next.add_argument("--sources", action="store_true")
    p_next.set_defaults(func=cmd_next)

    p_append = sub.add_parser("append", help="append a ledger row")
    p_append.add_argument("--registry", required=True)
    p_append.add_argument("--row", required=True, metavar="ID|slug|path|note")
    p_append.set_defaults(func=cmd_append)

    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
