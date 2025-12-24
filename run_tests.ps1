#!/usr/bin/env pwsh
# Test runner script for user_display module
# Usage: ./run_tests or powershell -NoProfile -ExecutionPolicy Bypass -File run_tests.ps1

param(
    [switch]$Verbose,
    [switch]$Performance
)

$ErrorActionPreference = "Stop"

# Get script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommandPath

Write-Host "========================================" -ForegroundColor Green
Write-Host "USER DISPLAY MODULE - TEST SUITE"
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# Check if pytest is available
try {
    $pytestVersion = python -m pytest --version 2>&1
    Write-Host "Using: $pytestVersion"
} catch {
    Write-Host "ERROR: pytest not found. Install with: pip install pytest" -ForegroundColor Red
    exit 1
}

# Run tests
Write-Host ""
Write-Host "Running all tests..." -ForegroundColor Cyan
$VerboseArg = if ($Verbose) { "-vv" } else { "-v" }

$testArgs = @(
    "$ScriptDir/tests"
    $VerboseArg
    "--tb=short"
    "-x"  # Stop on first failure
)

if ($Performance) {
    Write-Host "Performance tests enabled"
    $testArgs += "--benchmark"
}

python -m pytest $testArgs
$testExitCode = $LASTEXITCODE

if ($testExitCode -ne 0) {
    Write-Host ""
    Write-Host "TESTS FAILED" -ForegroundColor Red
    exit $testExitCode
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "ALL TESTS PASSED"
Write-Host "========================================" -ForegroundColor Green

# Run metrics report
Write-Host ""
Write-Host "Generating metrics report..." -ForegroundColor Cyan
python -c "
import sys
sys.path.insert(0, '$ScriptDir')
from tests import run_tests
run_tests()
" 2>&1 | ForEach-Object { Write-Host $_ }

exit 0
