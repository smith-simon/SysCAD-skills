Describe "saved reaction inspection" {
    BeforeAll {
        $script:repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
        $script:inspector = Join-Path $script:repoRoot "scripts\Inspect-Reactions.py"

        function New-SyntheticProject {
            param(
                [string]$Root,
                [string[]]$SpecieLines = @("S0001=Specie,,,NiO(s),NiO(s),Auto", "S0002=Specie,,,H2O(l),H2O(l),Auto"),
                [string[]]$DatabaseSpecies = @("NiO(s)", "H2O(l)"),
                [switch]$NoDatabase,
                [switch]$WithSpeciesIni,
                [ValidateSet("Reactions", "RootRegistered", "RootUnregistered")][string]$IniAt = "Reactions"
            )

            $project = Join-Path $Root "Demo.spf"
            New-Item -ItemType Directory -Force (Join-Path $project "Reactions"), (Join-Path $Root "CfgFiles") | Out-Null
            $spj = @("[General]", 'PrjSolverMode=Dynamic', 'CfgFile=$Prj\..\CfgFiles\Demo.cfg', "[Other_Files]", 'F0=$Prj\Project.spj')
            if ($WithSpeciesIni -and $IniAt -eq "RootRegistered") { $spj += 'F1=$Prj\SpeciesData.ini' }
            Set-Content (Join-Path $project "Project.spj") $spj
            Set-Content (Join-Path $Root "CfgFiles\Demo.cfg") (@("[SpecieList]", "Sequence=0", "S0000=Text,,============== Solids,,,,") + $SpecieLines)
            Set-Content (Join-Path $project "Reactions\A.rct") @(
                "; Filename: A.rct", "Reactions:", "",
                ";RC1", "1 NiO(s) + 2 H2SO4(aq) = 1 NiSO4(aq) + 1 H2O(l)", " Extent : Fraction NiO(s) Rate = 0.99", "",
                "2 H2O(l) = 2 H2(g) + 1 O2(g)  Extent : msFlow H2O(l) = 5", "",
                "HeatExchange: Ambient=50", "End")
            if ($WithSpeciesIni) {
                $iniFolder = if ($IniAt -eq "Reactions") { Join-Path $project "Reactions" } else { $project }
                Set-Content (Join-Path $iniFolder "SpeciesData.ini") @("[Species]", "S000=Specie,Sulphuric,H2SO4(aq),Liquid,98.0")
            }
            if (-not $NoDatabase) {
                $dbCode = @'
import re, sqlite3, sys
c = sqlite3.connect(sys.argv[1])
c.execute("CREATE TABLE SpeciesData (LongName TEXT, Component TEXT, ShortName TEXT, Phase TEXT)")
for tag in sys.argv[2:]:
    m = re.fullmatch(r"(.+)\((\w+)\)", tag)
    c.execute("INSERT INTO SpeciesData VALUES (?,?,?,?)", (tag, m.group(1), m.group(1), m.group(2)))
c.commit(); c.close()
'@
                & python -c $dbCode (Join-Path $Root "CfgFiles\SysCAD.93.db3") @DatabaseSpecies
                if ($LASTEXITCODE -ne 0) { throw "Synthetic species database creation failed" }
            }

            $db = Join-Path $project "ModelData.db3"
            $code = @'
import sqlite3, sys
c = sqlite3.connect(sys.argv[1])
c.executescript("""
CREATE TABLE "$Revisions" (RevNo INTEGER, ModelTblState TEXT, ConnectTblState TEXT);
INSERT INTO "$Revisions" VALUES (1, 'Done', 'Done');
INSERT INTO "$Revisions" VALUES (2, 'Done', 'Done');
INSERT INTO "$Revisions" VALUES (3, 'Done', 'In Progress');
CREATE TABLE "SR_Cfg" (RevNo INTEGER, Tag TEXT, RCT_Name TEXT);
INSERT INTO "SR_Cfg" VALUES (1, 'OLD.Cont.RB', '$Prj\\Reactions\\Old.rct');
INSERT INTO "SR_Cfg" VALUES (2, 'R1.Cont.RB', '$Prj\\Reactions\\A.rct');
INSERT INTO "SR_Cfg" VALUES (2, 'R2.Cont.RB', '$Prj\\Reactions\\A.rct');
INSERT INTO "SR_Cfg" VALUES (2, 'R3.Cont.RB', '$Prj\\Reactions\\Gone.rct');
INSERT INTO "SR_Cfg" VALUES (3, 'NEW.Cont.RB', '$Prj\\Reactions\\A.rct');
""")
c.commit(); c.close()
'@
            & python -c $code $db
            if ($LASTEXITCODE -ne 0) { throw "Synthetic database creation failed" }
            $project
        }

        function Invoke-Inspector {
            param([string]$Project)
            $json = & python $script:inspector --project $Project
            $script:exitCode = $LASTEXITCODE
            $json | ConvertFrom-Json
        }
    }

    BeforeEach {
        $script:work = Join-Path ([IO.Path]::GetTempPath()) ("syscad-rct-" + [guid]::NewGuid())
        New-Item -ItemType Directory $script:work | Out-Null
    }

    AfterEach {
        Remove-Item -Recurse -Force $script:work -ErrorAction SilentlyContinue
    }

    It "reports which units use which reaction files with equations and extents from the latest complete revision" {
        $project = New-SyntheticProject $script:work
        $result = Invoke-Inspector $project

        $result.status | Should Be "ok"
        $result.revision | Should Be 2
        $a = $result.files | Where-Object { $_.file -like "*A.rct" }
        ($a.units -join ",") | Should Be "R1.Cont.RB,R2.Cont.RB"
        $a.reactions.Count | Should Be 2
        $a.reactions[0].equation | Should Be "1 NiO(s) + 2 H2SO4(aq) = 1 NiSO4(aq) + 1 H2O(l)"
        $a.reactions[0].extent | Should Be "Fraction NiO(s) Rate = 0.99"
        $a.reactions[1].equation | Should Be "2 H2O(l) = 2 H2(g) + 1 O2(g)"
        $a.reactions[1].extent | Should Be "msFlow H2O(l) = 5"
    }

    It "reports a missing reaction file instead of substituting another" {
        $project = New-SyntheticProject $script:work
        $result = Invoke-Inspector $project

        $gone = $result.files | Where-Object { $_.file -like "*Gone.rct" }
        $gone.error | Should Match "not found"
        $gone.reactions.Count | Should Be 0
    }

    It "distinguishes species not selected in the Cfg from species absent from the database, and never calls a species present from the Cfg alone" {
        $selected = @("S1=Specie,,,NiO(s),NiO(s),Auto", "S2=Specie,,,H2O(l),H2O(l),Auto", "S3=Specie,,,O2(g),O2(g),Auto")
        $project = New-SyntheticProject $script:work -SpecieLines $selected -DatabaseSpecies @("NiO(s)", "H2O(l)", "H2SO4(aq)", "NiSO4(aq)", "H2(g)")
        $result = Invoke-Inspector $project

        $a = $result.files | Where-Object { $_.file -like "*A.rct" }
        ($a.present -join ",") | Should Be "H2O(l),NiO(s)"
        ($a.notSelectedInCfg -join ",") | Should Be "H2(g),H2SO4(aq),NiSO4(aq)"
        ($a.notInDatabase -join ",") | Should Be "O2(g)"
        ($result.cfg.selectedSpecies -join ",") | Should Be "H2O(l),NiO(s),O2(g)"
        ($result.files.units -contains "NiO(s)") | Should Be $false
    }

    It "considers a project SpeciesData.ini without treating it as database membership" {
        $project = New-SyntheticProject $script:work -WithSpeciesIni
        $result = Invoke-Inspector $project

        $a = $result.files | Where-Object { $_.file -like "*A.rct" }
        ($a.projectSpeciesData -join ",") | Should Be "H2SO4(aq)"
        ($a.present -contains "H2SO4(aq)") | Should Be $false
        ($a.notInDatabase -contains "H2SO4(aq)") | Should Be $true
        ($result.unsupportedChecks -join " ") | Should Match "(?i)effective.+propert"
    }

    It "reports the species database as unavailable and claims nothing present when it is missing" {
        $project = New-SyntheticProject $script:work -NoDatabase
        $result = Invoke-Inspector $project

        $result.speciesDatabase.error | Should Match "not found"
        $a = $result.files | Where-Object { $_.file -like "*A.rct" }
        $a.present.Count | Should Be 0
        $a.notInDatabase.Count | Should Be 0
        ($a.speciesStatus | Where-Object { $_.species -eq "NiO(s)" }).inDatabase | Should Be $null
        ($result.unsupportedChecks -join " ") | Should Match "(?i)hardwired"
    }

    It "reads SpeciesData.ini from the observed Reactions location and says that location is not officially documented" {
        $project = New-SyntheticProject $script:work -WithSpeciesIni
        $result = Invoke-Inspector $project

        $result.speciesDataIni.exists | Should Be $true
        $result.speciesDataIni.source | Should Match "(?i)observed"
        $result.speciesDataIni.path | Should Match "Reactions"
        ($result.unsupportedChecks -join " ") | Should Match "(?i)SpeciesData\.ini location.+not.+documented"
    }

    It "uses a SpeciesData.ini listed in Project.spj and does not guess an unlisted one elsewhere" {
        $listed = New-SyntheticProject $script:work -WithSpeciesIni -IniAt RootRegistered
        $r = Invoke-Inspector $listed
        $r.speciesDataIni.source | Should Match "Project\.spj"
        $r.speciesDataIni.path | Should Not Match "Reactions"
        ($r.files | Where-Object { $_.file -like "*A.rct" }).projectSpeciesData.Count | Should Be 1

        Remove-Item -Recurse -Force $script:work\*
        $unlisted = New-SyntheticProject $script:work -WithSpeciesIni -IniAt RootUnregistered
        $r2 = Invoke-Inspector $unlisted
        $r2.speciesDataIni.exists | Should Be $false
        ($r2.files | Where-Object { $_.file -like "*A.rct" }).projectSpeciesData.Count | Should Be 0
    }

    It "says the species selection is unavailable when the Cfg cannot be read, rather than guessing" {
        $project = New-SyntheticProject $script:work
        Remove-Item (Join-Path $script:work "CfgFiles\Demo.cfg")
        $result = Invoke-Inspector $project

        $result.cfg.error | Should Match "not found"
        $a = $result.files | Where-Object { $_.file -like "*A.rct" }
        $a.present.Count | Should Be 0
        $a.notSelectedInCfg.Count | Should Be 0
        $result.status | Should Be "ok"
    }
}
