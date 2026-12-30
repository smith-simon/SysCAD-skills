Describe "Prepare-SysCADTestProjects" {
    BeforeEach {
        $script:root = Join-Path $env:TEMP ("SysCAD-Test-" + [guid]::NewGuid())
        $script:source = Join-Path $root "Source"
        $script:destination = Join-Path $root "WorkingCopies"

        New-Item -ItemType Directory -Force -Path (
            Join-Path $source "Examples\03 UnitModels\Cooling Tower Example.spf"
        ) | Out-Null
        New-Item -ItemType Directory -Force -Path (
            Join-Path $source "Examples\03 UnitModels\CfgFiles"
        ) | Out-Null
        New-Item -ItemType Directory -Force -Path (
            Join-Path $source "ExamplesDynamic\Dynamic Plant Example.spf"
        ) | Out-Null
        New-Item -ItemType Directory -Force -Path (
            Join-Path $source "ExamplesDynamic\CfgFiles"
        ) | Out-Null
        New-Item -ItemType Directory -Force -Path (
            Join-Path $source "ExamplesDynamic\Foundry Example.spf"
        ) | Out-Null

        Set-Content -Path (Join-Path $source "Examples\03 UnitModels\Cooling Tower Example.spf\Project.spj") -Value @(
            "PrjSolverMode=ProBal",
            "CfgFile=`$Prj\..\CfgFiles\General Example.cfg"
        )
        Set-Content -Path (Join-Path $source "Examples\03 UnitModels\CfgFiles\General Example.cfg") -Value "cfg"
        Set-Content -Path (Join-Path $source "Examples\03 UnitModels\CfgFiles\SysCAD.93.db3") -Value "species"
        Set-Content -Path (Join-Path $source "ExamplesDynamic\Dynamic Plant Example.spf\Project.spj") -Value @(
            "PrjSolverMode=Dynamic",
            "CfgFile=`$Prj\..\CfgFiles\Dynamic Example.cfg"
        )
        Set-Content -Path (Join-Path $source "ExamplesDynamic\CfgFiles\Dynamic Example.cfg") -Value "cfg"
        Set-Content -Path (Join-Path $source "ExamplesDynamic\CfgFiles\SysCAD.93.db3") -Value "species"
        Set-Content -Path (Join-Path $source "ExamplesDynamic\Foundry Example.spf\Project.spj") -Value @(
            "PrjSolverMode=Dynamic",
            "CfgFile=`$Prj\..\CfgFiles\Dynamic Foundry Example.cfg"
        )
        Set-Content -Path (Join-Path $source "ExamplesDynamic\CfgFiles\Dynamic Foundry Example.cfg") -Value "cfg"
        Set-Content -Path (Join-Path $source "ExamplesDynamic\Foundry Example.spf\Archive.sac") -Value "archive"
    }

    AfterEach {
        Remove-Item -LiteralPath $root -Recurse -Force -ErrorAction SilentlyContinue
    }

    It "copies ProBal and Dynamic working projects with their Cfg dependencies" {
        & "$PSScriptRoot\..\scripts\Prepare-SysCADTestProjects.ps1" `
            -SysCadRoot $source `
            -DestinationRoot $destination `
            -Reset

        Test-Path (Join-Path $destination "Examples\03 UnitModels\Cooling Tower Example.spf\Project.spj") | Should Be $true
        Test-Path (Join-Path $destination "Examples\03 UnitModels\CfgFiles\General Example.cfg") | Should Be $true
        Test-Path (Join-Path $destination "Examples\03 UnitModels\CfgFiles\SysCAD.93.db3") | Should Be $true
        Test-Path (Join-Path $destination "ExamplesDynamic\Dynamic Plant Example.spf\Project.spj") | Should Be $true
        Test-Path (Join-Path $destination "ExamplesDynamic\CfgFiles\Dynamic Example.cfg") | Should Be $true
        Test-Path (Join-Path $destination "ExamplesDynamic\CfgFiles\SysCAD.93.db3") | Should Be $true
        Test-Path (Join-Path $destination "ExamplesDynamic\Foundry Example.spf\Archive.sac") | Should Be $true
    }

    It "restores the baseline from the installation copy" {
        $script = "$PSScriptRoot\..\scripts\Prepare-SysCADTestProjects.ps1"
        & $script -SysCadRoot $source -DestinationRoot $destination -Reset

        $project = Join-Path $destination "Examples\03 UnitModels\Cooling Tower Example.spf\Project.spj"
        Set-Content -Path $project -Value "changed working copy"

        & $script -SysCadRoot $source -DestinationRoot $destination -Reset

        $restored = Get-Content -Raw -Path $project
        $restored | Should Match "PrjSolverMode=ProBal"
        $restored | Should Match "CfgFile="
    }

    It "refuses reset of an existing directory without a setup marker" {
        New-Item -ItemType Directory -Force -Path $destination | Out-Null
        Set-Content -Path (Join-Path $destination "keep.txt") -Value "do not delete"

        $threw = $false
        try {
            & "$PSScriptRoot\..\scripts\Prepare-SysCADTestProjects.ps1" `
                -SysCadRoot $source `
                -DestinationRoot $destination `
                -Reset
        } catch {
            $threw = $true
        }

        $threw | Should Be $true
        Test-Path (Join-Path $destination "keep.txt") | Should Be $true
    }

    It "refuses reuse of an existing directory with an invalid setup marker" {
        New-Item -ItemType Directory -Force -Path $destination | Out-Null
        Set-Content -Path (Join-Path $destination ".syscad-test-projects.marker") -Value "wrong-marker"
        Set-Content -Path (Join-Path $destination "keep.txt") -Value "do not overwrite"

        $threw = $false
        try {
            & "$PSScriptRoot\..\scripts\Prepare-SysCADTestProjects.ps1" `
                -SysCadRoot $source `
                -DestinationRoot $destination
        } catch {
            $threw = $true
        }

        $threw | Should Be $true
        Test-Path (Join-Path $destination "keep.txt") | Should Be $true
    }

    It "fails when a copied project's configured Cfg cannot be resolved" {
        Remove-Item -LiteralPath (Join-Path $source "Examples\03 UnitModels\CfgFiles\General Example.cfg")

        $threw = $false
        try {
            & "$PSScriptRoot\..\scripts\Prepare-SysCADTestProjects.ps1" `
                -SysCadRoot $source `
                -DestinationRoot $destination `
                -Reset
        } catch {
            $threw = $true
        }

        $threw | Should Be $true
    }
}
