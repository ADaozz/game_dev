<#
.SYNOPSIS
    Standard Godot headless verification script for Cathedral Demo.
    Runs project re-import, checks script compilation / scene parse errors,
    and executes pure GDScript domain unit tests if present.
#>
param(
    [string]$ProjectPath = "",
    [string]$Scene = "",
    [switch]$SkipImport,
    [switch]$RunTests
)

$ErrorActionPreference = "Stop"

if ([string]::IsNullOrWhiteSpace($ProjectPath)) {
    $RepoRoot = Split-Path -Parent $PSScriptRoot
    $ProjectPath = Join-Path $RepoRoot "game"
}

Write-Host "[verify_godot] Project: $ProjectPath" -ForegroundColor Cyan

if (-not $SkipImport) {
    Write-Host "[verify_godot] Step 1: Headless import..." -ForegroundColor Yellow
    $importOut = & godot --headless --path $ProjectPath --import --quit 2>&1 | Out-String
    $importExit = $LASTEXITCODE
    Write-Host $importOut
    if ($importExit -ne 0) {
        Write-Error "[verify_godot] Import failed with exit code $importExit"
        exit $importExit
    }
    if ($importOut -match "SCRIPT ERROR|Parse Error|ERROR: Failed to load") {
        Write-Error "[verify_godot] Detected script/parse error during import!"
        exit 1
    }
}

Write-Host "[verify_godot] Step 2: Headless boot & parse check..." -ForegroundColor Yellow
$bootArgs = @("--headless", "--path", $ProjectPath, "--quit-after", "12")
if ($Scene -ne "") {
    $bootArgs += $Scene
}
$bootOut = & godot @bootArgs 2>&1 | Out-String
$bootExit = $LASTEXITCODE
Write-Host $bootOut

$errorMatches = [regex]::Matches($bootOut, "(SCRIPT ERROR|Parse Error|ERROR:.*res://|Invalid call|Identifier .* not declared)")
if ($bootExit -ne 0 -or $errorMatches.Count -gt 0) {
    Write-Error "[verify_godot] Boot check failed (exit=$bootExit, errors=$($errorMatches.Count))"
    exit 1
}

$testScript = Join-Path $ProjectPath "scripts\tests\test_domain.gd"
if ($RunTests -or (Test-Path $testScript)) {
    if (Test-Path $testScript) {
        Write-Host "[verify_godot] Step 3: Running domain unit tests..." -ForegroundColor Yellow
        $testOut = & godot --headless --path $ProjectPath --script "res://scripts/tests/test_domain.gd" 2>&1 | Out-String
        $testExit = $LASTEXITCODE
        Write-Host $testOut
        if ($testExit -ne 0 -or $testOut -match "\[FAIL\]|SCRIPT ERROR|Parse Error") {
            Write-Error "[verify_godot] Domain unit tests failed (exit=$testExit)"
            exit 1
        }
    }
}

Write-Host "[verify_godot] ALL CHECKS PASSED" -ForegroundColor Green
exit 0
