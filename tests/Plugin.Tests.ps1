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
        $script:knowledgePath = Join-Path $script:repoRoot "skills\syscad-clarify\knowledge"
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
        $notes | Should Match "(?i)PGM language"
        $notes | Should Match "(?i)Project structure"
        $notes | Should Match "(?i)Reports"
        $notes | Should Match "(?i)Automation"
        $notes | Should Match "(?i)Species"
        $notes | Should Match "(?i)Convergence"
        $notes | Should Match "(?i)Dynamic"
    }

    It "bundles reusable topic knowledge as multiple local files" {
        Test-Path $script:knowledgePath | Should Be $true

        $topicFiles = @(
            "00_README.md",
            "01_PGM_Language.md",
            "02_Unit_Operations.md",
            "03_Species_Reactions.md",
            "04_Project_Structure.md",
            "05_Reports_Historian_Automation.md",
            "06_Troubleshooting_FAQ.md",
            "07_COM_Automation.md",
            "08_PGM_Worked_Examples.md",
            "09_Unit_Op_Configuration.md",
            "10_Convergence_Solver_Strategy.md",
            "11_Dynamic_Simulation.md",
            "12_Excel_Archive_Reports.md",
            "13_File_Editing_Safety.md",
            "14_AI_Project_Inspection.md",
            "15_Modelling_Control_Practice.md",
            "ASSISTANT_POLICY.md",
            "EVIDENCE.md"
        )

        foreach ($topicFile in $topicFiles) {
            Test-Path (Join-Path $script:knowledgePath $topicFile) | Should Be $true
        }
    }

    It "routes the skill through the local notes index" {
        $skill = Get-Content -Raw $script:skillPath
        $notes = Get-Content -Raw $script:notesPath

        $skill | Should Match "(?i)local notes"
        $skill | Should Match "(?i)relevant topic file"
        $notes | Should Match "(?i)02 Unit Operations"
        $notes | Should Match "(?i)06 Troubleshooting"
        $notes | Should Match "(?i)08 PGM Worked Examples"
        $notes | Should Match "(?i)09 Unit Op Configuration"
        $notes | Should Match "(?i)13 File Editing Safety"
        $notes | Should Match "(?i)14 Project Inspection"
        $notes | Should Match "(?i)15 Modelling Control Practice"
        $notes | Should Match "(?i)Assistant Policy"
        $notes | Should Match "(?i)Evidence"
    }

    It "contains the two accepted hard-won facts" {
        $notes = Get-Content -Raw $script:notesPath

        $notes | Should Match "(?i)ReportConditions"
        $notes | Should Match "(?i)139\.37057"
        $notes | Should Match "(?i)CSV"
        $notes | Should Match "(?i)Conditions"
        $notes | Should Match "(?i)LoadProject"
        $notes | Should Match "(?i)without saving"
    }

    It "marks carried hard-won facts unverified until re-verified" {
        $notes = Get-Content -Raw $script:notesPath

        $notes | Should Match "(?i)unverified"
        $notes | Should Match "(?i)139\.37100"
    }

    It "retains carried hard-won project and runtime facts" {
        $notes = Get-Content -Raw $script:notesPath
        $topicFiles = Get-ChildItem -LiteralPath $script:knowledgePath -Filter "*.md"
        foreach ($topicFile in $topicFiles) {
            $notes += Get-Content -Raw $topicFile.FullName
        }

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
