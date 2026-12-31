<#
.SYNOPSIS
  Install the ICONIX Claude Code agent kit into a project.

.DESCRIPTION
  Mirrors iconix-init (bash) for Windows / PowerShell users.
  Copies agents, commands, and templates into .claude/ and seeds
  iconix.config.yaml plus the ICONIX folder structure.

.EXAMPLE
  .\iconix-init.ps1 -Prefix RGS -Language csharp
  .\iconix-init.ps1 -Global
  .\iconix-init.ps1 -Source C:\kits\iconix-kit -Force
  .\iconix-init.ps1 -Source https://github.com/your-org/iconix-claude-kit.git
  .\iconix-init.ps1 -Source . -Prefix TEST -Target C:\Temp\smoke-test
#>

[CmdletBinding()]
param(
    [switch]$Global,
    [string]$Prefix = "",
    [string]$Language = "",
    [switch]$Force,
    [string]$Source = "",
    [string]$Target = ""
)

$ErrorActionPreference = "Stop"
$DefaultSourceUrl = "https://github.com/your-org/iconix-claude-kit.git"

# Install into -Target instead of the current directory. A relative -Source path
# is resolved first, against the directory the installer was started from.
if ($Target) {
    if ($Global) { throw "-Target and -Global exclude each other" }
    if ($Source -and (Test-Path $Source -PathType Container)) { $Source = (Resolve-Path $Source).Path }
    New-Item -ItemType Directory -Force -Path $Target | Out-Null
    Set-Location $Target
}

# Determine target
if ($Global) {
    $TargetBase = Join-Path $HOME ".claude"
    Write-Host "-> Installing globally at $TargetBase"
} else {
    $TargetBase = Join-Path (Get-Location) ".claude"
    Write-Host "-> Installing into current project at $TargetBase"
}

$AgentsDir   = Join-Path $TargetBase "agents"
$CommandsDir = Join-Path $TargetBase "commands"
$ScriptsDir  = Join-Path $TargetBase "scripts"
New-Item -ItemType Directory -Force -Path $AgentsDir, $CommandsDir, $ScriptsDir | Out-Null

# Resolve source
$WorkDir = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ("iconix-" + [guid]::NewGuid()))
try {
    if ([string]::IsNullOrEmpty($Source)) { $Source = $DefaultSourceUrl }

    if (Test-Path $Source -PathType Container) {
        Write-Host "-> Copying from local path: $Source"
        Copy-Item -Path (Join-Path $Source '*') -Destination $WorkDir -Recurse -Force
    }
    elseif ($Source -match '^https?://' -or $Source.EndsWith('.git')) {
        Write-Host "-> Cloning from: $Source"
        & git clone --depth=1 $Source (Join-Path $WorkDir "kit") 2>&1 | Out-Null
        Copy-Item -Path (Join-Path $WorkDir "kit\*") -Destination $WorkDir -Recurse -Force
    }
    else {
        throw "Source must be an existing directory or a git URL. Got: $Source"
    }

    # Copy agents
    Get-ChildItem (Join-Path $WorkDir "agents") -Filter "*.md" | ForEach-Object {
        $dest = Join-Path $AgentsDir $_.Name
        if ((Test-Path $dest) -and (-not $Force)) {
            Write-Host "  skip $($_.Name) (exists, use -Force to overwrite)"
        } else {
            Copy-Item $_.FullName $dest -Force
            Write-Host "  installed agent: $($_.Name)"
        }
    }

    # Copy commands
    Get-ChildItem (Join-Path $WorkDir "commands") -Filter "*.md" | ForEach-Object {
        $dest = Join-Path $CommandsDir $_.Name
        if ((Test-Path $dest) -and (-not $Force)) {
            Write-Host "  skip command $($_.Name)"
        } else {
            Copy-Item $_.FullName $dest -Force
            Write-Host "  installed command: $($_.Name)"
        }
    }

    # Project-scope seeding
    if (-not $Global) {
        $ConfigFile = Join-Path (Get-Location) "iconix.config.yaml"
        if (-not (Test-Path $ConfigFile)) {
            Copy-Item (Join-Path $WorkDir "templates\iconix.config.yaml") $ConfigFile -Force
            if ($Prefix)   { (Get-Content $ConfigFile) -replace 'prefix: "PRJ"', "prefix: `"$Prefix`"" | Set-Content $ConfigFile }
            if ($Language) { (Get-Content $ConfigFile) -replace 'language: "csharp"', "language: `"$Language`"" | Set-Content $ConfigFile }
            # Stamp the kit version being installed (top CHANGELOG entry), so
            # /iconix-upgrade later knows which config sections this project already has.
            $KitVersion = $null
            $ChangeLog = Join-Path $WorkDir "CHANGELOG.md"
            if (Test-Path $ChangeLog) {
                $m = Select-String -Path $ChangeLog -Pattern '^## \[(\d+\.\d+\.\d+)\]' | Select-Object -First 1
                if ($m) { $KitVersion = $m.Matches[0].Groups[1].Value }
            }
            if ($KitVersion) { (Get-Content $ConfigFile) -replace '^kit_version: "[^"]*"', "kit_version: `"$KitVersion`"" | Set-Content $ConfigFile }
            # Use the repo's own production branch name instead of assuming "main".
            $RepoBranch = $null
            try { $RepoBranch = (git symbolic-ref --short HEAD 2>$null) } catch { }
            if (-not $RepoBranch) { try { $RepoBranch = (git config --get init.defaultBranch 2>$null) } catch { } }
            if ($RepoBranch -and $RepoBranch -ne 'main') {
                (Get-Content $ConfigFile) -replace '^  default_branch: "main"', "  default_branch: `"$RepoBranch`"" | Set-Content $ConfigFile
                Write-Host "  git.default_branch set to $RepoBranch (the repo's current branch)"
            }
            Write-Host "  created iconix.config.yaml (kit_version $KitVersion)"
        } else {
            Write-Host "  iconix.config.yaml kept (never overwritten, even with -Force)."
            Write-Host "  -> run /iconix-upgrade in Claude Code to add new config sections and update kit_version"
        }

        # Keep Python bytecode, the Orchestrator's pending wizard and the progress report out of git
        foreach ($IgnoreLine in @('.claude/scripts/__pycache__/', '.claude/iconix-wizard.md', 'iconix-progress.html')) {
            if (-not ((Test-Path .gitignore) -and (Select-String -Path .gitignore -SimpleMatch -Pattern $IgnoreLine -Quiet))) {
                Add-Content -Path .gitignore -Value $IgnoreLine
                Write-Host "  added $IgnoreLine to .gitignore"
            }
        }

        $folders = @(
            "intake","requirements","use-cases","use-case-packages","robustness","domain-model",
            "class-model","sequence","container-mapping","nfr-annotations",
            "adrs","test-cases","features","milestone-reports",
            "metrics","phase9-cycles","upgrades","reviews",
            "docs\architecture","docs\iconix","docs\iconix\templates"
        )
        foreach ($f in $folders) { New-Item -ItemType Directory -Force -Path $f | Out-Null }
        Write-Host "  created ICONIX folder structure"

        Copy-Item (Join-Path $WorkDir "templates\req-template.md")            "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\adr-template.md")           "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\container-mapping-template.md")            "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\nfr-annotations-template.md")              "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\nfr-catalog-template.md")                  "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\architecture-package-map-template.md")     "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\integration-surface-template.md")          "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\milestone-report-template.md")             "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\traceability-matrix-template.md")          "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\business-rules-template.md")               "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\class-model-template.puml")                "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\cdr-report-template.md")                   "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\edge-case-report-template.md")             "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\test-matrix-template.md")                  "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\use-case-template.md")        "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\use-case-diagram-template.puml") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\domain-model-initial-template.puml") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\robustness-template.puml")    "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\sequence-template.puml")    "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\test-case-template.md")     "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\business-review-template.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\threat-model-template.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\templates\security-reference.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\templates\policy-reference.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\templates\data-migration-reference.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\data-evolution-template.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\templates\operations-reference.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\runbook-template.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\deploy-checklist-template.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\templates\ux-reference.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\templates\governance-reference.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\ui-sketch-template.puml") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\review-policy-template.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\test-plan-template.md")     "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\change-impact-template.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\intake-transcript-template.md")      "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\intake-brd-template.md")             "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\intake-email-template.md")           "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\intake-feature-request-template.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\feature-template.feature")          "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\intake-log-template.md")            "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\bug-report-template.md")              "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\concurrent-touch-template.md")        "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\phase9-cycle-template.md")            "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\upgrade-report-template.md")          "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\handoff-report-template.md")          "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\metrics-snapshot-template.md")        "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\system-architecture-template.md")       "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\metrics-schema.json")                 "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\metrics-glossary.md")               "docs\iconix\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\templates\migration-schema-detection-reference.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\templates\migration-stack-patterns-reference.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\templates\migration-preflight-fallback-reference.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\templates\promote-fallback-reference.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\templates\migration-verify-tiers-reference.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\templates\migration-phase5d-reference.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\templates\architecture-style-reference.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\templates\nfr-characteristics-reference.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\templates\e2e-performance-reference.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "docs\iconix\templates\phase9-merge-reference.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\ids-registry-template.md") "docs\iconix\templates\" -Force -ErrorAction SilentlyContinue

        # Seed canonical architecture doc if not present
        $archDoc = "docs\architecture\system-architecture.md"
        if (-not (Test-Path $archDoc)) {
            Copy-Item (Join-Path $WorkDir "templates\system-architecture-template.md") $archDoc -Force -ErrorAction SilentlyContinue
            Write-Host "  seeded docs\architecture\system-architecture.md (fill in before running the Architect agent)"
        }

        # Git integration -- branch + commit conventions (always)
        New-Item -ItemType Directory -Force -Path "docs\iconix\templates\git-integration" | Out-Null
        Copy-Item (Join-Path $WorkDir "templates\git-integration\branch-conventions.md") "docs\iconix\templates\git-integration\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\git-integration\commit-conventions.md") "docs\iconix\templates\git-integration\" -Force -ErrorAction SilentlyContinue
        Copy-Item (Join-Path $WorkDir "templates\git-integration\README.md")             "docs\iconix\templates\git-integration\" -Force -ErrorAction SilentlyContinue

        # Always seed the generic validator script
        New-Item -ItemType Directory -Force -Path ".ci" | Out-Null
        Copy-Item (Join-Path $WorkDir "templates\git-integration\generic\validate-traceability.sh") ".ci\" -Force -ErrorAction SilentlyContinue
        # git pre-commit hook for commits made outside Claude Code (enable: git config core.hooksPath .ci/hooks)
        New-Item -ItemType Directory -Force -Path ".ci\hooks" | Out-Null
        Copy-Item (Join-Path $WorkDir "templates\git-integration\generic\pre-commit") ".ci\hooks\" -Force -ErrorAction SilentlyContinue
        Write-Host "  -> optional: git config core.hooksPath .ci/hooks   (blocks commits of approved artifacts edited outside Claude Code)"

        # Provider-specific files based on git.provider in iconix.config.yaml
        $gitProvider = "generic"
        if (Test-Path $ConfigFile) {
            $providerLine = (Get-Content $ConfigFile | Select-String -Pattern '^\s*provider:\s*"?([^"]*)"?' | Select-Object -First 1)
            if ($providerLine -and $providerLine.Matches.Count -gt 0) {
                $gitProvider = $providerLine.Matches[0].Groups[1].Value
            }
        }
        switch ($gitProvider) {
            "github" {
                New-Item -ItemType Directory -Force -Path ".github\workflows", ".github\PULL_REQUEST_TEMPLATE", ".ci\scripts" | Out-Null
                Copy-Item (Join-Path $WorkDir "templates\git-integration\github\workflows\iconix-validate.yml") ".github\workflows\" -Force -ErrorAction SilentlyContinue
                Copy-Item (Join-Path $WorkDir "templates\git-integration\github\pull_request_template.md")      ".github\" -Force -ErrorAction SilentlyContinue
                Copy-Item (Join-Path $WorkDir "templates\git-integration\github\PULL_REQUEST_TEMPLATE\m1.md")             ".github\PULL_REQUEST_TEMPLATE\" -Force -ErrorAction SilentlyContinue
                Copy-Item (Join-Path $WorkDir "templates\git-integration\github\PULL_REQUEST_TEMPLATE\m2.md")             ".github\PULL_REQUEST_TEMPLATE\" -Force -ErrorAction SilentlyContinue
                Copy-Item (Join-Path $WorkDir "templates\git-integration\github\PULL_REQUEST_TEMPLATE\m3.md")             ".github\PULL_REQUEST_TEMPLATE\" -Force -ErrorAction SilentlyContinue
                Copy-Item (Join-Path $WorkDir "templates\git-integration\github\PULL_REQUEST_TEMPLATE\implementation.md") ".github\PULL_REQUEST_TEMPLATE\" -Force -ErrorAction SilentlyContinue
                Copy-Item (Join-Path $WorkDir "templates\git-integration\github\scripts\setup-branch-protection.sh")      ".ci\scripts\" -Force -ErrorAction SilentlyContinue
                Write-Host "  installed git integration: github"
                Write-Host "  -> run 'bash .ci/scripts/setup-branch-protection.sh' once to enforce CI gates on merge"
            }
            "azure-devops" {
                New-Item -ItemType Directory -Force -Path ".azuredevops\pull_request_templates", ".ci\scripts" | Out-Null
                Copy-Item (Join-Path $WorkDir "templates\git-integration\azure-devops\azure-pipelines-iconix-validate.yml") ".\" -Force -ErrorAction SilentlyContinue
                Copy-Item (Join-Path $WorkDir "templates\git-integration\azure-devops\pull_request_templates\default.md")        ".azuredevops\pull_request_templates\" -Force -ErrorAction SilentlyContinue
                Copy-Item (Join-Path $WorkDir "templates\git-integration\azure-devops\pull_request_templates\m1.md")             ".azuredevops\pull_request_templates\" -Force -ErrorAction SilentlyContinue
                Copy-Item (Join-Path $WorkDir "templates\git-integration\azure-devops\pull_request_templates\m2.md")             ".azuredevops\pull_request_templates\" -Force -ErrorAction SilentlyContinue
                Copy-Item (Join-Path $WorkDir "templates\git-integration\azure-devops\pull_request_templates\m3.md")             ".azuredevops\pull_request_templates\" -Force -ErrorAction SilentlyContinue
                Copy-Item (Join-Path $WorkDir "templates\git-integration\azure-devops\pull_request_templates\implementation.md") ".azuredevops\pull_request_templates\" -Force -ErrorAction SilentlyContinue
                Copy-Item (Join-Path $WorkDir "templates\git-integration\azure-devops\scripts\setup-branch-policies.sh")         ".ci\scripts\" -Force -ErrorAction SilentlyContinue
                Write-Host "  installed git integration: azure-devops"
                Write-Host "  -> run 'bash .ci/scripts/setup-branch-policies.sh --help' to enforce CI gates on merge"
            }
            default {
                Copy-Item (Join-Path $WorkDir "templates\git-integration\generic\README.md") ".ci\" -Force -ErrorAction SilentlyContinue
                Write-Host "  installed git integration: generic (CI wiring left to the user)"
            }
        }
    }

    # Copy scripts (.claude/scripts/) -- after seeding so Get-Location for config is
    # captured before any cross-drive ForEach-Object pipeline alters PS provider state.
    # Installed at all scopes (project + global); project-independent.
    $scriptsSrc = Join-Path $WorkDir "scripts"
    if (Test-Path $scriptsSrc) {
        Get-ChildItem $scriptsSrc -Filter "*.py" | ForEach-Object {
            $dest = Join-Path $ScriptsDir $_.Name
            if ((Test-Path $dest) -and (-not $Force)) {
                Write-Host "  skip script $($_.Name)"
            } else {
                Copy-Item $_.FullName $dest -Force
                Write-Host "  installed script: $($_.Name)"
            }
        }
    }

    # Python preflight -- scripts need Python 3.10+ on PATH. WARN only; agents fall back
    # to in-prompt logic when absent. Get-Command only, no exec (avoids PS 5.1 side effects).
    $py = Get-Command python -ErrorAction SilentlyContinue
    if (-not $py) { $py = Get-Command python3 -ErrorAction SilentlyContinue }
    if ($py) {
        Write-Host "  python found: $($py.Source)"
    } else {
        Write-Host "  [warn] Python not found on PATH -- .claude/scripts/ helpers will fall back"
        Write-Host "         to in-prompt logic. Install Python 3.10+ to enable them."
    }

    # Recommended permissions (backlog F2): additive merge into .claude\settings.json;
    # existing rules are kept, never removed.
    if (-not $Global) {
        if ($py) {
            $mergeOk = $false
            try {
                & $py.Source (Join-Path $ScriptsDir "settings_merge.py") --settings ".claude\settings.json" --config $ConfigFile | Out-Null
                $mergeOk = ($LASTEXITCODE -eq 0)
            } catch { $mergeOk = $false }
            if ($mergeOk) { Write-Host "  .claude\settings.json: kit permissions and the gate_guard hook added (existing rules kept)" }
            else { Write-Host "  [warn] .claude\settings.json not updated; add the kit permissions by hand" }
        } else {
            Write-Host "  [warn] Python not found -- kit permissions not added; later run: python .claude\scripts\settings_merge.py"
        }
    }

    Write-Host ""
    Write-Host "[OK] ICONIX kit installed."
    Write-Host ""
    Write-Host "Next steps:"
    Write-Host "  1. Review and edit iconix.config.yaml (project prefix, stack, containers, git provider, concurrent_check, metrics)"
    Write-Host "  2. Fill in docs\architecture\system-architecture.md (seeded from template)"
    Write-Host "  3. Open Claude Code in this directory"
    Write-Host "  4. Run /agents to confirm agents are loaded"
    Write-Host "  5. Run /iconix-next to start the pipeline"
    Write-Host ""
    Write-Host "Agents installed:"
    Write-Host "  - iconix-orchestrator    (routing + phase enforcement)"
    Write-Host "  - iconix-product-owner   (requirements, use cases, glossary, initial domain model)"
    Write-Host "  - iconix-analyst         (robustness diagrams, refined domain model)"
    Write-Host "  - iconix-architect       (packages, NFRs, ADRs)"
    Write-Host "  - iconix-developer       (sequence diagrams, code, unit tests)"
    Write-Host "  - iconix-tester          (test cases, Gherkin, regression matrix)"
    Write-Host "  - iconix-traceability    (ID ledger, milestone gates, change impact)"
    Write-Host "  - iconix-reviewer        (code vs design drift detection, bug triage)"
    Write-Host "  - iconix-git             (branch/PR/commit hygiene; provider-agnostic)"
    Write-Host "  - iconix-metrics         (project metrics + audit-friendly snapshots)"
    Write-Host "  - iconix-upgrade         (kit-version migration; never modifies project artifacts)"
    Write-Host "  - iconix-docs            (user / dev / API docs generation)"
    Write-Host "  - iconix-migration       (reverse-engineer ICONIX onto legacy code)"
    Write-Host ""
    Write-Host "Commands installed:"
    Write-Host "  /iconix-next        run next pipeline step"
    Write-Host "  /iconix-status      milestone readiness report"
    Write-Host "  /iconix-impact      change impact analysis"
    Write-Host "  /iconix-review      ICONIX-style code review"
    Write-Host "  /iconix-bug         triage a bug as Type 1 (code) or Type 2 (design)"
    Write-Host "  /iconix-pr          open a phase-appropriate PR (GitHub / Azure DevOps)"
    Write-Host "  /iconix-trace-check run the traceability validator locally"
    Write-Host "  /iconix-concurrent  detect class-level conflicts between in-flight UCs (M2)"
    Write-Host "  /iconix-metrics     produce ICONIX metrics snapshot (markdown + JSON)"
    Write-Host "  /iconix-upgrade     migrate kit installation to current version"
    Write-Host "  /iconix-docs        generate user/dev/api docs"
    Write-Host "  /iconix-migrate     reverse-engineer from existing code"
    Write-Host "  /iconix-promote     promote reviewed DRAFTs to permanent IDs"
}
finally {
    Remove-Item $WorkDir -Recurse -Force -ErrorAction SilentlyContinue
}
