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

    It "registers the application-control skill with matching name" {
        $plugin = Get-Content -Raw (Join-Path $script:repoRoot ".github\plugin\plugin.json") | ConvertFrom-Json
        ($plugin.skills -contains "./skills/syscad-application-control") | Should Be $true
        (Get-Content -Raw (Join-Path $script:repoRoot "skills\syscad-application-control\SKILL.md")) |
            Should Match "(?m)^name: syscad-application-control\r?$"
    }
}
