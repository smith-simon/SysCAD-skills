Describe "saved reaction inspection" {
    BeforeAll {
        $script:repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
        $script:inspector = Join-Path $script:repoRoot "scripts\Inspect-Reactions.py"

        function New-SyntheticProject {
            param([string]$Root, [string[]]$SpecieLines = @("S0001=Specie,,,NiO(s),NiO(s),Auto", "S0002=Specie,,,H2O(l),H2O(l),Auto"), [switch]$WithSpeciesIni)

            $project = Join-Path $Root "Demo.spf"
            New-Item -ItemType Directory -Force (Join-Path $project "Reactions"), (Join-Path $Root "CfgFiles") | Out-Null
            Set-Content (Join-Path $project "Project.spj") @("[General]", 'PrjSolverMode=Dynamic', 'CfgFile=$Prj\..\CfgFiles\Demo.cfg')
            Set-Content (Join-Path $Root "CfgFiles\Demo.cfg") (@("[SpecieList]", "Sequence=0", "S0000=Text,,============== Solids,,,,") + $SpecieLines)
            Set-Content (Join-Path $project "Reactions\A.rct") @(
                "; Filename: A.rct", "Reactions:", "",
                ";RC1", "1 NiO(s) + 2 H2SO4(aq) = 1 NiSO4(aq) + 1 H2O(l)", " Extent : Fraction NiO(s) Rate = 0.99", "",
                "2 H2O(l) = 2 H2(g) + 1 O2(g)  Extent : msFlow H2O(l) = 5", "",
                "HeatExchange: Ambient=50", "End")
            if ($WithSpeciesIni) {
                Set-Content (Join-Path $project "Reactions\SpeciesData.ini") @("[Species]", "S000=Specie,Sulphuric,H2SO4(aq),Liquid,98.0")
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

    It "reports reaction species missing from the Cfg selection, flags project overrides, and never lists species as units" {
        $project = New-SyntheticProject $script:work -WithSpeciesIni
        $result = Invoke-Inspector $project

        $a = $result.files | Where-Object { $_.file -like "*A.rct" }
        ($a.missingSpecies -join ",") | Should Be "H2(g),H2SO4(aq),NiSO4(aq),O2(g)"
        ($a.projectSpeciesData -join ",") | Should Be "H2SO4(aq)"
        ($result.cfg.selectedSpecies -join ",") | Should Be "H2O(l),NiO(s)"
        ($result.files.units -contains "NiO(s)") | Should Be $false
    }

    It "does not report a species as missing when the Cfg selects it" {
        $all = @("S1=Specie,,,NiO(s),NiO(s),Auto", "S2=Specie,,,H2O(l),H2O(l),Auto", "S3=Specie,,,H2SO4(aq),H2SO4(aq),Auto", "S4=Specie,,,NiSO4(aq),NiSO4(aq),Auto", "S5=Specie,,,H2(g),H2(g),Auto", "S6=Specie,,,O2(g),O2(g),Auto")
        $project = New-SyntheticProject $script:work -SpecieLines $all
        $result = Invoke-Inspector $project

        $a = $result.files | Where-Object { $_.file -like "*A.rct" }
        $a.missingSpecies.Count | Should Be 0
    }

    It "says the species selection is unavailable when the Cfg cannot be read, rather than guessing" {
        $project = New-SyntheticProject $script:work
        Remove-Item (Join-Path $script:work "CfgFiles\Demo.cfg")
        $result = Invoke-Inspector $project

        $result.cfg.error | Should Match "not found"
        $a = $result.files | Where-Object { $_.file -like "*A.rct" }
        $a.missingSpecies.Count | Should Be 0
        $result.status | Should Be "ok"
    }
}
