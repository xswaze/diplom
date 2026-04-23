Set-Location $PSScriptRoot
& (Join-Path $PSScriptRoot "run_python.ps1") "main.py"
exit $LASTEXITCODE
