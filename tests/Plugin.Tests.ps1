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
