param(
    [string]$SysCadRoot = "C:\SysCAD139",
    [string]$DestinationRoot = "C:\SysCAD-TestProjects",
    [switch]$Reset
)

$ErrorActionPreference = "Stop"

$projects = @(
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
    }
)

$cfgDirectories = @(
    @{
        Source = "Examples\03 UnitModels\CfgFiles"
        Destination = "Examples\03 UnitModels\CfgFiles"
    },
    @{
        Source = "ExamplesDynamic\CfgFiles"
        Destination = "ExamplesDynamic\CfgFiles"
    }
)

if (-not (Test-Path -LiteralPath $SysCadRoot -PathType Container)) {
    throw "SysCAD installation root not found: $SysCadRoot"
}

foreach ($entry in $projects + $cfgDirectories) {
    $sourcePath = Join-Path $SysCadRoot $entry.Source
    if (-not (Test-Path -LiteralPath $sourcePath)) {
        throw "Required packaged example path not found: $sourcePath"
    }
}

if ($Reset -and (Test-Path -LiteralPath $DestinationRoot)) {
    Remove-Item -LiteralPath $DestinationRoot -Recurse -Force
}

New-Item -ItemType Directory -Force -Path $DestinationRoot | Out-Null

foreach ($entry in $projects + $cfgDirectories) {
    $sourcePath = Join-Path $SysCadRoot $entry.Source
    $destinationPath = Join-Path $DestinationRoot $entry.Destination
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $destinationPath) | Out-Null
    Copy-Item -LiteralPath $sourcePath -Destination $destinationPath -Recurse -Force
}

Write-Output "Prepared SysCAD test projects at $DestinationRoot"
