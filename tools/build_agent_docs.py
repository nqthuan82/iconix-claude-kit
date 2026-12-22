#!/usr/bin/env python3
"""Embed the agent definitions and their Vietnamese translations into
docs/iconix-state-machine.html ("Danh mục agent" pages).

Kit-maintenance tool: lives in tools/, not scripts/, so iconix-init never
installs it into user projects. Stdlib only.

Each translation docs/vi/agents/<name>.md starts with a stamp line
    <!-- vi-source: agents/<name>.md sha256=<hex> -->
holding the hash of the English source it was translated from (line endings
normalised to LF). A changed source with an old stamp is "stale".

Usage:
    python tools/build_agent_docs.py            # embed into the HTML
    python tools/build_agent_docs.py --stamp NAME [NAME ...]   # (re)stamp translations
    python tools/build_agent_docs.py --check    # report stale / missing / HTML out of date
    python tools/build_agent_docs.py --check --strict   # same, exit 1 on any finding
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BEGIN = '<script type="application/json" id="agent-docs">'
END = "</script>"
STAMP_RE = re.compile(r"^<!-- vi-source: (\S+) sha256=([0-9a-f]{64}) -->\n")


def read_lf(path: Path) -> str:
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n")


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def frontmatter(text: str) -> dict:
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    out = {}
    if m:
        for line in m.group(1).split("\n"):
            k, sep, v = line.partition(":")
            if sep and not line.startswith(" "):
                out[k.strip()] = v.strip().strip('"')
    return out


def collect(root: Path) -> tuple[list[dict], list[str]]:
    docs, findings = [], []
    for src in sorted((root / "agents").glob("*.md")):
        en = read_lf(src)
        fm = frontmatter(en)
        name = src.stem
        vi_path = root / "docs" / "vi" / "agents" / src.name
        vi, state = None, "missing"
        if vi_path.exists():
            raw = read_lf(vi_path)
            m = STAMP_RE.match(raw)
            if not m:
                state = "unstamped"
                vi = raw
            else:
                vi = raw[m.end():]
                state = "current" if m.group(2) == sha(en) else "stale"
        if state != "current":
            findings.append(f"{name}: translation {state}")
        docs.append({
            "name": name,
            "file": f"agents/{src.name}",
            "model": fm.get("model", ""),
            "tools": fm.get("tools", ""),
            "description": fm.get("description", ""),
            "en": en,
            "vi": vi,
            "state": state,
        })
    return docs, findings


def payload(docs: list[dict]) -> str:
    # "</" must not appear inside a <script> element.
    return json.dumps(docs, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def splice(html: str, data: str) -> str:
    i = html.find(BEGIN)
    if i < 0:
        raise SystemExit(f"marker {BEGIN!r} not found in the HTML")
    j = html.find(END, i + len(BEGIN))
    return html[: i + len(BEGIN)] + data + html[j:]


def embedded(html: str) -> str | None:
    i = html.find(BEGIN)
    if i < 0:
        return None
    j = html.find(END, i + len(BEGIN))
    return html[i + len(BEGIN): j]


def stamp(root: Path, names: list[str]) -> None:
    for name in names:
        name = name.removesuffix(".md")
        src = root / "agents" / f"{name}.md"
        vi_path = root / "docs" / "vi" / "agents" / f"{name}.md"
        if not src.exists() or not vi_path.exists():
            raise SystemExit(f"{name}: source or translation missing")
        raw = read_lf(vi_path)
        m = STAMP_RE.match(raw)
        body = raw[m.end():] if m else raw
        line = f"<!-- vi-source: agents/{name}.md sha256={sha(read_lf(src))} -->\n"
        vi_path.write_bytes((line + body).encode("utf-8"))
        print(f"stamped {name}")


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--stamp", nargs="+", metavar="NAME")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--html", default="docs/iconix-state-machine.html")
    a = ap.parse_args(argv)
    if a.stamp:
        stamp(root, a.stamp)
        return 0
    html_path = root / a.html
    html = read_lf(html_path)
    docs, findings = collect(root)
    data = payload(docs)
    if a.check:
        if embedded(html) != data:
            findings.append(f"{a.html}: embedded agent docs out of date (run tools/build_agent_docs.py)")
        for f in findings:
            print(f"::warning::{f}")
        if not findings:
            print("agent docs: all translations current, HTML up to date")
        return 1 if (findings and a.strict) else 0
    html_path.write_bytes(splice(html, data).encode("utf-8"))
    print(f"embedded {len(docs)} agents into {a.html}")
    for f in findings:
        print(f"warning: {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
