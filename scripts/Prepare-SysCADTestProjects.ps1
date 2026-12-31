param(
    [string]$SysCadRoot = "C:\SysCAD139",
    [string]$DestinationRoot = "C:\SysCAD-TestProjects",
    [switch]$Reset
)

$ErrorActionPreference = "Stop"

$projects = @(
    @{
        Source = "Examples\02 Features\Water Treatment (Demand) Example.spf"
        Destination = "Examples\02 Features\Water Treatment (Demand) Example.spf"
    },
    @{
        Source = "Examples\03 UnitModels\Cooling Tower Example.spf"
        Destination = "Examples\03 UnitModels\Cooling Tower Example.spf"
    },
    @{
        Source = "ExamplesDynamic\Dynamic Plant Example.spf"
        Destination = "ExamplesDynamic\Dynamic Plant Example.spf"
    },
    @{
        Source = "ExamplesDynamic\Foundry Example.spf"
        Destination = "ExamplesDynamic\Foundry Example.spf"
    },
    @{
        Source = "ExamplesDynamic\Planning Example.spf"
        Destination = "ExamplesDynamic\Planning Example.spf"
    }
)

$cfgDirectories = @(
    @{
        Source = "Examples\02 Features\CfgFiles"
        Destination = "Examples\02 Features\CfgFiles"
    },
    @{
        Source = "Examples\03 UnitModels\CfgFiles"
        Destination = "Examples\03 UnitModels\CfgFiles"
    },
    @{
        Source = "ExamplesDynamic\CfgFiles"
        Destination = "ExamplesDynamic\CfgFiles"
    }
)

function Assert-SysCadTestProjectMarker {
    param(
        [string]$MarkerPath,
        [string]$DestinationRoot,
        [string]$Action
    )

    if (-not (Test-Path -LiteralPath $MarkerPath -PathType Leaf)) {
        throw "Refusing ${Action}: destination has no SysCAD test-project marker: $DestinationRoot"
    }
    if ((Get-Content -Raw -LiteralPath $MarkerPath).Trim() -ne "SysCAD-TestProjects") {
        throw "Refusing ${Action}: destination marker is invalid: $DestinationRoot"
    }
}

function Assert-SysCadTestProjectConfigs {
    param([string]$Root)

    foreach ($entry in $projects) {
        $projectPath = Join-Path $Root $entry.Destination
        $projectFile = Join-Path $projectPath "Project.spj"
        $cfgLine = Get-Content -LiteralPath $projectFile |
            Where-Object { $_ -match '^CfgFile=' } |
            Select-Object -First 1

        if (-not $cfgLine) {
            throw "Project.spj has no CfgFile setting: $projectFile"
        }

        $cfgSetting = ($cfgLine -replace '^CfgFile=', '').Trim()
        $cfgSetting = $cfgSetting.Replace('$Prj', $projectPath)
        $cfgSetting = $cfgSetting.Replace('/', '\')
        $cfgPath = [IO.Path]::GetFullPath($cfgSetting)

        if (-not (Test-Path -LiteralPath $cfgPath -PathType Leaf)) {
            throw "Configured Cfg file not found: $cfgPath"
        }

        $speciesDatabase = Join-Path (Split-Path -Parent $cfgPath) "SysCAD.93.db3"
        if (-not (Test-Path -LiteralPath $speciesDatabase -PathType Leaf)) {
            throw "Species database not found beside Cfg: $speciesDatabase"
        }
    }
}

if (-not (Test-Path -LiteralPath $SysCadRoot -PathType Container)) {
    throw "SysCAD installation root not found: $SysCadRoot"
}

$sourceRoot = [IO.Path]::GetFullPath($SysCadRoot).TrimEnd('\')
$destinationRootFull = [IO.Path]::GetFullPath($DestinationRoot).TrimEnd('\')
$markerPath = Join-Path $destinationRootFull ".syscad-test-projects.marker"

if ([IO.Path]::GetPathRoot($destinationRootFull) -eq $destinationRootFull) {
    throw "Refusing to reset a drive root: $destinationRootFull"
}
if (
    $destinationRootFull -eq $sourceRoot -or
    $destinationRootFull.StartsWith($sourceRoot + "\", [System.StringComparison]::OrdinalIgnoreCase) -or
    $sourceRoot.StartsWith($destinationRootFull + "\", [System.StringComparison]::OrdinalIgnoreCase)
) {
    throw "Destination must not overlap the SysCAD installation root"
}

foreach ($entry in $projects + $cfgDirectories) {
    $sourcePath = Join-Path $sourceRoot $entry.Source
    if (-not (Test-Path -LiteralPath $sourcePath -PathType Container)) {
        throw "Required packaged example path not found: $sourcePath"
    }
}
Assert-SysCadTestProjectConfigs -Root $sourceRoot

$destinationExists = Test-Path -LiteralPath $destinationRootFull
if ($destinationExists) {
    $action = if ($Reset) { "reset" } else { "reuse" }
    Assert-SysCadTestProjectMarker -MarkerPath $markerPath -DestinationRoot $destinationRootFull -Action $action
}

$parent = Split-Path -Parent $destinationRootFull
New-Item -ItemType Directory -Force -Path $parent | Out-Null
$id = [guid]::NewGuid().ToString()
$stagingRoot = Join-Path $parent ".syscad-test-projects-stage-$id"
$backupRoot = Join-Path $parent ".syscad-test-projects-backup-$id"
$stageCreated = $false

try {
    New-Item -ItemType Directory -Path $stagingRoot | Out-Null
    $stageCreated = $true
    if (-not $Reset -and $destinationExists) {
        Get-ChildItem -LiteralPath $destinationRootFull -Force |
            Copy-Item -Destination $stagingRoot -Recurse -Force
    }

    foreach ($entry in $projects + $cfgDirectories) {
        $sourcePath = Join-Path $sourceRoot $entry.Source
        $destinationPath = Join-Path $stagingRoot $entry.Destination
        New-Item -ItemType Directory -Force -Path $destinationPath | Out-Null
        Get-ChildItem -LiteralPath $sourcePath -Force -Recurse | ForEach-Object {
            $relativePath = $_.FullName.Substring($sourcePath.Length).TrimStart('\')
            $target = Join-Path $destinationPath $relativePath
            if ($_.PSIsContainer) {
                New-Item -ItemType Directory -Force -Path $target | Out-Null
            } else {
                New-Item -ItemType Directory -Force -Path (Split-Path -Parent $target) | Out-Null
                Copy-Item -LiteralPath $_.FullName -Destination $target -Force
                if (-not (Test-Path -LiteralPath $target -PathType Leaf)) {
                    throw "Copied file not found: $target"
                }
                if ((Get-FileHash -LiteralPath $_.FullName).Hash -ne (Get-FileHash -LiteralPath $target).Hash) {
                    throw "Copied file does not match source: $target"
                }
            }
        }
    }
    Assert-SysCadTestProjectConfigs -Root $stagingRoot

    Set-Content -LiteralPath (Join-Path $stagingRoot ".syscad-test-projects.marker") -Value "SysCAD-TestProjects"
    if ((Test-Path -LiteralPath $destinationRootFull) -ne $destinationExists) {
        throw "Destination changed during preparation: $destinationRootFull"
    }
    if ($destinationExists) {
        Assert-SysCadTestProjectMarker -MarkerPath $markerPath -DestinationRoot $destinationRootFull -Action "replace"
        Rename-Item -LiteralPath $destinationRootFull -NewName (Split-Path -Leaf $backupRoot)
    }
    try {
        Rename-Item -LiteralPath $stagingRoot -NewName (Split-Path -Leaf $destinationRootFull)
    } catch {
        $replacementError = $_
        if ($destinationExists) {
            try {
                Rename-Item -LiteralPath $backupRoot -NewName (Split-Path -Leaf $destinationRootFull)
            } catch {
                throw "Replacement failed: $replacementError. Restoration failed: $_. Original fixtures remain at $backupRoot"
            }
        }
        throw $replacementError
    }

    if ($destinationExists) {
        Write-Warning "Previous destination retained at ${backupRoot}. New copies may omit concurrent changes; stop writers and reconcile the backup before cleanup."
    }
} finally {
    if ($stageCreated -and (Test-Path -LiteralPath $stagingRoot)) {
        try {
            Remove-Item -LiteralPath $stagingRoot -Recurse -Force
        } catch {
            Write-Warning "Could not remove staging directory at ${stagingRoot}: $_"
        }
    }
}

Write-Output "Prepared SysCAD test projects at $DestinationRoot"
