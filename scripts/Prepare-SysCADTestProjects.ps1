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
    $sourcePath = Join-Path $SysCadRoot $entry.Source
    if (-not (Test-Path -LiteralPath $sourcePath)) {
        throw "Required packaged example path not found: $sourcePath"
    }
}

if ($Reset -and (Test-Path -LiteralPath $DestinationRoot)) {
    Assert-SysCadTestProjectMarker -MarkerPath $markerPath -DestinationRoot $DestinationRoot -Action "reset"
    Remove-Item -LiteralPath $DestinationRoot -Recurse -Force
} elseif (Test-Path -LiteralPath $DestinationRoot) {
    Assert-SysCadTestProjectMarker -MarkerPath $markerPath -DestinationRoot $DestinationRoot -Action "reuse"
}

New-Item -ItemType Directory -Force -Path $DestinationRoot | Out-Null

foreach ($entry in $projects + $cfgDirectories) {
    $sourcePath = Join-Path $SysCadRoot $entry.Source
    $destinationPath = Join-Path $DestinationRoot $entry.Destination
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $destinationPath) | Out-Null
    Copy-Item -LiteralPath $sourcePath -Destination $destinationPath -Recurse -Force
}

foreach ($entry in $projects) {
    $projectPath = Join-Path $DestinationRoot $entry.Destination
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

Set-Content -LiteralPath $markerPath -Value "SysCAD-TestProjects"
Write-Output "Prepared SysCAD test projects at $DestinationRoot"
