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
            Join-Path $source "Examples\02 Features\Water Treatment (Demand) Example.spf"
        ) | Out-Null
        New-Item -ItemType Directory -Force -Path (
            Join-Path $source "Examples\02 Features\CfgFiles"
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
        New-Item -ItemType Directory -Force -Path (
            Join-Path $source "ExamplesDynamic\Planning Example.spf"
        ) | Out-Null

        Set-Content -Path (Join-Path $source "Examples\03 UnitModels\Cooling Tower Example.spf\Project.spj") -Value @(
            "PrjSolverMode=ProBal",
            "CfgFile=`$Prj\..\CfgFiles\General Example.cfg"
        )
        Set-Content -Path (Join-Path $source "Examples\03 UnitModels\CfgFiles\General Example.cfg") -Value "cfg"
        Set-Content -Path (Join-Path $source "Examples\03 UnitModels\CfgFiles\SysCAD.93.db3") -Value "species"
        Set-Content -Path (Join-Path $source "Examples\02 Features\Water Treatment (Demand) Example.spf\Project.spj") -Value @(
            "PrjSolverMode=ProBal",
            "CfgFile=`$Prj\..\CfgFiles\General Example.cfg"
        )
        Set-Content -Path (Join-Path $source "Examples\02 Features\CfgFiles\General Example.cfg") -Value "water-cfg"
        Set-Content -Path (Join-Path $source "Examples\02 Features\CfgFiles\SysCAD.93.db3") -Value "water-species"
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
        Set-Content -Path (Join-Path $source "ExamplesDynamic\Planning Example.spf\Project.spj") -Value @(
            "PrjSolverMode=Dynamic",
            "CfgFile=`$Prj\..\CfgFiles\Dynamic Planning Example.cfg"
        )
        Set-Content -Path (Join-Path $source "ExamplesDynamic\CfgFiles\Dynamic Planning Example.cfg") -Value "planning-cfg"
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

    It "prepares the Water Treatment project with its own configured Cfg and species database" {
        & "$PSScriptRoot\..\scripts\Prepare-SysCADTestProjects.ps1" `
            -SysCadRoot $source `
            -DestinationRoot $destination

        Test-Path (Join-Path $destination "Examples\02 Features\Water Treatment (Demand) Example.spf\Project.spj") | Should Be $true
        Get-Content -Raw (Join-Path $destination "Examples\02 Features\CfgFiles\General Example.cfg") | Should Match "water-cfg"
        Get-Content -Raw (Join-Path $destination "Examples\02 Features\CfgFiles\SysCAD.93.db3") | Should Match "water-species"
    }

    It "prepares the Planning project with its configured Cfg and species database" {
        & "$PSScriptRoot\..\scripts\Prepare-SysCADTestProjects.ps1" `
            -SysCadRoot $source `
            -DestinationRoot $destination

        Test-Path (Join-Path $destination "ExamplesDynamic\Planning Example.spf\Project.spj") | Should Be $true
        Get-Content -Raw (Join-Path $destination "ExamplesDynamic\CfgFiles\Dynamic Planning Example.cfg") | Should Match "planning-cfg"
        Get-Content -Raw (Join-Path $destination "ExamplesDynamic\CfgFiles\SysCAD.93.db3") | Should Match "species"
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

    It "preserves existing fixtures when a new project's Cfg is missing" {
        $script = "$PSScriptRoot\..\scripts\Prepare-SysCADTestProjects.ps1"
        & $script -SysCadRoot $source -DestinationRoot $destination -Reset

        $project = Join-Path $destination "Examples\03 UnitModels\Cooling Tower Example.spf\Project.spj"
        Set-Content -LiteralPath $project -Value "existing working copy"
        Remove-Item -LiteralPath (Join-Path $source "ExamplesDynamic\CfgFiles\Dynamic Planning Example.cfg")

        foreach ($reset in @($true, $false)) {
            $threw = $false
            $message = ""
            try {
                & $script -SysCadRoot $source -DestinationRoot $destination -Reset:$reset
            } catch {
                $threw = $true
                $message = $_.Exception.Message
            }

            $threw | Should Be $true
            $message | Should Match "Configured Cfg file not found"
            Get-Content -Raw -LiteralPath $project | Should Match "existing working copy"
        }
    }

    It "reuses a marked destination while retaining additional files" {
        $script = "$PSScriptRoot\..\scripts\Prepare-SysCADTestProjects.ps1"
        & $script -SysCadRoot $source -DestinationRoot $destination -Reset
        $project = Join-Path $destination "Examples\03 UnitModels\Cooling Tower Example.spf\Project.spj"
        $extra = Join-Path $destination "Examples\03 UnitModels\Cooling Tower Example.spf\extra.txt"
        Set-Content -LiteralPath $project -Value "changed working copy"
        Set-Content -LiteralPath $extra -Value "keep"

        & $script -SysCadRoot $source -DestinationRoot $destination

        Get-Content -Raw -LiteralPath $project | Should Match "PrjSolverMode=ProBal"
        Get-Content -Raw -LiteralPath $extra | Should Match "keep"
    }

    It "preserves existing fixtures when a required copy is missing, corrupt, or fails" {
        $script = "$PSScriptRoot\..\scripts\Prepare-SysCADTestProjects.ps1"
        & $script -SysCadRoot $source -DestinationRoot $destination -Reset
        $project = Join-Path $destination "Examples\03 UnitModels\Cooling Tower Example.spf\Project.spj"
        Set-Content -LiteralPath $project -Value "existing working copy"

        Mock Copy-Item {} -ParameterFilter {
            $LiteralPath -like "*Dynamic Planning Example.cfg"
        }
        $message = ""
        try {
            & $script -SysCadRoot $source -DestinationRoot $destination -Reset
        } catch {
            $message = $_.Exception.Message
        }
        $message | Should Match "Copied file not found"
        Get-Content -Raw -LiteralPath $project | Should Match "existing working copy"

        Mock Copy-Item { Set-Content -LiteralPath $Destination -Value "corrupted" } -ParameterFilter {
            $LiteralPath -like "*Dynamic Planning Example.cfg"
        }
        $message = ""
        try {
            & $script -SysCadRoot $source -DestinationRoot $destination -Reset
        } catch {
            $message = $_.Exception.Message
        }
        $message | Should Match "Copied file does not match"
        Get-Content -Raw -LiteralPath $project | Should Match "existing working copy"

        Mock Copy-Item { throw "simulated copy failure" } -ParameterFilter {
            $LiteralPath -like "*Dynamic Planning Example.cfg"
        }

        $message = ""
        try {
            & $script -SysCadRoot $source -DestinationRoot $destination -Reset
        } catch {
            $message = $_.Exception.Message
        }

        $message | Should Match "simulated copy failure"
        Get-Content -Raw -LiteralPath $project | Should Match "existing working copy"
    }
}
