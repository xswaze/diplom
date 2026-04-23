Set-Location $PSScriptRoot
& (Join-Path $PSScriptRoot "run_python.ps1") "-m" "unittest" "discover" "-s" "tests" "-v"
exit $LASTEXITCODE
