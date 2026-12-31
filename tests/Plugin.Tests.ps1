Describe "syscad plugin packaging" {
    BeforeAll {
        $script:repoRoot = Join-Path $PSScriptRoot ".."
        $script:marketplacePath = Join-Path $repoRoot ".github\plugin\marketplace.json"
        $script:pluginPath = Join-Path $repoRoot ".github\plugin\plugin.json"
        $script:skillPath = Join-Path $repoRoot "skills\syscad-inspect-project\SKILL.md"
        $script:readmePath = Join-Path $repoRoot "README.md"
    }

    It "advertises the syscad plugin in the repo marketplace" {
        Test-Path $script:marketplacePath | Should Be $true

        $marketplace = Get-Content -Raw $script:marketplacePath | ConvertFrom-Json
        $plugin = $marketplace.plugins | Where-Object { $_.name -eq "syscad" }

        $plugin | Should Not Be $null
        $plugin.source | Should Be "./"
    }

    It "registers the syscad-inspect-project skill in the plugin manifest" {
        Test-Path $script:pluginPath | Should Be $true

        $plugin = Get-Content -Raw $script:pluginPath | ConvertFrom-Json
        $plugin.name | Should Be "syscad"
        ($plugin.skills -contains "./skills/syscad-inspect-project") | Should Be $true
    }

    It "uses syscad-inspect-project as both skill directory and skill name" {
        Test-Path $script:skillPath | Should Be $true

        $skill = Get-Content -Raw $script:skillPath
        $skill | Should Match "(?m)^name:\s*syscad-inspect-project\s*$"
        $skill | Should Match "(?m)^#\s+"
        $skill | Should Match "(?i)SysCAD"
    }

    It "documents installation requirements and tested versions" {
        $readme = Get-Content -Raw $script:readmePath

        $readme | Should Match "chat\.plugins\.enabled"
        $readme | Should Match "(?i)organisation policy"
        $readme | Should Match "139\.37100"
        $readme | Should Match "Python 3\.11\+"
    }
}

Describe "syscad-edit-project packaging" {
    It "registers an invocable skill for editing supported project files" {
        $repoRoot = Join-Path $PSScriptRoot ".."
        $plugin = Get-Content -Raw (Join-Path $repoRoot ".github\plugin\plugin.json") | ConvertFrom-Json
        ($plugin.skills -contains "./skills/syscad-edit-project") | Should Be $true

        $skillPath = Join-Path $repoRoot "skills\syscad-edit-project\SKILL.md"
        Test-Path -LiteralPath $skillPath | Should Be $true
        $skill = Get-Content -Raw -LiteralPath $skillPath
        $skill | Should Match "(?m)^name:\s*syscad-edit-project\s*$"
    }

    It "tells the editor to protect read-only files, untracked files and open projects" {
        $skillPath = Join-Path $PSScriptRoot "..\skills\syscad-edit-project\SKILL.md"
        $skill = Get-Content -Raw -LiteralPath $skillPath

        $skill | Should Match '(?i)\.cfg.+read.only'
        $skill | Should Match '(?i)back.?up.+not.+git'
        $skill | Should Match '(?i)open.+warn'
        $skill | Should Match '(?i)without.+live authorization'
        $skill | Should Match '(?i)do not execute'
    }

    It "routes each requested format to its sample-backed guidance and flags native checks" {
        $repoRoot = Join-Path $PSScriptRoot ".."
        $skill = Get-Content -Raw (Join-Path $repoRoot "skills\syscad-edit-project\SKILL.md")
        $skill | Should Match 'tag-lists-and-trends\.md'
        $skill | Should Match 'tag-exchange\.md'
        $skill | Should Match 'command-scripts\.md'

        $formats = Get-Content -Raw (Join-Path $repoRoot "knowledge\project\tag-lists-and-trends.md")
        $formats | Should Match '(?i)ValueN'
        $formats | Should Match '(?i)LineNo'
        $formats | Should Match '(?i)unverified'
        $formats | Should Match '(?i)save or close'
    }
}

Describe "syscad-pgm packaging" {
    It "registers the PGM skill for direct invocation" {
        $repoRoot = Join-Path $PSScriptRoot ".."
        $plugin = Get-Content -Raw (Join-Path $repoRoot ".github\plugin\plugin.json") | ConvertFrom-Json

        ($plugin.skills -contains "./skills/syscad-pgm") | Should Be $true
        $skillPath = Join-Path $repoRoot "skills\syscad-pgm\SKILL.md"
        Test-Path -LiteralPath $skillPath | Should Be $true
        $skill = Get-Content -Raw -LiteralPath $skillPath
        $skill | Should Match "(?m)^name:\s*syscad-pgm\s*$"
    }

    It "instructs safe source edits without claiming native compilation" {
        $skillPath = Join-Path $PSScriptRoot "..\skills\syscad-pgm\SKILL.md"
        $skill = Get-Content -Raw -LiteralPath $skillPath

        $skill | Should Match '(?is)back up.+not in git'
        $skill | Should Match '(?is)warn.+may reload'
        $skill | Should Match '(?is)SysCAD has not compiled'
        $skill | Should Match '(?is)construction.+user'
    }

    It "routes PGM work to project evidence and shared language references" {
        $skillPath = Join-Path $PSScriptRoot "..\skills\syscad-pgm\SKILL.md"
        $skill = Get-Content -Raw -LiteralPath $skillPath

        $skill | Should Match '(?i)inputs.+outputs.+logic'
        $skill | Should Match '(?is)tag.+verified.+unverified'
        $skill | Should Match '(?i)language\.md'
        $skill | Should Match '(?i)tags-and-units\.md'
        $skill | Should Match '(?i)execution-and-includes\.md'
        $skill | Should Match '(?i)examples\.md'
    }
}

Describe "syscad-clarify packaging" {
    BeforeAll {
        $script:repoRoot = Join-Path $PSScriptRoot ".."
        $script:pluginPath = Join-Path $script:repoRoot ".github\plugin\plugin.json"
        $script:skillPath = Join-Path $script:repoRoot "skills\syscad-clarify\SKILL.md"
        $script:notesPath = Join-Path $script:repoRoot "skills\syscad-clarify\NOTES.md"
        $script:knowledgePath = Join-Path $script:repoRoot "knowledge"
        $script:evidencePath = Join-Path $script:knowledgePath "evidence.md"
        $script:inspectSkillPath = Join-Path $script:repoRoot "skills\syscad-inspect-project\SKILL.md"
        $script:editSkillPath = Join-Path $script:repoRoot "skills\syscad-edit-project\SKILL.md"
        $script:pgmSkillPath = Join-Path $script:repoRoot "skills\syscad-pgm\SKILL.md"
        $script:readmePath = Join-Path $script:repoRoot "README.md"
    }

    It "registers syscad-clarify in the plugin manifest" {
        Test-Path $script:pluginPath | Should Be $true

        $plugin = Get-Content -Raw $script:pluginPath | ConvertFrom-Json
        ($plugin.skills -contains "./skills/syscad-clarify") | Should Be $true
    }

    It "uses syscad-clarify as both the skill directory and skill name" {
        Test-Path $script:skillPath | Should Be $true

        $skill = Get-Content -Raw $script:skillPath
        $skill | Should Match "(?m)^name:\s*syscad-clarify\s*$"
        $skill | Should Match "(?m)^#\s+"
        $skill | Should Match "(?i)answer"
    }

    It "documents local-first and official-help behaviour" {
        $skill = Get-Content -Raw $script:skillPath

        $skill | Should Match "(?i)local notes"
        $skill | Should Match "(?i)official"
        $skill | Should Match "(?i)build"
        $evidence = Get-Content -Raw (Join-Path $script:knowledgePath "evidence.md")
        $evidence | Should Match "(?i)unconfirmed mismatch"
        $skill | Should Match "(?i)web"
    }

    It "routes questions to the shared topic notes" {
        Test-Path $script:notesPath | Should Be $true

        $notes = Get-Content -Raw $script:notesPath
        $notes | Should Match "(?i)PGM language"
        $notes | Should Match "(?i)Project"
        $notes | Should Match "(?i)Reports"
        $notes | Should Match "(?i)Automation"
        $notes | Should Match "(?i)Species"
        $notes | Should Match "(?i)Convergence"
        $notes | Should Match "(?i)Dynamic"
    }

    It "bundles the approved shared knowledge topics" {
        Test-Path $script:knowledgePath | Should Be $true

        $topicFiles = @(
            "authority.md", "evidence.md",
            "project\files-and-configuration.md", "project\database-and-inspection.md",
            "project\file-editing-and-dependencies.md", "project\construction-and-handoff.md",
            "pgm\language.md", "pgm\tags-and-units.md",
            "pgm\execution-and-includes.md", "pgm\examples.md",
            "chemistry\species.md", "chemistry\reactions.md",
            "models\general-and-control.md", "models\separation-and-washing.md",
            "models\comminution-and-classification.md", "models\tanks-pipes-pumps.md",
            "simulation\convergence.md", "simulation\dynamic.md",
            "simulation\modelling-and-control.md", "troubleshooting\symptoms.md",
            "automation\command-scripts.md", "automation\tag-exchange.md",
            "automation\live-control.md", "reports\overview.md", "reports\excel.md",
            "reports\archive-and-historian.md", "historical\com-experiments.md",
            "historical\graphics-experiments.md"
        )

        foreach ($topicFile in $topicFiles) {
            Test-Path (Join-Path $script:knowledgePath $topicFile) | Should Be $true
        }
    }

    It "routes the skill through the local notes index" {
        $skill = Get-Content -Raw $script:skillPath

        $skill | Should Match "(?i)local notes"
        $skill | Should Match "(?i)relevant topic file"
    }

    It "routes project inspection to shared saved-state and construction guidance" {
        $skill = Get-Content -Raw $script:inspectSkillPath
        $skill | Should Match "(?i)database-and-inspection\.md"
        $skill | Should Match "(?i)construction-and-handoff\.md"
        $skill | Should Match "(?i)Inspect-ModelDatabase\.py"
        Test-Path -LiteralPath (Join-Path $script:repoRoot "scripts\Inspect-ModelDatabase.py") | Should Be $true
    }

    It "routes flow paths and construction requests to human-only guidance" {
        $skill = Get-Content -Raw $script:inspectSkillPath
        $skill | Should Match "(?i)flow paths"
        $skill | Should Match "(?i)material"
        $skill | Should Match "(?i)numbered instructions"
        $skill | Should Match "(?i)construction-and-handoff\.md"
    }

    It "guides flow answers without treating database endpoint order as direction" {
        $reference = Get-Content -Raw (Join-Path $script:knowledgePath "project\database-and-inspection.md")
        $reference | Should Match '(?i)Src.+Dst.+(?:not|do not).+direction'
        $reference | Should Match '(?is)material.+(?:control|signal)'
        $reference | Should Match '(?i)recycle.+once'
        $reference | Should Match '(?i)(?:uncertain|unknown|unconfirmed)'
    }

    It "provides a human-only tank insertion handoff" {
        $reference = Get-Content -Raw (Join-Path $script:knowledgePath "project\construction-and-handoff.md")
        $reference | Should Match '(?i)numbered'
        $reference | Should Match '(?i)upstream'
        $reference | Should Match '(?i)downstream'
        $reference | Should Match '(?i)tank'
        $reference | Should Match '(?i)human'
        $reference | Should Match '(?i)verify'
    }

    It "distinguishes earlier evidence from an untested target build" {
        $evidence = Get-Content -Raw (Join-Path $script:knowledgePath "evidence.md")
        $evidence | Should Match "(?i)139\.37088"
        $evidence | Should Match "(?i)139\.37100"
        $evidence | Should Match "(?i)unverified"
    }

    It "records target-build status for every spec 1 hard-won fact" {
        $evidence = Get-Content -Raw $script:evidencePath
        $section = [regex]::Match(
            $evidence,
            '(?ms)^## 139\.37100 Re-verification Register\r?\n.*?(?=^## |\z)'
        ).Value
        $section | Should Not Be ""

        $rows = @($section -split "\r?\n" | Where-Object {
            $_ -match '^\| [a-z][a-z0-9-]+ \|' -and $_ -notmatch '^\| id \|'
        })
        $rowIds = @()
        foreach ($row in $rows) {
            $cells = @($row.Trim("|").Split("|") | ForEach-Object { $_.Trim() })
            $cells.Count | Should Be 5
            $rowIds += $cells[0]
            $cells[3] | Should Match "^(Unverified|Verified) on 139\.37100$"
            $cells[4] | Should Not Be ""
            if ($cells[3] -eq "Verified on 139.37100") {
                $cells[4] | Should Match "(?i)Build 139\.37100; steps: .+; result: .+"
            }
        }

        $expectedIds = @(
            "db-readonly-snapshot", "db-complete-revision", "db-model-records",
            "db-connection-endpoints", "db-build-dependent-schema",
            "species-cfg-does-not-prove-instance", "project-speciesdata-overrides-species-data",
            "pgm-syntax-not-vba", "pgm-math-and-keywords", "pgm-include-syntax",
            "pgm-saved-default", "pgm-reload-state", "pgm-controller-lag",
            "pgm-extension", "tag-dropdown-values", "taglist-csv-format",
            "taglist-settags-restoration", "taglist-unknown-tag",
            "tagtable-template-export-layouts", "tagtable-empty-header",
            "tag-references-by-name", "bulk-tag-change-user-operated",
            "reaction-extents-and-order", "species-requires-database-and-cfg",
            "reaction-zero-extent", "command-script-one-command-per-line",
            "command-script-semicolon-comments", "command-script-parse-before-run",
            "command-script-warning-dialogs-suppressed", "command-script-unitless-values-si",
            "solver-convergence-tags", "dynamic-clock-tags", "dynamic-save-reopen",
            "dynamic-stop-overshoot", "archive-reporter-dynamic-only",
            "archive-reporter-sum-per-second"
        )
        foreach ($id in $expectedIds) {
            ($rowIds -contains $id) | Should Be $true
        }
        foreach ($id in $rowIds) {
            ($expectedIds -contains $id) | Should Be $true
        }
    }

    It "keeps partially observed compound claims unverified" {
        $evidence = Get-Content -Raw $script:evidencePath
        $section = [regex]::Match(
            $evidence,
            '(?ms)^## 139\.37100 Re-verification Register\r?\n.*?(?=^## |\z)'
        ).Value
        $rows = @($section -split "\r?\n" | Where-Object {
            $_ -match '^\| [a-z][a-z0-9-]+ \|'
        })
        $expected = @{
            "tag-dropdown-values" = '(?i)PGM.*not.*(?:read|verified)'
            "command-script-one-command-per-line" = '(?i)separate.*lines.*not.*(?:prove|establish).*(?:only one|requirement)'
        }

        foreach ($id in $expected.Keys) {
            $row = $rows | Where-Object { $_ -match "^\| $([regex]::Escape($id)) \|" }
            $cells = @($row.Trim("|").Split("|") | ForEach-Object { $_.Trim() })
            $cells[3] | Should Be "Unverified on 139.37100"
            $cells[4] | Should Match $expected[$id]
        }
    }

    It "states the agreed live-action and file-editing boundaries" {
        $policy = Get-Content -Raw (Join-Path $script:knowledgePath "authority.md")

        $policy | Should Match "(?i)live authorization"
        $policy | Should Match "(?i)ask every time"
        $policy | Should Match "(?is)plugin does\s+not start SysCAD"
        $policy | Should Match "(?i)human.only"
        $policy | Should Match '(?i)\.cfg.+read.only'
        $policy | Should Match "(?i)screenshots"
        $policy | Should Not Match "(?i)authorised isolated learning"
    }

    It "links skill and knowledge documents to existing local markdown files" {
        $files = @(Get-ChildItem -LiteralPath $script:knowledgePath -Filter "*.md" -Recurse)
        $files += Get-Item -LiteralPath $script:skillPath, $script:notesPath, $script:inspectSkillPath, $script:editSkillPath, $script:pgmSkillPath
        foreach ($file in $files) {
            $content = Get-Content -Raw $file.FullName
            $links = [regex]::Matches($content, '\]\(([^)#]+\.md)(?:#[^)]*)?\)')
            foreach ($link in $links) {
                $target = $link.Groups[1].Value
                if ($target -notmatch '^[a-zA-Z]+:') {
                    Test-Path -LiteralPath (Join-Path $file.DirectoryName ($target -replace '/', '\')) | Should Be $true
                }
            }
        }
    }

    It "makes every shared topic reachable from an implemented skill" {
        $pending = New-Object 'System.Collections.Generic.Queue[string]'
        $seen = New-Object 'System.Collections.Generic.HashSet[string]' ([StringComparer]::OrdinalIgnoreCase)
        $pending.Enqueue((Resolve-Path -LiteralPath $script:skillPath).Path)
        $pending.Enqueue((Resolve-Path -LiteralPath $script:inspectSkillPath).Path)
        $pending.Enqueue((Resolve-Path -LiteralPath $script:editSkillPath).Path)
        $pending.Enqueue((Resolve-Path -LiteralPath $script:pgmSkillPath).Path)

        while ($pending.Count -gt 0) {
            $path = $pending.Dequeue()
            if (-not $seen.Add($path)) { continue }
            $content = Get-Content -Raw -LiteralPath $path
            $links = [regex]::Matches($content, '\]\(([^)#]+\.md)(?:#[^)]*)?\)')
            foreach ($link in $links) {
                $target = $link.Groups[1].Value
                if ($target -notmatch '^[a-zA-Z]+:') {
                    $resolved = Resolve-Path -LiteralPath (Join-Path (Split-Path $path) ($target -replace '/', '\'))
                    $pending.Enqueue($resolved.Path)
                }
            }
        }

        foreach ($file in (Get-ChildItem -LiteralPath $script:knowledgePath -Filter "*.md" -Recurse)) {
            $seen.Contains($file.FullName) | Should Be $true
        }
    }

    It "retains carried hard-won project and runtime facts" {
        $notes = ""
        $topicFiles = Get-ChildItem -LiteralPath $script:knowledgePath -Filter "*.md" -Recurse
        foreach ($topicFile in $topicFiles) {
            $notes += Get-Content -Raw $topicFile.FullName
        }

        $notes | Should Match '(?i)\$Connects'
        $notes | Should Match "(?i)SpeciesData\.ini"
        $notes | Should Match "(?i)one-solve lag"
        $notes | Should Match "(?i)Bulk Tag Change"
        $notes | Should Match "(?i)Archive Reporter"
        $notes | Should Match "(?i)per-second"
        $notes | Should Match "(?i)ReportConditions"
        $notes | Should Match "(?i)139\.37057"
        $notes | Should Match "(?i)LoadProject"
        $notes | Should Match "(?i)without saving"
        $notes | Should Match "(?i)ModelTblState"
        $notes | Should Match "(?i)ConnectTblState"
    }

    It "adds syscad-clarify to installation instructions" {
        $readme = Get-Content -Raw $script:readmePath

        $readme | Should Match "syscad-clarify"
    }
}
