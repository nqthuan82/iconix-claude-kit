# ICONIX Git Branch Conventions

Provider-agnostic branch naming used by `iconix-git` and `/iconix-pr`. These work the same on GitHub, Azure DevOps, GitLab, Bitbucket, or any plain git host.

## Branch types

| Pattern | Purpose | Lifetime | Merges to |
|---|---|---|---|
| `feature/UC-<id>-<slug>` | One per use case, all phases | Bootstrap → release | base branch (via milestone PRs) |
| `requirements/<release>-<slug>` | Phase 1 for a batch of UCs: intake triage, PO drafting, M1 | Until M1 is approved | base branch (via the M1 PR) |
| `arch/<scope>` | Cross-UC architecture work | One iteration | base branch |
| `change/UC-<id>-<slug>` | Reopens a UC already merged into the base branch (REQ change flow); a further reopen adds `-2`, `-3` | Same as feature | base branch |
| `bugfix/T1-<slug>` | **Type 1** — code drift; no artifacts change | Short | base branch |
| `bugfix/T2-UC-<id>-<slug>` | **Type 2** — design defect; rejoins REQ change flow | Same as feature | base branch |
| `hotfix/T1-<slug>` | Emergency Type 1 against a release | Very short | `main` and `release/*` |
| `release/<version>` | Release prep / stabilization | Cuts → tag | `main` |
| `<integration_branch>` (e.g. `RC/R1`) | Optional: everything built for one release | Release start → release close | `main` (when the user closes the release) |

`<id>` is the artifact ID without prefix (e.g., `UC-017` → `017`). `<slug>` is a kebab-case 2-5 word summary (e.g., `place-bet-negative-balance`).

**Base branch** = `git.integration_branch` with `{release}` replaced by `project.current_release` (e.g. `RC/{release}` → `RC/R1`); when that is empty, `git.default_branch` (`main` below). It is created from `git.default_branch` the first time it is needed, after the user confirms.

**Local mode.** A repo with no `origin` remote has no PRs: each merge above is a local `git merge --no-ff` the user confirms first, and nothing is pushed.

## Examples

```
feature/UC-017-place-bet
requirements/R1-wishlist
arch/payment-provider-abstraction
bugfix/T1-bet-controller-status-code
bugfix/T2-UC-017-balance-validation
hotfix/T1-jackpot-payout-overflow
release/2.4.0
```

## When to create which

- **Starting a new use case?** → `feature/UC-<id>-<slug>`. Created at M1 entry; lives until the Implementation PR merges.
- **Intakes that imply several use cases?** → `requirements/<release>-<slug>` (`<release>` = `project.current_release`, e.g. `requirements/R1-wishlist`). Intake triage, drafting and M1 of the whole batch happen there; after M1 is approved its M1 PR merges, and each current-release UC then gets its own `feature/UC-<id>-<slug>` from the base branch when it enters analysis. Backlog UCs get no branch.
- **Changing a UC that already merged into the base branch?** → `change/UC-<id>-<slug>` from the base branch. The merged `feature/` branch is never reused or reset.
- **Reviewer triages a Type 1 bug?** → `bugfix/T1-<slug>`. No artifact files in this branch — code only.
- **Reviewer triages a Type 2 bug?** → `bugfix/T2-UC-<id>-<slug>`. This branch will accumulate REQ/UC/RB/SD/TC changes through the scoped REQ change flow, then code.
- **Architect doing cross-UC work?** → `arch/<scope>`. PRs to `main`; downstream UCs rebase or merge from `main` once landed.
- **Emergency fix in production?** → `hotfix/T1-<slug>`. Cherry-pick or merge into both `main` and the active `release/*` branch.

## Strategy options (configurable)

`iconix.config.yaml` `git.branch_strategy` selects:

- `trunk` (default) — all branches above merge directly to `main`. Releases are tag-based (`release/2.4.0` is short-lived, used only for stabilization).
- `gitflow` — adds a permanent `develop` branch; `feature/*` and `arch/*` merge to `develop`; `release/*` merges to both `main` and `develop`; `hotfix/*` merges to both. Use only if your org has strict release-train requirements.

The kit's automation defaults to **trunk**.

## Multi-repo mode

When `architecture.containers` has any entry with `path:` defined (multi-repo mode), the same branch name is created in **all repos simultaneously** by the Git agent's multi-repo sync:

- The meta-project (current directory) always gets the branch.
- Each unique `path:` value (external repo) also gets the same branch.
- Containers sharing a `path:` are one git repo — they get one branch, not two.

All naming rules above apply equally in every repo. The Git agent enforces that all repos in a feature session share the same branch name before any work begins.

Per-repo base branches can differ (e.g., `main` in the meta-project, `develop` in an external service) — set `base_branch:` on the container entry in `iconix.config.yaml` to override the base branch for that repo.
