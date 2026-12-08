<#
.SYNOPSIS
    Captures a real GPU Forward+ screenshot from a Godot scene and verifies output.
#>
param(
    [string]$ProjectPath = "",
    [Parameter(Mandatory=$true)][string]$Scene,
    [Parameter(Mandatory=$true)][string]$ShotPath,
    [int]$WarmupFrames = 25,
    [string]$Mode = "",
    [int]$TimeoutSeconds = 45
)

$ErrorActionPreference = "Stop"

if ([string]::IsNullOrWhiteSpace($ProjectPath)) {
    $RepoRoot = Split-Path -Parent $PSScriptRoot
    $ProjectPath = Join-Path $RepoRoot "game"
}

$shotDir = Split-Path -Parent $ShotPath
if (-not (Test-Path $shotDir)) {
    New-Item -ItemType Directory -Path $shotDir -Force | Out-Null
}
if (Test-Path $ShotPath) {
    Remove-Item $ShotPath -Force
}

$env:CD_AUTOQUIT = "1"
$env:CD_SHOT_PATH = $ShotPath
$env:CD_WARMUP_FRAMES = "$WarmupFrames"
if ($Mode -ne "") {
    $env:CD_MODE = $Mode
} else {
    Remove-Item Env:CD_MODE -ErrorAction SilentlyContinue
}

Write-Host "[capture_shot] Scene=$Scene -> $ShotPath (warmup=$WarmupFrames, mode=$Mode)" -ForegroundColor Cyan
$proc = Start-Process -FilePath "godot" -ArgumentList @("--path", $ProjectPath, $Scene) -PassThru -NoNewWindow -RedirectStandardOutput "$env:TEMP\godot_shot_out.txt" -RedirectStandardError "$env:TEMP\godot_shot_err.txt"
$finished = $proc.WaitForExit($TimeoutSeconds * 1000)

if (-not $finished) {
    try { $proc.Kill() } catch {}
    Write-Error "[capture_shot] Timed out after $TimeoutSeconds seconds!"
    exit 1
}

$stdout = Get-Content "$env:TEMP\godot_shot_out.txt" -Raw -ErrorAction SilentlyContinue
$stderr = Get-Content "$env:TEMP\godot_shot_err.txt" -Raw -ErrorAction SilentlyContinue
if ($stdout) { Write-Host $stdout }
if ($stderr) { Write-Host $stderr -ForegroundColor Yellow }

if (-not (Test-Path $ShotPath)) {
    Write-Error "[capture_shot] Screenshot was not created at $ShotPath"
    exit 1
}

$size = (Get-Item $ShotPath).Length
Write-Host "[capture_shot] OK: $ShotPath ($size bytes)" -ForegroundColor Green
exit 0
