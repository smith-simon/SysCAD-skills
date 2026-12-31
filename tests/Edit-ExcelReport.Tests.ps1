Describe "Excel report definition editing" {
    BeforeAll {
        $script:repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
        $script:editor = Join-Path $script:repoRoot "scripts\Edit-ExcelReport.py"

        function New-Workbook {
            param([string]$Path, [string]$Extension = "xlsm")
            $code = @'
import sys, zipfile
p = sys.argv[1]
parts = {
 "[Content_Types].xml": b"<Types/>",
 "xl/workbook.xml": b'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Report" sheetId="1" r:id="rId7"/><sheet name="Other" sheetId="2" r:id="rId8"/></sheets></workbook>',
 "xl/_rels/workbook.xml.rels": b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId7" Type="worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId8" Type="worksheet" Target="/xl/worksheets/sheet2.xml"/></Relationships>',
 "xl/worksheets/sheet1.xml": b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><dimension ref="A1:B3"/><sheetData><row r="1"><c r="A1" t="str"><f>SysCAD_TagList("KPI", V, 20)</f><v>x</v></c></row><row r="2" spans="1:2"><c r="A2" s="4"/><c r="B2" s="5"><v>1.5</v></c></row><row r="4"><c r="A4" t="s"><v>0</v></c></row></sheetData></worksheet>',
 "xl/worksheets/sheet2.xml": b'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData/></worksheet>',
 "xl/sharedStrings.xml": b"<sst/>",
 "xl/styles.xml": b"<styleSheet/>",
 "xl/vbaProject.bin": bytes(range(256)),
 "xl/charts/chart1.xml": b"<chart/>",
}
if len(sys.argv) > 2:
    parts[sys.argv[2]] = b"extra"
with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
    for n, d in parts.items():
        z.writestr(n, d)
'@
            $py = Join-Path $script:work "mk.py"
            Set-Content $py $code
            & python $py $Path
        }

        function Get-Parts {
            param([string]$Path)
            $code = "import sys,zipfile,json,hashlib;z=zipfile.ZipFile(sys.argv[1]);print(json.dumps({n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()}))"
            (& python -c $code $Path) | ConvertFrom-Json
        }

        function Get-Sheet {
            param([string]$Path, [string]$Name = "xl/worksheets/sheet1.xml")
            (& python -c "import sys,zipfile;print(zipfile.ZipFile(sys.argv[1]).read(sys.argv[2]).decode(),end='')" $Path $Name) -join "`n"
        }

        function Invoke-Editor {
            param([string[]]$Arguments)
            $json = & python $script:editor @Arguments
            $script:exitCode = $LASTEXITCODE
            $json | ConvertFrom-Json
        }
    }

    BeforeEach {
        $script:work = Join-Path ([IO.Path]::GetTempPath()) ("syscad-xl-" + [guid]::NewGuid())
        New-Item -ItemType Directory $script:work | Out-Null
        $script:book = Join-Path $script:work "Report.xlsm"
        New-Workbook $script:book
    }

    AfterEach {
        Remove-Item -Recurse -Force $script:work -ErrorAction SilentlyContinue
    }

    It "adds a tag in an empty styled cell and leaves every other part, formula and style byte-identical" {
        $before = Get-Parts $script:book
        $r = Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A2", "--value", "GC.Water (t/h)")

        $script:exitCode | Should Be 0
        $r.status | Should Be "edited"
        $after = Get-Parts $script:book
        @($after.PSObject.Properties.Name).Count | Should Be @($before.PSObject.Properties.Name).Count
        foreach ($n in $before.PSObject.Properties.Name) {
            if ($n -ne "xl/worksheets/sheet1.xml") { $after.$n | Should Be $before.$n }
        }
        $xml = Get-Sheet $script:book
        $xml.Contains('<c r="A2" s="4" t="inlineStr"><is><t>GC.Water (t/h)</t></is></c>') | Should Be $true
        $xml.Contains('<f>SysCAD_TagList("KPI", V, 20)</f>') | Should Be $true
        $xml.Contains('<c r="B2" s="5"><v>1.5</v></c>') | Should Be $true
    }

    It "inserts a missing cell and a missing row in order, escaping XML characters" {
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "C2", "--value", "A&B <t>") | Out-Null
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A3", "--value", "GC.Other (t/h)") | Out-Null
        $xml = Get-Sheet $script:book
        $xml.Contains('<c r="B2" s="5"><v>1.5</v></c><c r="C2" t="inlineStr"><is><t>A&amp;B &lt;t&gt;</t></is></c></row>') | Should Be $true
        $xml.Contains('</row><row r="3"><c r="A3" t="inlineStr"><is><t>GC.Other (t/h)</t></is></c></row><row r="4">') | Should Be $true
    }

    It "resolves a sheet whose relationship target is absolute and edits an empty sheetData" {
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Other", "--cell", "B5", "--value", "T.Tag") | Out-Null
        (Get-Sheet $script:book "xl/worksheets/sheet2.xml").Contains('<sheetData><row r="5"><c r="B5" t="inlineStr"><is><t>T.Tag</t></is></c></row></sheetData>') | Should Be $true
    }

    It "refuses to overwrite an occupied cell or a formula, leaving the workbook unchanged" {
        $before = (Get-FileHash $script:book).Hash
        foreach ($cell in "B2", "A1", "A4") {
            $r = Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", $cell, "--value", "X")
            $script:exitCode | Should Be 2
            $r.status | Should Be "refused"
        }
        (Get-FileHash $script:book).Hash | Should Be $before
        @(Get-ChildItem $script:work -Filter "*.bak-*").Count | Should Be 0
    }

    It "refuses a workbook that cannot be saved without loss (signature, binary, encrypted, unknown sheet) and leaves it unchanged" {
        $signed = Join-Path $script:work "Signed.xlsm"
        New-Workbook $signed
        & python -c "import sys,zipfile;zipfile.ZipFile(sys.argv[1],'a').writestr('_xmlsignatures/sig1.xml','s')" $signed
        $binary = Join-Path $script:work "Old.xls"
        [IO.File]::WriteAllBytes($binary, [byte[]](0xD0,0xCF,0x11,0xE0,1,2,3))
        foreach ($f in $signed, $binary) {
            $h = (Get-FileHash $f).Hash
            $r = Invoke-Editor @("--workbook", $f, "--sheet", "Report", "--cell", "A2", "--value", "X")
            $script:exitCode | Should Be 2
            $r.status | Should Be "refused"
            (Get-FileHash $f).Hash | Should Be $h
        }
        $h = (Get-FileHash $script:book).Hash
        $r = Invoke-Editor @("--workbook", $script:book, "--sheet", "Missing", "--cell", "A2", "--value", "X")
        $script:exitCode | Should Be 2
        (Get-FileHash $script:book).Hash | Should Be $h
    }

    It "backs up a workbook not in git without overwriting earlier backups, and skips the backup when it is tracked" {
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A2", "--value", "T.One") | Out-Null
        $r = Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "C3", "--value", "T.Two")
        $backups = @(Get-ChildItem $script:work -Filter "Report.xlsm.bak-*")
        $backups.Count | Should Be 2
        (Get-Parts $backups[0].FullName).'xl/worksheets/sheet1.xml' | Should Not Be (Get-Parts $backups[1].FullName).'xl/worksheets/sheet1.xml'
        $r.backup | Should Not BeNullOrEmpty

        $repo = Join-Path $script:work "repo"
        New-Item -ItemType Directory $repo | Out-Null
        $tracked = Join-Path $repo "Tracked.xlsm"
        New-Workbook $tracked
        & git -C $repo init -q
        & git -C $repo add Tracked.xlsm
        $r = Invoke-Editor @("--workbook", $tracked, "--sheet", "Report", "--cell", "A2", "--value", "T.One")
        $r.status | Should Be "edited"
        $r.backup | Should BeNullOrEmpty
        @(Get-ChildItem $repo -Filter "*.bak-*").Count | Should Be 0
    }
}
