$ErrorActionPreference = 'Stop'
$AppRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$BridgeRoot = Join-Path $AppRoot 'ai-bridge'
$VenvPython = Join-Path $BridgeRoot '.venv\Scripts\python.exe'
$LogRoot = Join-Path $env:LOCALAPPDATA 'MAQAMStream'
$LogFile = Join-Path $LogRoot 'ai-install.log'
New-Item -ItemType Directory -Force -Path $LogRoot | Out-Null
Start-Transcript -Path $LogFile -Append | Out-Null
try {
  if (-not (Test-Path $VenvPython)) { throw 'The local Python runtime is missing. Run the MAQAM runtime setup again.' }
  Write-Host 'MAQAM STREAM - LIVE SYNTH AI ENGINE' -ForegroundColor Magenta
  Write-Host 'Installing LiveSynth, PyTorch, FastAPI and audio dependencies...' -ForegroundColor Cyan
  & $VenvPython -m pip install --upgrade pip
  if ($LASTEXITCODE -ne 0) { throw 'Could not update pip.' }
  & $VenvPython -m pip install -r (Join-Path $BridgeRoot 'requirements.txt')
  if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
  Write-Host 'Verifying the local AI engine...' -ForegroundColor Cyan
  & $VenvPython -c "import fastapi, uvicorn, torch, livesynth, soundfile; print('PyTorch:', torch.__version__); print('CUDA available:', torch.cuda.is_available()); print('LiveSynth:', livesynth.__version__)"
  if ($LASTEXITCODE -ne 0) { throw 'The installed AI environment did not pass its import check.' }
  Write-Host ''
  Write-Host 'AI engine setup completed.' -ForegroundColor Green
  Write-Host 'Model weights (~439 MB) and the CLAP encoder download on first AI model load.' -ForegroundColor Yellow
  Write-Host 'NVIDIA CUDA is recommended; CPU rendering is supported but may be slower.'
  Stop-Transcript | Out-Null
  exit 0
}
catch {
  Write-Host ('AI SETUP FAILED: ' + $_.Exception.Message) -ForegroundColor Red
  Write-Host ('Log: ' + $LogFile) -ForegroundColor Yellow
  try { Stop-Transcript | Out-Null } catch {}
  Read-Host 'Press Enter to close'
  exit 1
}
