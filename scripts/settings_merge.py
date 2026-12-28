#!/usr/bin/env python3
"""Add the kit's recommended permissions to the project's .claude/settings.json.

Called by iconix-init after the config is seeded (backlog F2). Additive only: it adds
missing allow and deny rules and never removes or reorders anything already there, so a
team's own rules and a re-run are safe. Allow rules cover the kit's safe inner loop
(the .claude/scripts helpers, the traceability validator, read-only git, the PlantUML
syntax check, the stack's build and test commands); deny rules keep secrets out of reach.

Usage
    python3 .claude/scripts/settings_merge.py [--settings .claude/settings.json]
                                              [--language csharp] [--config PATH] [--dry-run]

    --language  stack for the build/test rules; default stack.language from the config

Output JSON
    {"settings", "created", "language", "added_allow": [...], "added_deny": [...]}

Exit codes: 0 ok · 2 IO error or settings.json that is not valid JSON (left untouched).
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common  # noqa: E402

SCHEMA = "https://json.schemastore.org/claude-code-settings.json"

COMMON_ALLOW = [
    "Bash(python3 .claude/scripts/*)",
    "Bash(python .claude/scripts/*)",
    "Bash(bash .ci/validate-traceability.sh *)",
    "Bash(git status *)",
    "Bash(git log *)",
    "Bash(git diff *)",
    "Bash(git show *)",
    "Bash(git branch --show-current)",
    "Bash(git rev-parse *)",
    "Bash(git ls-files *)",
    "Bash(git worktree list *)",
    "Bash(plantuml -checkonly *)",
]

LANGUAGE_ALLOW = {
    "csharp": ["Bash(dotnet restore *)", "Bash(dotnet build *)", "Bash(dotnet test *)",
               "Bash(dotnet format --verify-no-changes *)"],
    "java": ["Bash(mvn test *)", "Bash(mvn verify *)", "Bash(./mvnw test *)", "Bash(./mvnw verify *)",
             "Bash(gradle test *)", "Bash(gradle build *)", "Bash(./gradlew test *)", "Bash(./gradlew build *)"],
    "python": ["Bash(pytest *)", "Bash(python -m pytest *)", "Bash(python3 -m pytest *)", "Bash(ruff check *)"],
    "typescript": ["Bash(npm test *)", "Bash(npm run test *)", "Bash(npm run build *)", "Bash(npm run lint *)",
                   "Bash(npx tsc --noEmit *)"],
    "go": ["Bash(go build *)", "Bash(go test *)", "Bash(go vet *)"],
}
LANGUAGE_ALLOW["javascript"] = LANGUAGE_ALLOW["typescript"]

DENY = [
    "Read(./.env)",
    "Read(./.env.*)",
    "Read(./**/*.pem)",
    "Read(./**/*.key)",
    "Read(./**/*.pfx)",
]


def merge(settings, language):
    perms = settings.setdefault("permissions", {})
    if not isinstance(perms, dict):
        raise ValueError("permissions is not an object")
    added = {}
    for kind, wanted in (("allow", COMMON_ALLOW + LANGUAGE_ALLOW.get(language, [])), ("deny", DENY)):
        rules = perms.setdefault(kind, [])
        if not isinstance(rules, list):
            raise ValueError("permissions.%s is not a list" % kind)
        new = [r for r in wanted if r not in rules]
        rules.extend(new)
        added[kind] = new
    return added


def main(argv=None):
    parser = argparse.ArgumentParser(description="Add the kit's recommended permissions to .claude/settings.json.")
    parser.add_argument("--settings", default=os.path.join(".claude", "settings.json"))
    parser.add_argument("--language")
    parser.add_argument("--config")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    language = (args.language or _common.config_value("stack", "language", args.config or _common.find_config())).lower()
    created = not os.path.isfile(args.settings)
    settings = {"$schema": SCHEMA}
    if not created:
        try:
            with open(args.settings, encoding="utf-8-sig") as fh:
                settings = json.load(fh)
        except (OSError, ValueError) as exc:
            _common.die("cannot read %s (left untouched): %s" % (args.settings, exc))
        if not isinstance(settings, dict):
            _common.die("%s is not a JSON object (left untouched)" % args.settings)
    try:
        added = merge(settings, language)
    except ValueError as exc:
        _common.die("%s: %s (left untouched)" % (args.settings, exc))
    if not args.dry_run and (created or added["allow"] or added["deny"]):
        parent = os.path.dirname(args.settings)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(args.settings, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(settings, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
    _common.emit({"settings": args.settings, "created": created, "language": language,
                  "added_allow": added["allow"], "added_deny": added["deny"]})
    return _common.EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
