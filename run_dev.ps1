$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (-not (Test-Path .venv)) { python -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -q -r backend\requirements.txt
if ($LASTEXITCODE) { throw "pip install failed" }
Push-Location frontend; npm install; if ($LASTEXITCODE) { throw "npm install failed" }; Pop-Location
$api = Start-Process .\.venv\Scripts\python.exe -ArgumentList "-m uvicorn backend.main:app --port 8000" -PassThru -NoNewWindow
try { Write-Host "Open http://localhost:5173"; Set-Location frontend; npm run dev } finally { Stop-Process -Id $api.Id; Set-Location $PSScriptRoot }
