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

Describe "syscad-clarify packaging" {
    BeforeAll {
        $script:repoRoot = Join-Path $PSScriptRoot ".."
        $script:pluginPath = Join-Path $script:repoRoot ".github\plugin\plugin.json"
        $script:skillPath = Join-Path $script:repoRoot "skills\syscad-clarify\SKILL.md"
        $script:notesPath = Join-Path $script:repoRoot "skills\syscad-clarify\NOTES.md"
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
        $skill | Should Match "(?i)unconfirmed mismatch"
        $skill | Should Match "(?i)web"
    }

    It "provides concise original local notes for the specified topics" {
        Test-Path $script:notesPath | Should Be $true

        $notes = Get-Content -Raw $script:notesPath
        $notes | Should Match "(?i)PGM"
        $notes | Should Match "(?i)Tags"
        $notes | Should Match "(?i)Project files"
        $notes | Should Match "(?i)Command scripts"
        $notes | Should Match "(?i)Tag import/export"
        $notes | Should Match "(?i)Reactions and species"
        $notes | Should Match "(?i)Solver and convergence"
    }

    It "contains the two accepted hard-won facts" {
        $notes = Get-Content -Raw $script:notesPath

        $notes | Should Match "(?i)ReportConditions"
        $notes | Should Match "(?i)139\.37057"
        $notes | Should Match "(?i)CSV"
        $notes | Should Match "(?i)Conditions"
        $notes | Should Match "(?i)LoadProject"
        $notes | Should Match "(?i)does not save"
    }

    It "marks carried hard-won facts unverified until re-verified" {
        $notes = Get-Content -Raw $script:notesPath

        $notes | Should Match "(?i)unverified"
        $notes | Should Match "(?i)139\.37100"
    }

    It "retains carried hard-won project and runtime facts" {
        $notes = Get-Content -Raw $script:notesPath

        $notes | Should Match '(?i)\$Connects'
        $notes | Should Match "(?i)SpeciesData\.ini"
        $notes | Should Match "(?i)one-solve lag"
        $notes | Should Match "(?i)Bulk Tag Change"
        $notes | Should Match "(?i)Archive Reporter"
        $notes | Should Match "(?i)per-second"
    }

    It "adds syscad-clarify to installation instructions" {
        $readme = Get-Content -Raw $script:readmePath

        $readme | Should Match "syscad-clarify"
    }
}
