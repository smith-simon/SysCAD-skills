Describe "Prepare-SysCADTestProjects" {
    BeforeEach {
        $script:root = Join-Path $env:TEMP ("SysCAD-Test-" + [guid]::NewGuid())
        $script:source = Join-Path $root "Source"
        $script:destination = Join-Path $root "WorkingCopies"
        $global:SysCadTestConcurrentFile = $null
        $global:SysCadTestTrigger = Join-Path $source "Examples\02 Features\CfgFiles\General Example.cfg"
        $global:SysCadTestMoveFailure = $null
        $global:SysCadTestDestination = $destination
        $global:SysCadTestBackupEdit = $null
        $global:SysCadTestRecreateDestination = $false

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
        Remove-Variable -Name SysCadTestConcurrentFile -Scope Global -ErrorAction SilentlyContinue
        Remove-Variable -Name SysCadTestTrigger -Scope Global -ErrorAction SilentlyContinue
        Remove-Variable -Name SysCadTestMoveFailure -Scope Global -ErrorAction SilentlyContinue
        Remove-Variable -Name SysCadTestDestination -Scope Global -ErrorAction SilentlyContinue
        Remove-Variable -Name SysCadTestBackupEdit -Scope Global -ErrorAction SilentlyContinue
        Remove-Variable -Name SysCadTestRecreateDestination -Scope Global -ErrorAction SilentlyContinue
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

    It "retains and reports a concurrent edit made after staging started" {
        $script = "$PSScriptRoot\..\scripts\Prepare-SysCADTestProjects.ps1"
        & $script -SysCadRoot $source -DestinationRoot $destination -Reset
        $relativeFile = "Examples\03 UnitModels\Cooling Tower Example.spf\extra.txt"
        $lateFile = "Examples\03 UnitModels\Cooling Tower Example.spf\late.txt"
        $concurrentFile = Join-Path $destination $relativeFile
        Set-Content -LiteralPath $concurrentFile -Value "before staging"
        Set-Content -LiteralPath (Join-Path $destination $lateFile) -Value "before rename"

        Mock Copy-Item {
            [IO.File]::Copy($LiteralPath, $Destination, $true)
            if ($global:SysCadTestConcurrentFile) {
                Set-Content -LiteralPath $global:SysCadTestConcurrentFile -Value "concurrent edit"
            }
        } -ParameterFilter {
            $LiteralPath -eq $global:SysCadTestTrigger
        }
        Mock Rename-Item {
            $renamedPath = Join-Path (Split-Path -Parent $LiteralPath) $NewName
            [IO.Directory]::Move($LiteralPath, $renamedPath)
            if ($global:SysCadTestBackupEdit -and $LiteralPath -eq $global:SysCadTestDestination) {
                Set-Content -LiteralPath (Join-Path $renamedPath $global:SysCadTestBackupEdit) -Value "edit after rename"
            }
        }
        $global:SysCadTestConcurrentFile = $concurrentFile
        $global:SysCadTestBackupEdit = $lateFile
        $output = @(& $script -SysCadRoot $source -DestinationRoot $destination 3>&1)
        $global:SysCadTestConcurrentFile = $null
        $global:SysCadTestBackupEdit = $null

        $backups = @(Get-ChildItem -LiteralPath $root -Directory -Force |
            Where-Object { $_.Name -like ".syscad-test-projects-backup-*" })
        $backups.Count | Should Be 1
        Get-Content -Raw -LiteralPath (Join-Path $backups[0].FullName $relativeFile) | Should Match "concurrent edit"
        Get-Content -Raw -LiteralPath (Join-Path $backups[0].FullName $lateFile) | Should Match "edit after rename"
        ($output | Out-String).Contains($backups[0].FullName) | Should Be $true
    }

    It "surfaces move failures and retains the original when rollback fails" {
        $script = "$PSScriptRoot\..\scripts\Prepare-SysCADTestProjects.ps1"
        & $script -SysCadRoot $source -DestinationRoot $destination -Reset
        $relativeFile = "Examples\03 UnitModels\Cooling Tower Example.spf\extra.txt"
        Set-Content -LiteralPath (Join-Path $destination $relativeFile) -Value "keep this edit"

        Mock Rename-Item {
            if ($global:SysCadTestMoveFailure -eq "initial" -and $LiteralPath -eq $global:SysCadTestDestination) {
                throw "simulated backup move failure"
            }
            if ($global:SysCadTestMoveFailure -and $LiteralPath -like "*.syscad-test-projects-stage-*") {
                throw "simulated replacement move failure"
            }
            if ($global:SysCadTestMoveFailure -eq "rollback" -and $LiteralPath -like "*.syscad-test-projects-backup-*") {
                throw "simulated rollback move failure"
            }
            [IO.Directory]::Move($LiteralPath, (Join-Path (Split-Path -Parent $LiteralPath) $NewName))
        }

        foreach ($mode in @("initial", "replacement", "rollback")) {
            $global:SysCadTestMoveFailure = $mode
            $message = ""
            try {
                & $script -SysCadRoot $source -DestinationRoot $destination -Reset
            } catch {
                $message = $_.Exception.Message
            }
            if ($mode -eq "initial") {
                $message | Should Match "simulated backup move failure"
            } else {
                $message | Should Match "simulated replacement move failure"
            }
            if ($mode -eq "rollback") {
                $message | Should Match "simulated rollback move failure"
                $backups = @(Get-ChildItem -LiteralPath $root -Directory -Force |
                    Where-Object { $_.Name -like ".syscad-test-projects-backup-*" })
                $backups.Count | Should Be 1
                $message.Contains($backups[0].FullName) | Should Be $true
                Get-Content -Raw -LiteralPath (Join-Path $backups[0].FullName $relativeFile) | Should Match "keep this edit"
            } else {
                Get-Content -Raw -LiteralPath (Join-Path $destination $relativeFile) | Should Match "keep this edit"
            }
        }
        $global:SysCadTestMoveFailure = $null
    }

    It "retains both directories if another writer creates a destination during replacement" {
        $script = "$PSScriptRoot\..\scripts\Prepare-SysCADTestProjects.ps1"
        & $script -SysCadRoot $source -DestinationRoot $destination -Reset
        $relativeFile = "Examples\03 UnitModels\Cooling Tower Example.spf\extra.txt"
        Set-Content -LiteralPath (Join-Path $destination $relativeFile) -Value "original edit"

        Mock Rename-Item {
            $renamedPath = Join-Path (Split-Path -Parent $LiteralPath) $NewName
            [IO.Directory]::Move($LiteralPath, $renamedPath)
            if ($global:SysCadTestRecreateDestination -and $LiteralPath -eq $global:SysCadTestDestination) {
                New-Item -ItemType Directory -Path $LiteralPath | Out-Null
                Set-Content -LiteralPath (Join-Path $LiteralPath "new-writer.txt") -Value "new writer"
            }
        }
        $global:SysCadTestRecreateDestination = $true
        $message = ""
        try {
            & $script -SysCadRoot $source -DestinationRoot $destination -Reset
        } catch {
            $message = $_.Exception.Message
        }
        $global:SysCadTestRecreateDestination = $false

        $message | Should Match "Replacement failed"
        $message | Should Match "Restoration failed"
        $backups = @(Get-ChildItem -LiteralPath $root -Directory -Force |
            Where-Object { $_.Name -like ".syscad-test-projects-backup-*" })
        $backups.Count | Should Be 1
        $message.Contains($backups[0].FullName) | Should Be $true
        Get-Content -Raw -LiteralPath (Join-Path $backups[0].FullName $relativeFile) | Should Match "original edit"
        Get-Content -Raw -LiteralPath (Join-Path $destination "new-writer.txt") | Should Match "new writer"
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
