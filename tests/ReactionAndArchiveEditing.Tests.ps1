Describe "reaction and archive configuration editing guidance" {
    BeforeAll {
        $script:root = Join-Path $PSScriptRoot ".."
        $script:skill = Get-Content -Raw (Join-Path $script:root "skills\syscad-edit-project\SKILL.md")
        $script:reactions = Get-Content -Raw (Join-Path $script:root "knowledge\chemistry\reactions.md")
        $script:archive = Get-Content -Raw (Join-Path $script:root "knowledge\reports\archive-and-historian.md")
    }

    It "routes .rct and .sac edits to their format guidance" {
        $script:skill | Should Match '(?is)\.rct.+reactions\.md'
        $script:skill | Should Match '(?is)\.sac.+archive-and-historian\.md'
    }

    It "limits a reaction extent change to that one line" {
        $script:reactions | Should Match '(?is)extent.+only.+(?:that|the)\s+`?Extent`?\s+line'
        $script:reactions | Should Match '(?is)\;RCn.+comment'
        $script:reactions | Should Match '(?is)line endings'
    }

    It "describes the .sac layout and how to add a Dynamic archive field" {
        $script:archive | Should Match '(?is)\[Table\d+\].+Field\d+\s*=.+tag.+units?'
        $script:archive | Should Match '(?is)add.+next unused.+FieldN'
        $script:archive | Should Match '(?is)Dynamic.+\.sac'
    }

    It "records the native .sac load result and what remains untested for each format" {
        $script:archive | Should Match '(?is)139\.37100.+Planning Example.+loaded.+error count.+0'
        $script:archive | Should Match '(?is)misspelled.+error count.+1'
        $script:archive | Should Match '(?is)switch(?:ed|ing)? .+without saving.+retained'
        $script:archive | Should Match '(?is)\.sac.+overwrit.+save.+not tested'
        $script:archive | Should Match '(?is)Project Settings.+not tested'
        $script:reactions | Should Match '(?is)\.rct.+overwrit.+save or close.+not tested'
        $script:reactions | Should Match '(?is)\.rct.+(?:load|reload).+unverified.+Energy Balance'
    }
}
