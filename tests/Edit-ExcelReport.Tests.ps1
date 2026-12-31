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

        function Set-SheetXml {
            param([string]$Path, [string]$Xml)
            $code = "import sys,zipfile,shutil`nsrc,xml=sys.argv[1],sys.argv[2]`nout=src+'.new'`nwith zipfile.ZipFile(src) as a, zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as b:`n  for i in a.infolist():`n    b.writestr(i, xml.encode() if i.filename=='xl/worksheets/sheet1.xml' else a.read(i.filename))`nshutil.move(out,src)"
            $py = Join-Path $script:work "set.py"
            Set-Content $py $code
            & python $py $Path $Xml
        }

        function Set-Part {
            param([string]$Path, [string]$Name, [string]$Xml)
            $code = "import sys,zipfile,shutil`nsrc,name,xml=sys.argv[1:4]`nout=src+'.new'`nwith zipfile.ZipFile(src) as a, zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as b:`n  for i in a.infolist():`n    b.writestr(i, xml.encode() if i.filename==name else a.read(i.filename))`nshutil.move(out,src)"
            $py = Join-Path $script:work "setpart.py"
            Set-Content $py $code
            & python $py $Path $Name $Xml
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

    It "locates real elements, not commented text, and keeps comments, processing instructions and extension data" {
        $ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
        $xml = '<?xml version="1.0"?><?mso-keep a="b"?><worksheet ' + $ns + '><!-- <sheetData/> --><sheetData><!-- <row r="2"><c r="A2"/></row> --><row r="2"><!-- <c r="A2" s="9"/> --><?pi x?><c r="A2" s="4"/><c r="B2"><v><![CDATA[<c r="C2"/>]]></v></c></row></sheetData><extLst><ext uri="u"><sheetData/></ext></extLst></worksheet>'
        Set-SheetXml $script:book $xml
        $r = Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A2", "--value", "T.Tag")
        # a second real sheetData (inside extLst) is ambiguous, so the workbook is refused unchanged
        $script:exitCode | Should Be 2
        (Get-Sheet $script:book) | Should Be $xml

        $xml = $xml.Replace('<extLst><ext uri="u"><sheetData/></ext></extLst>', '<extLst><ext uri="u"><x14:foo xmlns:x14="u"/></ext></extLst>')
        Set-SheetXml $script:book $xml
        $r = Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A2", "--value", "T.Tag")
        $script:exitCode | Should Be 0
        (Get-Sheet $script:book) | Should Be $xml.Replace('<c r="A2" s="4"/>', '<c r="A2" s="4" t="inlineStr"><is><t>T.Tag</t></is></c>')
    }

    It "edits the real empty sheetData when a commented one precedes it" {
        $ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
        Set-SheetXml $script:book ('<worksheet ' + $ns + '><!-- <sheetData/> --><sheetData/></worksheet>')
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A1", "--value", "T.Tag") | Out-Null
        (Get-Sheet $script:book) | Should Be ('<worksheet ' + $ns + '><!-- <sheetData/> --><sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>T.Tag</t></is></c></row></sheetData></worksheet>')
    }

    It "keeps every unrelated attribute of the target cell" {
        $ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
        Set-SheetXml $script:book ('<worksheet ' + $ns + '><sheetData><row r="2" ht="20" customHeight="1"><c r="A2" s="4" ph="1" cm="2" vm="3"/></row></sheetData></worksheet>')
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A2", "--value", "T.Tag") | Out-Null
        (Get-Sheet $script:book) | Should Be ('<worksheet ' + $ns + '><sheetData><row r="2" ht="20" customHeight="1"><c r="A2" s="4" ph="1" cm="2" vm="3" t="inlineStr"><is><t>T.Tag</t></is></c></row></sheetData></worksheet>')
    }

    It "refuses unchanged when sheet content between rows is not recognised" {
        $ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
        $xml = '<worksheet ' + $ns + '><sheetData><row r="1"/><unknown/><row r="3"/></sheetData></worksheet>'
        Set-SheetXml $script:book $xml
        $h = (Get-FileHash $script:book).Hash
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A2", "--value", "T.Tag") | Out-Null
        $script:exitCode | Should Be 2
        (Get-FileHash $script:book).Hash | Should Be $h
    }

    It "recognises single-quoted and spaced attributes, refusing a typed empty cell instead of duplicating t" {
        $ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
        Set-SheetXml $script:book ('<worksheet ' + $ns + "><sheetData><row r = '2'><c r = 'A2' s='4'/></row></sheetData></worksheet>")
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A2", "--value", "T.Tag") | Out-Null
        $script:exitCode | Should Be 0
        (Get-Sheet $script:book) | Should Be ('<worksheet ' + $ns + "><sheetData><row r = '2'><c r = 'A2' s='4' t=`"inlineStr`"><is><t>T.Tag</t></is></c></row></sheetData></worksheet>")

        $xml = '<worksheet ' + $ns + "><sheetData><row r=`"2`"><c r=`"A2`" t = 's'/></row></sheetData></worksheet>"
        Set-SheetXml $script:book $xml
        $h = (Get-FileHash $script:book).Hash
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A2", "--value", "T.Tag") | Out-Null
        $script:exitCode | Should Be 2
        (Get-FileHash $script:book).Hash | Should Be $h
    }

    It "refuses a value that is not valid XML text" {
        $h = (Get-FileHash $script:book).Hash
        foreach ($v in "A$([char]1)B", "A$([char]0xFFFE)B") {
            Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A2", "--value", $v) | Out-Null
            $script:exitCode | Should Be 2
        }
        (Get-FileHash $script:book).Hash | Should Be $h
    }

    It "refuses a merged cell that is not the top-left anchor but allows the anchor" {
        $ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
        Set-SheetXml $script:book ('<worksheet ' + $ns + '><sheetData><row r="2"/></sheetData><mergeCells count="1"><mergeCell ref="A2:B3"/></mergeCells></worksheet>')
        $h = (Get-FileHash $script:book).Hash
        foreach ($c in "B2", "A3", "B3") {
            Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", $c, "--value", "T") | Out-Null
            $script:exitCode | Should Be 2
        }
        (Get-FileHash $script:book).Hash | Should Be $h
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A2", "--value", "T") | Out-Null
        $script:exitCode | Should Be 0
    }

    It "grows the worksheet dimension to include a new cell outside it" {
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "D5", "--value", "T") | Out-Null
        (Get-Sheet $script:book).Contains('<dimension ref="A1:D5"/>') | Should Be $true
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "B2", "--value", "T") | Out-Null
        $script:exitCode | Should Be 2
        (Get-Sheet $script:book).Contains('<dimension ref="A1:D5"/>') | Should Be $true
    }

    It "treats paired mergeCell and dimension elements like self-closing ones" {
        $ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
        Set-SheetXml $script:book ('<worksheet ' + $ns + '><dimension ref="A1:B3"></dimension><sheetData><row r="2"/></sheetData><mergeCells count="1"><mergeCell ref="A2:B3"></mergeCell></mergeCells></worksheet>')
        $h = (Get-FileHash $script:book).Hash
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "B2", "--value", "T") | Out-Null
        $script:exitCode | Should Be 2
        (Get-FileHash $script:book).Hash | Should Be $h
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "D5", "--value", "T") | Out-Null
        $script:exitCode | Should Be 0
        (Get-Sheet $script:book).Contains('<dimension ref="A1:D5"></dimension>') | Should Be $true
    }

    It "matches attributes structurally, not inside other attribute values, and refuses prefixed or duplicate forms" {
        $ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
        Set-SheetXml $script:book ('<worksheet ' + $ns + '><sheetData><row r="1"><c ext="a&gt;b r=''B1''" r="A1"/><c ext="x>y r=''B1''" r="B1"/></row></sheetData></worksheet>')
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "B1", "--value", "T") | Out-Null
        $script:exitCode | Should Be 0
        (Get-Sheet $script:book).Contains('<c ext="a&gt;b r=''B1''" r="A1"/>') | Should Be $true
        (Get-Sheet $script:book).Contains('<c ext="x>y r=''B1''" r="B1" t="inlineStr"><is><t>T</t></is></c>') | Should Be $true

        foreach ($sheet in ('<sheetData><row r="1"><c r="A1" r="B1"/></row></sheetData>'),
                           ('<x:mergeCells xmlns:x="u"><x:mergeCell ref="A1:B2"/></x:mergeCells><sheetData/>')) {
            Set-SheetXml $script:book ('<worksheet ' + $ns + '>' + $sheet + '</worksheet>')
            $h = (Get-FileHash $script:book).Hash
            Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "B1", "--value", "T") | Out-Null
            $script:exitCode | Should Be 2
            (Get-FileHash $script:book).Hash | Should Be $h
        }
    }

    It "enforces Excel's address bounds (XFD1048576 is the last cell)" {
        $h = (Get-FileHash $script:book).Hash
        foreach ($c in "A1048577", "XFE1", "A0", ("A1" + "0" * 5000), (("A" * 5000) + "1")) {
            Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", $c, "--value", "T") | Out-Null
            $script:exitCode | Should Be 2
        }
        (Get-FileHash $script:book).Hash | Should Be $h
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "XFD1048576", "--value", "T") | Out-Null
        $script:exitCode | Should Be 0
    }

    It "ignores sheet elements outside the sheets list but refuses an ambiguous sheet name inside it" {
        $ns = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
        $head = '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" ' + $ns + '><sheets><sheet name="Report" sheetId="1" r:id="rId7"/><sheet name="Other" sheetId="2" r:id="rId8"/>'
        Set-Part $script:book "xl/workbook.xml" ($head + '</sheets><extLst><ext uri="u"><sheet name="Report" sheetId="9" r:id="rId8"/></ext></extLst></workbook>')
        $before = Get-Parts $script:book
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A2", "--value", "T") | Out-Null
        $script:exitCode | Should Be 0
        $after = Get-Parts $script:book
        $after.'xl/worksheets/sheet2.xml' | Should Be $before.'xl/worksheets/sheet2.xml'
        $after.'xl/worksheets/sheet1.xml' | Should Not Be $before.'xl/worksheets/sheet1.xml'

        Set-Part $script:book "xl/workbook.xml" ($head + '<sheet name="Report" sheetId="3" r:id="rId8"/></sheets></workbook>')
        $h = (Get-FileHash $script:book).Hash
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A3", "--value", "T") | Out-Null
        $script:exitCode | Should Be 2
        (Get-FileHash $script:book).Hash | Should Be $h
    }

    It "resolves sheets structurally by namespace and context and refuses undefined entities in workbook or relationship XML" {
        $r = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
        $m = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
        Set-Part $script:book "xl/workbook.xml" ('<x:workbook xmlns:x="' + $m + '" ' + $r + '><x:sheets><x:sheet name="Report" sheetId="1" r:id="rId7"/><x:sheet name="Other" sheetId="2" r:id="rId8"/></x:sheets><x:extLst><x:ext uri="u"><sheets xmlns="' + $m + '"><sheet name="Report" r:id="rId8"/></sheets></x:ext></x:extLst></x:workbook>')
        $before = Get-Parts $script:book
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A2", "--value", "T") | Out-Null
        $script:exitCode | Should Be 0
        $after = Get-Parts $script:book
        $after.'xl/worksheets/sheet2.xml' | Should Be $before.'xl/worksheets/sheet2.xml'
        $after.'xl/worksheets/sheet1.xml' | Should Not Be $before.'xl/worksheets/sheet1.xml'

        $bad = @(
            @('xl/workbook.xml', ('<workbook xmlns="' + $m + '" ' + $r + '><sheets><sheet name="Report&undef;" r:id="rId7"/><sheet name="Report" r:id="rId7"/></sheets></workbook>')),
            @('xl/_rels/workbook.xml.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId7" Type="&undef;" Target="worksheets/sheet1.xml"/></Relationships>')
        )
        foreach ($b in $bad) {
            Set-Part $script:book $b[0] $b[1]
            $h = (Get-FileHash $script:book).Hash
            Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A3", "--value", "T") | Out-Null
            $script:exitCode | Should Be 2
            (Get-FileHash $script:book).Hash | Should Be $h
        }
    }

    It "rewrites only the dimension ref attribute, not other attribute values that mention ref" {
        $ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
        Set-SheetXml $script:book ('<worksheet ' + $ns + '><dimension xmlns:x14=''u'' x14:note="ref=''A1''" ref = ''A1:B3''/><sheetData/></worksheet>')
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "D5", "--value", "T") | Out-Null
        (Get-Sheet $script:book).Contains('<dimension xmlns:x14=''u'' x14:note="ref=''A1''" ref = ''A1:D5''/>') | Should Be $true
    }

    It "refuses a cell inside an array-formula or data-table range" {
        $ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
        foreach ($f in '<f t="array" ref="A2:B3">1</f>', '<f t="dataTable" ref="A2:B3" dt2D="1"/>', '<f t="array">1</f>') {
            Set-SheetXml $script:book ('<worksheet ' + $ns + '><sheetData><row r="2"><c r="A2">' + $f + '<v>1</v></c><c r="B2"/></row></sheetData></worksheet>')
            $h = (Get-FileHash $script:book).Hash
            Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "B2", "--value", "T") | Out-Null
            $script:exitCode | Should Be 2
            (Get-FileHash $script:book).Hash | Should Be $h
        }
        Set-SheetXml $script:book ('<worksheet ' + $ns + '><sheetData><row r="2"><c r="A2"><f t="array" ref="A2:B3">1</f><v>1</v></c></row></sheetData></worksheet>')
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "D2", "--value", "T") | Out-Null
        $script:exitCode | Should Be 0
    }

    It "decodes attribute values and refuses unordered rows or cells that could hide an occupied cell" {
        $ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
        $cases = @(
            '<row r="2"><c r="A2"><f t="&#97;rray" ref="A2:B3">1</f></c><c r="B2"/></row>',
            '<row r="2"><c r="C2"/><c r="B2"><f>1</f><v>1</v></c></row>',
            '<row r="2"><c r="B2"/><c r="B2"><f>1</f><v>1</v></c></row>',
            '<row r="3"/><row r="2"><c r="B2"><f>1</f></c></row>',
            '<row r="2"><c r="B3"/></row>'
        )
        foreach ($c in $cases) {
            Set-SheetXml $script:book ('<worksheet ' + $ns + '><sheetData>' + $c + '</sheetData></worksheet>')
            $h = (Get-FileHash $script:book).Hash
            Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "B2", "--value", "T") | Out-Null
            $script:exitCode | Should Be 2
            (Get-FileHash $script:book).Hash | Should Be $h
        }
    }

    It "validates the whole worksheet with a real XML parser and refuses malformed content, undefined entities and cross-row references" {
        $ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
        $cases = @(
            '<sheetData><row r="2"><c r="A2"/></row><row r="5"><c r="B2"><f>1</f><v>1</v></c></row></sheetData>',
            '<sheetData><row r="2"><c r="A2"><f t="&my-ent;" ref="A2:B3">1</f></c><c r="B2"/></row></sheetData>',
            '<sheetData><row r="2"><c r="B2"/></row><row r="3"><c r="B2"/></row></sheetData>',
            '<sheetData><row r="2"><c r="B2"/></row><row r="3"><c r="A3"><v>&undefined;</v></c></row></sheetData>',
            '<sheetData><row r="2"><c r="B2"/></row><row r="3"><c r="A3"></row></sheetData>'
        )
        foreach ($c in $cases) {
            Set-SheetXml $script:book ('<worksheet ' + $ns + '>' + $c + '</worksheet>')
            $h = (Get-FileHash $script:book).Hash
            Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "B2", "--value", "T") | Out-Null
            $script:exitCode | Should Be 2
            (Get-FileHash $script:book).Hash | Should Be $h
        }
    }

    It "refuses non-UTF-8 workbook, relationship and worksheet XML (including a UTF-16 DTD) cleanly and unchanged" {
        $m = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
        $wb = '<?xml version="1.0" encoding="UTF-16"?><!DOCTYPE workbook [<!ENTITY e "x">]><workbook xmlns="' + $m + '" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Report" r:id="rId7"/></sheets></workbook>'
        $sheet = '<?xml version="1.0" encoding="UTF-16"?><worksheet xmlns="' + $m + '"><sheetData/></worksheet>'
        $rels = '<?xml version="1.0" encoding="UTF-16"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId7" Target="worksheets/sheet1.xml"/></Relationships>'
        foreach ($c in @(@('xl/workbook.xml', $wb), @('xl/worksheets/sheet1.xml', $sheet), @('xl/_rels/workbook.xml.rels', $rels))) {
            New-Workbook $script:book
            $enc = New-Object System.Text.UnicodeEncoding($false, $true)
            $bytes = [Convert]::ToBase64String($enc.GetPreamble() + $enc.GetBytes($c[1]))
            & python -c "import sys,base64,zipfile,shutil,os;src=sys.argv[1];n=sys.argv[2];d=base64.b64decode(sys.argv[3]);tmp=src+'.t';zi=zipfile.ZipFile(src);zo=zipfile.ZipFile(tmp,'w')
for i in zi.infolist(): zo.writestr(i, d if i.filename==n else zi.read(i.filename))
zo.close();zi.close();os.replace(tmp,src)" $script:book $c[0] $bytes
            $h = (Get-FileHash $script:book).Hash
            $out = Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A2", "--value", "T")
            $script:exitCode | Should Be 2
            (Get-FileHash $script:book).Hash | Should Be $h
        }
    }

    It "refuses values over Excel's cell limits (32,767 characters, 253 line feeds) unchanged and accepts the exact limits" {
        $py = @'
import sys, json, importlib.util, io, contextlib
s = importlib.util.spec_from_file_location("e", sys.argv[1]); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
cases = {"chars_ok": "a" * 32767, "chars_over": "a" * 32768, "lf_ok": "\n".join(["x"] * 254), "lf_over": "\n".join(["x"] * 255),
         "bmp_pair_ok": "\U0001F600" * 16383 + "a", "bmp_pair_over": "\U0001F600" * 16384}
out = {}
for name, v in cases.items():
    try:
        m.edit_sheet('<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData/></worksheet>', "A1", v)
        out[name] = "edited"
    except m.Refused:
        out[name] = "refused"
print(json.dumps(out))
'@
        $r = $py | python - $script:editor | ConvertFrom-Json
        $r.chars_ok | Should Be "edited"
        $r.chars_over | Should Be "refused"
        $r.lf_ok | Should Be "edited"
        $r.lf_over | Should Be "refused"
        $r.bmp_pair_ok | Should Be "edited"
        $r.bmp_pair_over | Should Be "refused"

        $h = (Get-FileHash $script:book).Hash
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A2", "--value", ((1..255 | ForEach-Object { "x" }) -join "`n")) | Out-Null
        $script:exitCode | Should Be 2
        (Get-FileHash $script:book).Hash | Should Be $h
    }

    It "refuses a workbook with duplicate ZIP part names" {
        & python -W ignore -c "import sys,zipfile;z=zipfile.ZipFile(sys.argv[1],'a');z.writestr('xl/styles.xml',b'<other/>');z.close()" $script:book
        $h = (Get-FileHash $script:book).Hash
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A2", "--value", "T") | Out-Null
        $script:exitCode | Should Be 2
        (Get-FileHash $script:book).Hash | Should Be $h
    }

    It "preserves the ZIP archive comment" {
        & python -c "import sys,zipfile;z=zipfile.ZipFile(sys.argv[1],'a');z.comment=b'keep me';z.close()" $script:book
        Invoke-Editor @("--workbook", $script:book, "--sheet", "Report", "--cell", "A2", "--value", "T") | Out-Null
        & python -c "import sys,zipfile;print(zipfile.ZipFile(sys.argv[1]).comment.decode())" $script:book | Should Be "keep me"
    }

    It "matches git-tracked files literally, so a bracketed name is not matched by another tracked file" {
        $repo = Join-Path $script:work "repo2"
        New-Item -ItemType Directory $repo | Out-Null
        New-Workbook (Join-Path $repo "Report1.xlsm")
        $target = Join-Path $repo "Report[1].xlsm"
        New-Workbook $target
        & git -C $repo init -q
        & git -C $repo add Report1.xlsm
        $r = Invoke-Editor @("--workbook", $target, "--sheet", "Report", "--cell", "A2", "--value", "T")
        $r.status | Should Be "edited"
        $r.backup | Should Not BeNullOrEmpty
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
