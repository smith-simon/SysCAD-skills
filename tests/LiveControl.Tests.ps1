Describe "live tag reporting (mocked live boundary)" {
    BeforeAll {
        $script:repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
    }

    It "passes the synthetic helper tests" {
        Push-Location $script:repoRoot
        try {
            & python -m unittest tests.test_live_control 2>&1 | Out-Null
            $LASTEXITCODE | Should Be 0
        } finally { Pop-Location }
    }

    It "keeps state-changing live actions blocked and documents the asked-every-time rules" {
        $skill = Get-Content -Raw (Join-Path $script:repoRoot "skills\syscad-application-control\SKILL.md")
        $skill | Should Match "(?s)Set, solve, restore and save \(#37\): blocked"
        $skill | Should Match "restoring values may not undo an action"
        $skill | Should Match "no backup is made"
        $skill | Should Match "ReportConditions. exports only Conditions"
    }

    It "registers the application-control skill with matching name" {
        $plugin = Get-Content -Raw (Join-Path $script:repoRoot ".github\plugin\plugin.json") | ConvertFrom-Json
        ($plugin.skills -contains "./skills/syscad-application-control") | Should Be $true
        (Get-Content -Raw (Join-Path $script:repoRoot "skills\syscad-application-control\SKILL.md")) |
            Should Match "(?m)^name: syscad-application-control\r?$"
    }
}
