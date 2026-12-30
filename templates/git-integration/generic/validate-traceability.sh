#!/usr/bin/env bash
# validate-traceability.sh — provider-agnostic ICONIX traceability gate.
#
# Run this in any CI (GitHub Actions, Azure Pipelines, GitLab CI,
# Bitbucket Pipelines, plain Jenkins, etc.) as a merge-gate check.
#
# What it checks:
#   1. Every source/test code file has a `Traceability:` comment in its first 30 lines.
#      Only code files are checked (see SOURCE_EXT_RE); project, config and data files
#      (.csproj, .json, .yaml, ...) are skipped. Paths matching a glob in .traceignore
#      (one per line, # for comments) are skipped too.
#   2. Every cited UC-XXX / RB-XXX / SD-XXX / REQ-XXX / TC-XXX ID exists in the
#      corresponding artifact folder; every cited <PREFIX>-CLS-<ClassName> is
#      declared in class-model/*.puml.
#   3. No file references an ID that's been deleted or renamed.
#   4. Every changed container-mapping/*.md file has a non-empty "Effective stack"
#      column on every data row (M2 blocker per Traceability check #16).
#      (Check 4 is skipped in --full-scan mode; it is PR-specific.)
#   5. Every BR-NNN cited in an ADR Context section resolves to an entry in
#      docs/business-rules.md (M2 blocker per Traceability check #17).
#      Skipped silently when docs/business-rules.md does not exist.
#   6. No approved artifact (UC, RB, REQ, a rule or NFR entry a UC applies, after M2;
#      SD after M3; Accepted ADR) changed
#      after its approval outside a change flow, for example in an editor outside
#      Claude Code (.claude/scripts/gate_guard.py --check). Diff mode only; skipped
#      when Python or gate_guard.py is absent or ICONIX_CONFIG_PATH points elsewhere.
#
# Usage:
#   validate-traceability.sh [--full-scan] [<base-ref>] [<head-ref>]
#
#   ICONIX_INCLUDE_STAGED=1  (diff mode) also check the files staged for the next commit;
#                     the kit's commit hook (gate_guard.py) sets it and passes the integration branch.
#   --full-scan       Scan all files under src/ and tests/: tracked, plus untracked files
#                     not ignored by .gitignore (git ls-files --cached --others --exclude-standard),
#                     not just files changed since <base-ref>. Use this for metrics
#                     snapshots (iconix-metrics trace_comment_coverage_pct). Check 4
#                     (container-mapping Effective stack) is skipped in this mode.
#
#   Defaults: base = origin/main, head = HEAD.
#   Override via env: ICONIX_BASE_REF, ICONIX_HEAD_REF.
#   ICONIX_CONFIG_PATH: root of the ICONIX meta-project (default: current dir).
#     Set in service repo CI when iconix.config.yaml and artifact folders live
#     in a separate meta-project checkout:
#       env:
#         ICONIX_CONFIG_PATH: path/to/meta-project
#
# Exit codes:
#   0 — all checks pass
#   1 — one or more violations (printed to stderr)
#   2 — usage / setup error

set -euo pipefail

# Parse --full-scan flag; leave positional args for BASE_REF / HEAD_REF.
FULL_SCAN=false
_ARGS=()
for _arg in "$@"; do
  case "$_arg" in
    --full-scan) FULL_SCAN=true ;;
    *)           _ARGS+=("$_arg") ;;
  esac
done
set -- "${_ARGS[@]+"${_ARGS[@]}"}"
unset _ARGS _arg

BASE_REF="${1:-${ICONIX_BASE_REF:-origin/main}}"
HEAD_REF="${2:-${ICONIX_HEAD_REF:-HEAD}}"

# Root of the ICONIX meta-project (iconix.config.yaml + artifact folders).
# Default: current directory (single-repo or running inside the meta-project).
# In a service repo CI, set ICONIX_CONFIG_PATH to the meta-project checkout root.
ARTIFACT_ROOT="${ICONIX_CONFIG_PATH:-.}"

# Resolve the kit-prefix from iconix.config.yaml (if present)
PREFIX=""
if [[ -f "${ARTIFACT_ROOT}/iconix.config.yaml" ]]; then
  PREFIX="$(grep -E '^\s*prefix:' "${ARTIFACT_ROOT}/iconix.config.yaml" | head -1 | sed -E 's/.*prefix:\s*"?([^"]*)"?.*/\1/' || echo "")"
fi
# Numbered IDs (three or more digits), plus CLS which is named after the class: <PREFIX>-CLS-<ClassName>.
# An ID must not run on into a letter or digit, so a placeholder such as BS-TC-1xx is not read as BS-TC-1.
ID_RE='[A-Z][A-Z0-9]*-((REQ|UC|RB|SD|TC|ADR)-[0-9]{3,}|CLS-[A-Z][A-Za-z0-9]*)'
if [[ -n "${PREFIX}" ]]; then
  ID_RE="${PREFIX}-((REQ|UC|RB|SD|TC|ADR)-[0-9]{3,}|CLS-[A-Z][A-Za-z0-9]*)"
fi

violations=0

# Code files that must carry a Traceability comment (case-insensitive extension match).
SOURCE_EXT_RE='\.(cs|vb|fs|java|kt|kts|scala|go|rs|py|rb|php|swift|c|cc|cpp|h|hpp|m|js|jsx|mjs|cjs|ts|tsx|vue|svelte|sql|ps1|sh)$'
TRACEIGNORE="${ARTIFACT_ROOT}/.traceignore"
is_ignored() {
  local path="$1" pat
  [[ -f "$TRACEIGNORE" ]] || return 1
  while IFS= read -r pat || [[ -n "$pat" ]]; do
    pat="${pat%%#*}"; pat="${pat%"${pat##*[![:space:]]}"}"
    [[ -z "$pat" ]] && continue
    # shellcheck disable=SC2053
    [[ "$path" == $pat ]] && return 0
  done < "$TRACEIGNORE"
  return 1
}

if [[ "$FULL_SCAN" == "true" ]]; then
  # Full-scan mode: all tracked files under src/ and tests/.
  CHANGED_FILES="$(git ls-files --cached --others --exclude-standard -- 'src/**' 'tests/**' 2>/dev/null || true)"
  if [[ -z "${CHANGED_FILES}" ]]; then
    echo "validate-traceability: no tracked source or test files found; skipping."
    exit 0
  fi
  echo "validate-traceability: full scan (all source/test files, tracked and untracked)"
else
  # Make sure the base ref exists locally.
  if ! git rev-parse --verify "${BASE_REF}" >/dev/null 2>&1; then
    echo "ERROR: base ref '${BASE_REF}' not found. Fetch the remote first or pass a different base." >&2
    exit 2
  fi
  CHANGED_FILES="$(git diff --name-only --diff-filter=AM "${BASE_REF}...${HEAD_REF}" -- 'src/**' 'tests/**' 2>/dev/null || true)"
  # ICONIX_INCLUDE_STAGED=1 (set by the kit's commit hook): also check the files staged for the commit.
  if [[ "${ICONIX_INCLUDE_STAGED:-}" == "1" ]]; then
    STAGED="$(git diff --cached --name-only --diff-filter=AM -- 'src/**' 'tests/**' 2>/dev/null || true)"
    CHANGED_FILES="$(printf '%s\n%s\n' "${CHANGED_FILES}" "${STAGED}" | sed '/^$/d' | sort -u)"
  fi

  # ── Check 6: approved artifacts changed outside a change flow ──────────
  GATE_GUARD=".claude/scripts/gate_guard.py"
  if [[ "${ARTIFACT_ROOT}" == "." && -f "${GATE_GUARD}" ]]; then
    ART_FILES="$(git diff --name-only --diff-filter=AM "${BASE_REF}...${HEAD_REF}" -- use-cases requirements robustness sequence adrs docs/business-rules.md docs/nfr-catalog.md 2>/dev/null || true)"
    if [[ "${ICONIX_INCLUDE_STAGED:-}" == "1" ]]; then
      ART_STAGED="$(git diff --cached --name-only --diff-filter=AM -- use-cases requirements robustness sequence adrs docs/business-rules.md docs/nfr-catalog.md 2>/dev/null || true)"
      ART_FILES="$(printf '%s\n%s\n' "${ART_FILES}" "${ART_STAGED}" | sed '/^$/d' | sort -u)"
    fi
    PY=""
    for cand in python3 python py; do
      if command -v "$cand" >/dev/null 2>&1 && "$cand" -c "import sys" >/dev/null 2>&1; then PY="$cand"; break; fi
    done
    if [[ -n "${ART_FILES}" && -n "${PY}" ]]; then
      # shellcheck disable=SC2086
      if ! ART_OUT="$("${PY}" "${GATE_GUARD}" --check --text ${ART_FILES})"; then
        echo "${ART_OUT}" >&2
        violations=$((violations + $(echo "${ART_OUT}" | grep -c '^APPROVED_CHANGED:')))
      fi
    fi
  fi

  if [[ -z "${CHANGED_FILES}" ]]; then
    if [[ "${violations}" -gt 0 ]]; then
      echo "validate-traceability: ${violations} approved artifact(s) changed outside a change flow; run /iconix-impact for them or revert the edit." >&2
      exit 1
    fi
    echo "validate-traceability: no source or test files changed against ${BASE_REF}; skipping."
    exit 0
  fi
fi

# ── Check 1: every file has a Traceability comment ─────────────────────
if [[ "$FULL_SCAN" == "true" ]]; then
  echo "validate-traceability: checking all files"
else
  echo "validate-traceability: checking ${BASE_REF}...${HEAD_REF}"
fi

while IFS= read -r f; do
  [[ -z "$f" || ! -f "$f" ]] && continue
  shopt -s nocasematch
  if [[ ! "$f" =~ $SOURCE_EXT_RE ]]; then shopt -u nocasematch; continue; fi
  shopt -u nocasematch
  is_ignored "$f" && continue

  # Look for `Traceability:` in the first 30 lines (any comment style)
  if ! head -n 30 "$f" | grep -q -E '(Traceability|@traceability)\s*[:|=]'; then
    echo "MISSING_TRACE: ${f} has no \`Traceability:\` comment in its first 30 lines" >&2
    violations=$((violations + 1))
    continue
  fi

  # ── Check 2: cited IDs exist as artifacts ─────────────────────────────
  cited_ids="$(head -n 30 "$f" | grep -oE "(${ID_RE})([^A-Za-z0-9]|$)" | sed -E 's/[^A-Za-z0-9]$//' | sort -u || true)"
  while IFS= read -r id; do
    [[ -z "$id" ]] && continue
    # Strip prefix to get TYPE-NNN
    type_id="$(echo "$id" | sed -E "s/^[A-Z][A-Z0-9]*-//")"
    type="$(echo "$type_id" | cut -d'-' -f1)"

    alt_pattern=""
    case "$type" in
      REQ) folder="requirements" ; pattern="${id}-*.md" ; alt_pattern="${id}.md" ;;  # with or without a slug
      UC)  folder="use-cases"    ; pattern="${id}-*.md" ;;
      RB)  folder="robustness"   ; pattern="${id}-*.puml" ;;
      SD)  folder="sequence"     ; pattern="${id}-*.puml" ;;
      CLS)
        # CLS is a class-model node, not a file: the class must be declared there.
        cls_name="${type_id#CLS-}"
        if [[ -d "${ARTIFACT_ROOT}/class-model" ]] && \
           ! grep -qE "(class|interface|enum|entity)[[:space:]]+\"?${cls_name}([^A-Za-z0-9]|$)" "${ARTIFACT_ROOT}"/class-model/*.puml 2>/dev/null; then
          echo "BROKEN_TRACE: ${f} cites ${id} but no class ${cls_name} in ${ARTIFACT_ROOT}/class-model/" >&2
          violations=$((violations + 1))
        fi
        continue ;;
      TC)  folder="test-cases"   ; pattern="${id}-*.md" ;;
      ADR) folder="adrs"         ; pattern="${id}-*.md" ;;
      *)   continue ;;
    esac

    if [[ -d "${ARTIFACT_ROOT}/${folder}" ]]; then
      # shellcheck disable=SC2086
      matches="$(find "${ARTIFACT_ROOT}/${folder}" -maxdepth 2 \( -name "${pattern}" -o -name "${alt_pattern:-${pattern}}" \) 2>/dev/null | head -1)"
      if [[ -z "$matches" ]]; then
        echo "BROKEN_TRACE: ${f} cites ${id} but no artifact found at ${ARTIFACT_ROOT}/${folder}/${pattern}" >&2
        violations=$((violations + 1))
      fi
    fi
  done <<< "$cited_ids"

done <<< "${CHANGED_FILES}"

# ── Check 4: changed container-mapping files have Effective stack filled ─
# Skipped in --full-scan mode (PR-specific check; not meaningful for full scans).
if [[ "$FULL_SCAN" == "true" ]]; then
  CHANGED_MAPS=""
else
  CHANGED_MAPS="$(git diff --name-only --diff-filter=AM "${BASE_REF}...${HEAD_REF}" -- 'container-mapping/*.md' 2>/dev/null || true)"
fi

while IFS= read -r f; do
  [[ -z "$f" || ! -f "$f" ]] && continue

  if ! grep -q "Effective stack" "$f"; then
    echo "MISSING_STACK_COL: ${f} has no 'Effective stack' column — regenerate from templates/container-mapping-template.md" >&2
    violations=$((violations + 1))
    continue
  fi

  # Check each table data row for a blank Effective stack cell (column 2).
  # Rows starting with | that are not the header or separator are data rows.
  while IFS= read -r row; do
    col2="$(echo "$row" | cut -d'|' -f3 | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')"
    # Skip header row and separator row (all dashes/colons)
    [[ "$col2" == "Effective stack" || "$col2" =~ ^[-:]+$ ]] && continue
    if [[ -z "$col2" ]]; then
      echo "BLANK_STACK: ${f} has a blank 'Effective stack' cell — Architect must resolve per Stack resolution rule" >&2
      violations=$((violations + 1))
    fi
  done < <(grep '^|' "$f")

done <<< "${CHANGED_MAPS}"

# ── Check 5: BR-NNN citation integrity (Traceability check #17) ─────────
# Only runs when docs/business-rules.md exists. Skipped silently otherwise.
BR_FILE="${ARTIFACT_ROOT}/docs/business-rules.md"

if [[ -f "$BR_FILE" ]]; then
  if [[ "$FULL_SCAN" == "true" ]]; then
    CHANGED_ADRS="$(git ls-files -- "${ARTIFACT_ROOT}/adrs/*.md" 2>/dev/null || true)"
  else
    CHANGED_ADRS="$(git diff --name-only --diff-filter=AM "${BASE_REF}...${HEAD_REF}" -- 'adrs/*.md' 2>/dev/null || true)"
  fi

  while IFS= read -r f; do
    [[ -z "$f" || ! -f "$f" ]] && continue

    cited_brs="$(grep -oE 'BR-[0-9]+' "$f" | sort -u || true)"
    while IFS= read -r br_id; do
      [[ -z "$br_id" ]] && continue
      if ! grep -q "${br_id}" "$BR_FILE"; then
        echo "BROKEN_BR_CITE: ${f} cites ${br_id} but no matching entry found in ${BR_FILE}" >&2
        violations=$((violations + 1))
      fi
    done <<< "$cited_brs"

  done <<< "${CHANGED_ADRS}"
fi

# ── Summary ─────────────────────────────────────────────────────────────
if [[ "$violations" -eq 0 ]]; then
  echo "validate-traceability: OK ($(echo "${CHANGED_FILES}" | wc -l | tr -d ' ') files checked)"
  exit 0
else
  echo ""
  echo "validate-traceability: ${violations} violation(s) — fix before merging." >&2
  echo "Each source/test file under src/ or tests/ must carry a Traceability comment" >&2
  echo "citing valid UC/RB/SD/REQ/TC/ADR IDs. See:" >&2
  echo "  docs/iconix/templates/branch-conventions.md" >&2
  echo "  agents/iconix-traceability.md (kit)" >&2
  exit 1
fi
