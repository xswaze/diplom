param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$PythonArgs
)

$installedPython = Join-Path $env:LOCALAPPDATA "Programs\Python\Python313\python.exe"
$workspacePython = Join-Path $PSScriptRoot ".python313\python.exe"
$runtimeRoot = Join-Path $env:USERPROFILE ".cache\codex-runtimes\codex-primary-runtime\dependencies\python"
$bundledPython = Join-Path $runtimeRoot "python.exe"

if (Test-Path $installedPython) {
    $pythonExe = $installedPython
} elseif (Test-Path $workspacePython) {
    $pythonExe = $workspacePython
} else {
    $pythonExe = $bundledPython
    $dllPath = Join-Path $runtimeRoot "DLLs"
    $scriptsPath = Join-Path $runtimeRoot "Scripts"
    $env:TCL_LIBRARY = Join-Path $runtimeRoot "tcl\tcl8.6"
    $env:TK_LIBRARY = Join-Path $runtimeRoot "tcl\tk8.6"
    $env:PATH = "$runtimeRoot;$dllPath;$scriptsPath;$env:PATH"
}

& $pythonExe @PythonArgs
exit $LASTEXITCODE
