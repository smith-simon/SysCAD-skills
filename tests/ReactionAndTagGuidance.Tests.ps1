Describe "reaction and tag inspection guidance" {
    BeforeAll {
        $script:root = Join-Path $PSScriptRoot ".."
        $script:skill = Get-Content -Raw (Join-Path $script:root "skills\syscad-inspect-project\SKILL.md")
        $script:files = Get-Content -Raw (Join-Path $script:root "knowledge\project\files-and-configuration.md")
        $script:reactions = Get-Content -Raw (Join-Path $script:root "knowledge\chemistry\reactions.md")
        $script:exchange = Get-Content -Raw (Join-Path $script:root "knowledge\automation\tag-exchange.md")
    }

    It "routes reaction and tag questions to the read-only scripts" {
        $script:skill | Should Match 'scripts/Inspect-Reactions\.py'
        $script:skill | Should Match '--project'
        $script:skill | Should Match 'scripts/Read-TagData\.py'
        $script:skill | Should Match '--tag-export'
        $script:skill | Should Match '--tag-list'
        $script:skill | Should Match '(?i)predict'
    }

    It "explains Cfg species selection versus instances and the SpeciesData.ini override" {
        $script:reactions | Should Match '(?is)selected in the Cfg.+not.+instance'
        $script:reactions | Should Match '(?is)SpeciesData\.ini.+not documented'
        $script:reactions | Should Match '(?is)never calls a species present from the Cfg selection alone'
    }

    It "tells the reader to report disagreements and the limits of saved and exported values" {
        $script:exchange | Should Match '(?is)disagree.+display rounding.+never.+merge'
        $script:exchange | Should Match '(?is)cannot\s+distinguish.+input.+calculated'
        $script:exchange | Should Match '(?is)saved.+may not be the value in effect'
    }

    It "says where PGM, Model Procedure and report files live" {
        $script:files | Should Match '(?is)Controls/.+\.pgm.+\.mp'
        $script:files | Should Match '(?is)Reports/.+Excel.+CSV'
    }
}
