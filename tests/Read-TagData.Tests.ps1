Describe "tag list and tag export reading" {
    BeforeAll {
        $script:repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
        $script:reader = Join-Path $script:repoRoot "scripts\Read-TagData.py"

        function Invoke-Reader {
            param([string[]]$Arguments)
            $json = & python $script:reader @Arguments
            $script:exitCode = $LASTEXITCODE
            $json | ConvertFrom-Json
        }
    }

    BeforeEach {
        $script:work = Join-Path ([IO.Path]::GetTempPath()) ("syscad-tag-" + [guid]::NewGuid())
        New-Item -ItemType Directory $script:work | Out-Null
    }

    AfterEach {
        Remove-Item -Recurse -Force $script:work -ErrorAction SilentlyContinue
    }

    It "reads .lst tag entries, counts blank slots separately, and does not equate Count with tags" {
        $lst = Join-Path $script:work "T.lst"
        Set-Content $lst @(
            "[General]", "Count=35", "[ColWidth]", "TagWd=40",
            "[Value0]", "Blank=1",
            "[Value1]", "Desc=--- Heading ---",
            "[Value2]", "Desc=RO water", "Tag=GC.Water (t/h)", "Ref=5", "Fmt=f3",
            "[Value3]", "Tag=GC.Other (t/h)")
        $r = Invoke-Reader @("--tag-list", $lst)

        $s = $r.sources[0]
        $s.kind | Should Be "tag-list"
        $s.declaredCount | Should Be 35
        $s.sections | Should Be 4
        $s.blankSlots | Should Be 1
        $s.entries.Count | Should Be 2
        $s.entries[0].tag | Should Be "GC.Water (t/h)"
        $s.entries[0].description | Should Be "RO water"
        $s.entries[0].ref | Should Be "5"
        $s.entries[1].ref | Should Be $null
    }

    It "reads Tag,Value exports and case-column exports with an empty first header cell" {
        $two = Join-Path $script:work "two.csv"
        Set-Content $two @("Tag,Value", "A.Qm (t/h),40", 'B.Tag[1].Value,"1,5"')
        $cases = Join-Path $script:work "cases.csv"
        Set-Content $cases @(",CASE1,CASE2", "A.Qm (t/h),1,2", "B.Offset,3,")
        $r = Invoke-Reader @("--tag-export", $two, "--tag-export", $cases)

        $r.sources[0].layout | Should Be "tag-value"
        $r.sources[0].values.Count | Should Be 2
        $r.sources[0].values[0].case | Should Be "Value"
        $r.sources[0].values[1].raw | Should Be "1,5"
        $r.sources[1].layout | Should Be "case-columns"
        ($r.sources[1].cases -join ",") | Should Be "CASE1,CASE2"
        $r.sources[1].values.Count | Should Be 4
        ($r.sources[1].values | Where-Object { $_.tag -eq "B.Offset" -and $_.case -eq "CASE2" }).raw | Should Be ""
    }

    It "reports disagreements beyond display rounding and ignores rounding and float noise" {
        $a = Join-Path $script:work "a.csv"
        $b = Join-Path $script:work "b.csv"
        Set-Content $a @("Tag,Value", "Round.Tag,12.3", "Noise.Tag,400", "Real.Tag,50", "Text.Tag,Auto", "OnlyA.Tag,1")
        Set-Content $b @("Tag,Value", "Round.Tag,12.3456", "Noise.Tag,400.0000000000001", "Real.Tag,51", "Text.Tag,Manual")
        $r = Invoke-Reader @("--tag-export", $a, "--tag-export", $b)

        $tags = @($r.disagreements | ForEach-Object { $_.tag })
        ($tags -join ",") | Should Be "Real.Tag,Text.Tag"
        $real = $r.disagreements | Where-Object { $_.tag -eq "Real.Tag" }
        $real.values.Count | Should Be 2
        ($real.values | ForEach-Object { $_.raw }) -join "," | Should Be "50,51"
    }

    It "states that inputs cannot be told from calculated values and a saved value may not be in effect" {
        $a = Join-Path $script:work "a.csv"
        Set-Content $a @("Tag,Value", "A.Tag,1")
        $r = Invoke-Reader @("--tag-export", $a)

        ($r.warnings -join " ") | Should Match "(?i)cannot distinguish.*input.*calculated"
        ($r.warnings -join " ") | Should Match "(?i)saved.*may not be the value in effect"
    }

    It "reports an unreadable file instead of failing silently" {
        $r = Invoke-Reader @("--tag-export", (Join-Path $script:work "nope.csv"))

        $script:exitCode | Should Be 1
        $r.status | Should Be "unavailable"
        $r.error | Should Match "not found"
    }
}
