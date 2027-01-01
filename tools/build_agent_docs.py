#!/usr/bin/env python3
"""Embed the agent and command definitions and their Vietnamese translations
into docs/iconix-state-machine.html ("Danh mục agent" / "Danh mục command" pages).

Kit-maintenance tool: lives in tools/, not scripts/, so iconix-init never
installs it into user projects. Stdlib only.

Each translation docs/vi/<kind>/<name>.md (kind = agents or commands) starts
with a stamp line
    <!-- vi-source: <kind>/<name>.md sha256=<hex> -->
holding the hash of the English source it was translated from (line endings
normalised to LF). A changed source with an old stamp is "stale".

The page's own text (diagram panels, catalogues, UI) lives in
docs/i18n/state-machine.en.json (source, key -> string) and
docs/i18n/state-machine.vi.json (key -> {"src": <first 12 hex of sha256 of the
English string>, "text": <Vietnamese>}). A changed English string with an old
"src" is "stale".

Usage:
    python tools/build_agent_docs.py            # embed into the HTML
    python tools/build_agent_docs.py --stamp NAME [NAME ...]   # (re)stamp translations;
                                    # NAME = agent name, or commands/<name> for a command
    python tools/build_agent_docs.py --check    # report stale / missing / HTML out of date,
                                                # and an HTML header version != newest CHANGELOG entry
    python tools/build_agent_docs.py --check --strict   # same, exit 1 on any finding
    python tools/build_agent_docs.py --stamp-i18n KEY [KEY ...]   # mark Vietnamese page strings current
                                                                  # (KEY may be a prefix ending in '*', or 'all')
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KINDS = {"agents": "agent-docs", "commands": "command-docs"}
END = "</script>"
def begin(kind: str) -> str:
    return f'<script type="application/json" id="{KINDS[kind]}">'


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


def arg_hint(raw: str) -> str:
    """An argument-hint value without the trailing '# …' note (frontmatter() keeps it when the value is quoted)."""
    m = re.match(r'([^"]*)"', raw)  # a value written "...": the part before the closing quote
    return (m.group(1) if m else raw.split("  #")[0]).strip()


def collect(root: Path, kind: str = "agents") -> tuple[list[dict], list[str]]:
    docs, findings = [], []
    for src in sorted((root / kind).glob("*.md")):
        en = read_lf(src)
        fm = frontmatter(en)
        name = src.stem
        vi_path = root / "docs" / "vi" / kind / src.name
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
            findings.append(f"{kind}/{name}: translation {state}")
        docs.append({
            "name": name,
            "file": f"{kind}/{src.name}",
            "model": fm.get("model", ""),
            "args": arg_hint(fm.get("argument-hint", "")),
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


def splice(html: str, data: str, kind: str = "agents") -> str:
    b = begin(kind)
    i = html.find(b)
    if i < 0:
        raise SystemExit(f"marker {b!r} not found in the HTML")
    j = html.find(END, i + len(b))
    return html[: i + len(b)] + data + html[j:]


def embedded(html: str, kind: str = "agents") -> str | None:
    b = begin(kind)
    i = html.find(b)
    if i < 0:
        return None
    j = html.find(END, i + len(b))
    return html[i + len(b): j]


def version_finding(root: Path, html: str, html_name: str) -> str | None:
    """Header 'iconix-kit vX.Y.Z' must equal the newest '## [X.Y.Z]' in CHANGELOG.md.

    A coarse signal that the page's hand-written parts were reviewed for the
    current release (CLAUDE.md, "Keeping README and state machine in sync" item 4).
    """
    log = root / "CHANGELOG.md"
    if not log.exists():
        return None
    latest = re.search(r"^## \[(\d+\.\d+\.\d+)\]", read_lf(log), re.M)
    shown = re.search(r"iconix-kit v(\d+\.\d+\.\d+)", html)
    if not latest:
        return None
    if not shown:
        return f"{html_name}: no 'iconix-kit vX.Y.Z' header version found"
    if shown.group(1) != latest.group(1):
        return (f"{html_name}: header says v{shown.group(1)} but CHANGELOG's newest entry is "
                f"{latest.group(1)}; review the page's hand-written parts and update the header")
    return None


I18N_DIR = Path("docs") / "i18n"
I18N_IDS = {"en": "i18n-en", "vi": "i18n-vi"}


def short_sha(text: str) -> str:
    return sha(text)[:12]


def load_i18n(root: Path) -> tuple[dict, dict] | None:
    en_p = root / I18N_DIR / "state-machine.en.json"
    vi_p = root / I18N_DIR / "state-machine.vi.json"
    if not en_p.exists():
        return None
    en = json.loads(read_lf(en_p))
    vi = json.loads(read_lf(vi_p)) if vi_p.exists() else {}
    return en, vi


def i18n_findings(en: dict, vi: dict, html: str) -> list[str]:
    out = []
    for k, v in en.items():
        e = vi.get(k)
        if not isinstance(e, dict) or not isinstance(e.get("text"), str):
            out.append(f"i18n {k}: Vietnamese missing")
        elif e.get("src") != short_sha(v):
            out.append(f"i18n {k}: Vietnamese stale (English changed)")
    out += [f"i18n {k}: Vietnamese key has no English source" for k in vi if k not in en]
    for k in sorted(set(re.findall(r"""\bT\('([\w.-]+)'""", html)) | set(re.findall(r'data-ta?="([\w.-]+)"', html))):
        if k not in en:
            out.append(f"i18n {k}: used in the HTML but missing from state-machine.en.json")
    return out


def config_switches(text: str) -> list[str]:
    """Dotted names of every `enabled:` switch in iconix.config.yaml, e.g. security.enabled."""
    out, stack = [], []
    for line in text.split("\n"):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^( *)([A-Za-z_][\w-]*):(.*)$", line)
        if not m:
            continue
        ind, key, rest = len(m.group(1)), m.group(2), m.group(3).split("#")[0].strip()
        while stack and stack[-1][0] >= ind:
            stack.pop()
        if key == "enabled" and stack:
            out.append(".".join(k for _, k in stack) + ".enabled")
        if rest == "":
            stack.append((ind, key))
    return out


def artifact_dirs(body: str) -> list[str]:
    """Top folders of the paths an agent lists under '# Artifacts you produce'."""
    m = re.search(r"^# Artifacts you produce\s*$(.*?)(?=^# )", body, re.M | re.S)
    if not m:
        return []
    dirs = []
    for p in re.findall(r"^\s*- `([^`\s]+/[^`\s]*)`", m.group(1), re.M):
        top = p.split("/")[0]
        if re.fullmatch(r"[a-z][a-z0-9_-]*", top) and top != "templates" and top not in dirs:
            dirs.append(top)
    return dirs


def coverage_findings(root: Path, en: dict, html: str) -> list[str]:
    """Page panels that miss an agent's artifact folder or a config pack switch (warn only)."""
    out = []
    m = re.search(r"AGMAP=(\{.*?\});", html)
    agmap = json.loads(m.group(1).replace("'", '"')) if m else {}
    for name, states in agmap.items():
        p = root / "agents" / f"{name}.md"
        if not p.exists():
            continue
        text = " ".join(en.get(f"ST.{s}.html", "") for s in states)
        for d in artifact_dirs(read_lf(p)):
            if f"{d}/" not in text:
                out.append(f"page {name}: writes {d}/ but its states ({', '.join(states)}) do not mention it")
    cfg = root / "templates" / "iconix.config.yaml"
    if cfg.exists():
        everything = " ".join(v for v in en.values() if isinstance(v, str))
        for sw in config_switches(read_lf(cfg)):
            if sw not in everything:
                out.append(f"page: config switch {sw} is not mentioned in any page string")
    return out


def i18n_payload(d: dict) -> str:
    return json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def splice_id(html: str, el_id: str, data: str) -> str:
    b = f'<script type="application/json" id="{el_id}">'
    i = html.find(b)
    if i < 0:
        raise SystemExit(f"marker {b!r} not found in the HTML")
    j = html.find(END, i + len(b))
    return html[: i + len(b)] + data + html[j:]


def embedded_id(html: str, el_id: str) -> str | None:
    b = f'<script type="application/json" id="{el_id}">'
    i = html.find(b)
    return None if i < 0 else html[i + len(b): html.find(END, i + len(b))]


def stamp_i18n(root: Path, keys: list[str]) -> None:
    loaded = load_i18n(root)
    if not loaded:
        raise SystemExit("docs/i18n/state-machine.en.json not found")
    en, vi = loaded
    sel = set()
    for k in keys:
        if k == "all":
            sel |= set(en)
        elif k.endswith("*"):
            sel |= {x for x in en if x.startswith(k[:-1])}
        elif k in en:
            sel.add(k)
        else:
            raise SystemExit(f"i18n {k}: no such English key")
    for k in sorted(sel):
        e = vi.get(k)
        if not isinstance(e, dict) or not isinstance(e.get("text"), str):
            raise SystemExit(f"i18n {k}: no Vietnamese text to stamp")
        e["src"] = short_sha(en[k])
    p = root / I18N_DIR / "state-machine.vi.json"
    p.write_bytes((json.dumps(vi, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    print(f"stamped {len(sel)} i18n keys")


def stamp(root: Path, names: list[str]) -> None:
    for name in names:
        kind, _, name = name.removesuffix(".md").rpartition("/")
        kind = kind or "agents"
        if kind not in KINDS:
            raise SystemExit(f"{kind}/{name}: kind must be agents or commands")
        src = root / kind / f"{name}.md"
        vi_path = root / "docs" / "vi" / kind / f"{name}.md"
        if not src.exists() or not vi_path.exists():
            raise SystemExit(f"{kind}/{name}: source or translation missing")
        raw = read_lf(vi_path)
        m = STAMP_RE.match(raw)
        body = raw[m.end():] if m else raw
        line = f"<!-- vi-source: {kind}/{name}.md sha256={sha(read_lf(src))} -->\n"
        vi_path.write_bytes((line + body).encode("utf-8"))
        print(f"stamped {kind}/{name}")


CMD_LINE_RE = re.compile(r"^(\s*\w+:\{n:'/iconix-([\w-]+)')(,a:'(?:[^'\\]|\\.)*')?", re.M)


def command_args(root: Path, html: str) -> str:
    """Set each command's syntax line (a:'...' in the page's CMD table) from its argument-hint."""
    def hint(name: str) -> str:
        path = root / "commands" / f"iconix-{name}.md"
        raw = frontmatter(read_lf(path)).get("argument-hint", "") if path.is_file() else ""
        return arg_hint(raw).replace("\\", "\\\\").replace("'", "\\'")

    return CMD_LINE_RE.sub(lambda m: "%s,a:'%s'" % (m.group(1), hint(m.group(2))), html)


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--stamp", nargs="+", metavar="NAME")
    ap.add_argument("--stamp-i18n", nargs="+", metavar="KEY")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--html", default="docs/iconix-state-machine.html")
    a = ap.parse_args(argv)
    if a.stamp:
        stamp(root, a.stamp)
        return 0
    if a.stamp_i18n:
        stamp_i18n(root, a.stamp_i18n)
        return 0
    html_path = root / a.html
    html = read_lf(html_path)
    findings, counts = [], {}
    for kind in KINDS:
        if not (root / kind).is_dir():
            continue
        docs, kf = collect(root, kind)
        findings += kf
        data = payload(docs)
        counts[kind] = len(docs)
        if a.check:
            if embedded(html, kind) != data:
                findings.append(f"{a.html}: embedded {kind} docs out of date (run tools/build_agent_docs.py)")
        else:
            html = splice(html, data, kind)
    loaded = load_i18n(root)
    if loaded:
        en, vi = loaded
        findings += i18n_findings(en, vi, html)
        findings += coverage_findings(root, en, html)
        for lang, d in (("en", en), ("vi", vi)):
            data = i18n_payload(d)
            if a.check:
                if embedded_id(html, I18N_IDS[lang]) != data:
                    findings.append(f"{a.html}: embedded {lang} page strings out of date (run tools/build_agent_docs.py)")
            else:
                html = splice_id(html, I18N_IDS[lang], data)
        counts["page strings"] = len(en)
    synced = command_args(root, html)
    if a.check and synced != html:
        findings.append(f"{a.html}: command syntax lines differ from argument-hint in commands/ (run tools/build_agent_docs.py)")
    html = synced
    if a.check:
        vf = version_finding(root, html, a.html)
        if vf:
            findings.append(vf)
        for f in findings:
            print(f"::warning::{f}")
        if not findings:
            print("agent/command docs and page strings: all translations current, HTML up to date")
        return 1 if (findings and a.strict) else 0
    html_path.write_bytes(html.encode("utf-8"))
    print("embedded " + ", ".join(f"{n} {k}" for k, n in counts.items()) + f" into {a.html}")
    for f in findings:
        print(f"warning: {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
