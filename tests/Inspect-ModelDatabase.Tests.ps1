Describe "saved ModelData.db3 unit inspection" {
    BeforeAll {
        $script:repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
        $script:inspector = Join-Path $script:repoRoot "scripts\Inspect-ModelDatabase.py"
        $script:python = "python"

        function New-SyntheticDatabase {
            param([string]$Path)

            $code = @'
import sqlite3
import sys

connection = sqlite3.connect(sys.argv[1])
connection.executescript("""
CREATE TABLE "$Revisions" (RevNo INTEGER, ModelTblState TEXT, ConnectTblState TEXT);
INSERT INTO "$Revisions" VALUES (1, 'Done', 'Done');
INSERT INTO "$Revisions" VALUES (2, 'Done', 'In Progress');
INSERT INTO "$Revisions" VALUES (3, 'Done', 'Done');
CREATE TABLE "$Models" (RevNo INTEGER, Tag TEXT, Class TEXT);
INSERT INTO "$Models" VALUES (1, 'CT01', 'CoolingTower');
INSERT INTO "$Models" VALUES (1, 'HX01', 'SimpleHX');
INSERT INTO "$Models" VALUES (2, 'CT01', 'CoolingTower');
INSERT INTO "$Models" VALUES (2, 'HX01', 'SimpleHX');
INSERT INTO "$Models" VALUES (3, 'CT01', 'CoolingTower');
INSERT INTO "$Models" VALUES (3, 'HX01', 'SimpleHX');
INSERT INTO "$Models" VALUES (3, 'H01', 'SimpleHeater');
INSERT INTO "$Models" VALUES (3, 'F01', 'FeederSink');
INSERT INTO "$Models" VALUES (3, 'F02', 'FeederSink');
INSERT INTO "$Models" VALUES (3, 'F03', 'FeederSink');
INSERT INTO "$Models" VALUES (3, 'F04', 'FeederSink');
INSERT INTO "$Models" VALUES (3, 'F05', 'FeederSink');
INSERT INTO "$Models" VALUES (3, 'F06', 'FeederSink');
INSERT INTO "$Models" VALUES (3, 'F07', 'FeederSink');
INSERT INTO "$Models" VALUES (3, 'F08', 'FeederSink');
INSERT INTO "$Models" VALUES (3, 'F09', 'FeederSink');
INSERT INTO "$Models" VALUES (3, 'STC01', 'SetTagControl');
INSERT INTO "$Models" VALUES (3, 'P01', 'Pipe');
INSERT INTO "$Models" VALUES (3, 'P02', 'Pipe');
CREATE TABLE "CoolingTower" (RevNo INTEGER, Tag TEXT);
INSERT INTO "CoolingTower" VALUES (3, 'CT01');
CREATE TABLE "SimpleHX" (RevNo INTEGER, Tag TEXT);
INSERT INTO "SimpleHX" VALUES (3, 'HX01');
CREATE TABLE "SimpleHeater" (RevNo INTEGER, Tag TEXT);
INSERT INTO "SimpleHeater" VALUES (3, 'H01');
CREATE TABLE "FeederSink" (RevNo INTEGER, Tag TEXT);
INSERT INTO "FeederSink" VALUES (3, 'F01');
INSERT INTO "FeederSink" VALUES (3, 'F02');
INSERT INTO "FeederSink" VALUES (3, 'F03');
INSERT INTO "FeederSink" VALUES (3, 'F04');
INSERT INTO "FeederSink" VALUES (3, 'F05');
INSERT INTO "FeederSink" VALUES (3, 'F06');
INSERT INTO "FeederSink" VALUES (3, 'F07');
INSERT INTO "FeederSink" VALUES (3, 'F08');
INSERT INTO "FeederSink" VALUES (3, 'F09');
CREATE TABLE "SetTagControl" (RevNo INTEGER, Tag TEXT);
INSERT INTO "SetTagControl" VALUES (3, 'STC01');
CREATE TABLE "Pipe" (RevNo INTEGER, Tag TEXT);
INSERT INTO "Pipe" VALUES (3, 'P01');
INSERT INTO "Pipe" VALUES (3, 'P02');
""")
connection.commit()
connection.close()
'@
            & $script:python -c $code $Path
            if ($LASTEXITCODE -ne 0) { throw "Synthetic database creation failed" }
        }
    }

    It "lists unit tags from the latest complete saved revision" {
        $database = Join-Path $TestDrive "ModelData.db3"
        New-SyntheticDatabase -Path $database

        $json = & $script:python $script:inspector --database $database
        $LASTEXITCODE | Should Be 0
        $result = $json | ConvertFrom-Json

        $result.status | Should Be "ok"
        $result.revision | Should Be 3
        $result.units.Count | Should Be 15
        ($result.units | Where-Object { $_.tag -eq "CT01" }).class | Should Be "CoolingTower"
        ($result.units | Where-Object { $_.tag -eq "STC01" }).class | Should Be "SetTagControl"
        ($result.units | Where-Object { $_.class -eq "FeederSink" }).Count | Should Be 9
    }

    It "reports unavailable saved state instead of an empty model" {
        $database = Join-Path $TestDrive "NoComplete.db3"
        $code = @'
import sqlite3, sys
c = sqlite3.connect(sys.argv[1])
c.executescript("""
CREATE TABLE "$Revisions" (RevNo INTEGER, ModelTblState TEXT, ConnectTblState TEXT);
INSERT INTO "$Revisions" VALUES (4, 'Done', 'In Progress');
CREATE TABLE "$Models" (RevNo INTEGER, Tag TEXT, Class TEXT);
""")
c.commit()
c.close()
'@
        & $script:python -c $code $database

        $json = & $script:python $script:inspector --database $database
        $LASTEXITCODE | Should Be 2
        $result = $json | ConvertFrom-Json
        $result.status | Should Be "unavailable"
        $result.units.Count | Should Be 0
    }

    It "refuses UPDATE queries and leaves the database unchanged" {
        $database = Join-Path $TestDrive "ReadOnly.db3"
        New-SyntheticDatabase -Path $database
        $before = (Get-FileHash -LiteralPath $database -Algorithm SHA256).Hash

        $output = & $script:python $script:inspector --database $database --query "UPDATE `$Models SET Tag='CHANGED' WHERE RevNo=3" 2>&1
        $LASTEXITCODE | Should Be 3
        ($output -join "`n") | Should Match "(?i)refused"

        $after = (Get-FileHash -LiteralPath $database -Algorithm SHA256).Hash
        $after | Should Be $before
    }

    It "re-reads the database for each invocation" {
        $database = Join-Path $TestDrive "Reread.db3"
        New-SyntheticDatabase -Path $database

        $first = & $script:python $script:inspector --database $database | ConvertFrom-Json
        $code = @'
import sqlite3, sys
c = sqlite3.connect(sys.argv[1])
c.execute('INSERT INTO "$Models" VALUES (3, ?, ?)', ('H02', 'SimpleHeater'))
c.execute('INSERT INTO "SimpleHeater" VALUES (3, ?)', ('H02',))
c.commit()
c.close()
'@
        & $script:python -c $code $database
        $second = & $script:python $script:inspector --database $database | ConvertFrom-Json

        $first.units.Count | Should Be 15
        $second.units.Count | Should Be 16
    }

    It "asks for one project when two .spf folders are in the workspace" {
        $workspace = Join-Path $TestDrive "Workspace"
        New-Item -ItemType Directory -Force -Path (Join-Path $workspace "One.spf") | Out-Null
        New-Item -ItemType Directory -Force -Path (Join-Path $workspace "Two.spf") | Out-Null

        $json = & $script:python $script:inspector --workspace $workspace
        $LASTEXITCODE | Should Be 4
        $result = $json | ConvertFrom-Json
        $result.status | Should Be "ambiguous"
        $result.projects.Count | Should Be 2
    }
}
