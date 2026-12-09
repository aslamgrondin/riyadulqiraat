$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
$pythonPath = Join-Path (Get-Location) '.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $pythonPath)) {
    python -m venv --without-pip .venv
    if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 ou 3.13 avec venv requis.' }
}
& $pythonPath -m riyadul_qiraat doctor
if ($LASTEXITCODE -ne 0) { throw 'Diagnostic en échec.' }
& $pythonPath -m unittest discover -s tests
if ($LASTEXITCODE -ne 0) { throw 'Tests en échec.' }
& $pythonPath -m riyadul_qiraat validate
if ($LASTEXITCODE -ne 0) { throw 'Validation en échec.' }
