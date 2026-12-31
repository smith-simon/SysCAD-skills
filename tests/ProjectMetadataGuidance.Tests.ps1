Describe "saved project metadata guidance" {
    BeforeAll {
        $script:root = Join-Path $PSScriptRoot ".."
        $script:skill = Get-Content -Raw (Join-Path $script:root "skills\syscad-inspect-project\SKILL.md")
        $script:guidance = Get-Content -Raw (Join-Path $script:root "knowledge\project\files-and-configuration.md")
    }

    It "directs inspection to the saved mode and last-saved build, with an untested-build warning" {
        $script:skill | Should Match "files-and-configuration\.md"
        $script:guidance | Should Match "(?s)\[General\].*PrjSolverMode"
        $script:guidance | Should Match "(?s)\[LastSaveInfo\].*SysCADVersion"
        $script:guidance | Should Match "(?is)warn.*untested"
        $script:guidance | Should Match "(?is)not necessarily.*running build"
    }

    It "uses the configured Cfg path and reports missing or unresolved dependencies" {
        $script:guidance | Should Match '(?is)\[General\].*CfgFile'
        $script:guidance | Should Match '(?is)\$Prj.*actual.*\.spf'
        $script:guidance | Should Match '(?is)outside.*\.spf.*permission'
        $script:guidance | Should Match '(?is)unresolv.*token'
        $script:guidance | Should Match '(?is)missing.*not.*substitut'
    }

    It "routes mode, build and Cfg questions to the project file guidance" {
        $script:skill | Should Match '(?is)mode.*build.*Cfg.*files-and-configuration\.md'
    }
}
