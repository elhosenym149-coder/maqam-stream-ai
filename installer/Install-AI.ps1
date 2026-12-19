$ErrorActionPreference = 'Stop'
$AppRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$BridgeRoot = Join-Path $AppRoot 'ai-bridge'
$LogRoot = Join-Path $env:LOCALAPPDATA 'MAQAMStream'
$LogFile = Join-Path $LogRoot 'ai-install.log'
New-Item -ItemType Directory -Force -Path $LogRoot | Out-Null
Start-Transcript -Path $LogFile -Append | Out-Null

function Write-Step([string]$Message) {
  Write-Host ''
  Write-Host ('  >> ' + $Message) -ForegroundColor Cyan
}
try {
  Write-Host 'MAQAM STREAM - LOCAL AI ENGINE SETUP' -ForegroundColor Magenta
  Write-Step 'Checking Python 3.10, 3.11 or 3.12'
  $PythonExe = $null
  if (Get-Command py -ErrorAction SilentlyContinue) {
    foreach ($Version in @('3.12','3.11','3.10')) {
      try {
        $Candidate = (& py "-$Version" -c "import sys; print(sys.executable)" 2>$null | Select-Object -First 1)
        if ($LASTEXITCODE -eq 0 -and $Candidate -and (Test-Path $Candidate)) {
          $PythonExe = $Candidate
          break
        }
      } catch {}
    }
  }

  if (-not $PythonExe) {
    Write-Step 'Downloading the supported Python 3.12 runtime'
    $Installer = Join-Path $env:TEMP 'python-3.12.10-amd64.exe'
    $PythonHome = Join-Path $env:LOCALAPPDATA 'Programs\MAQAMStream\Python312'
    $PythonExe = Join-Path $PythonHome 'python.exe'
    if (-not (Test-Path $PythonExe)) {
      Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' -OutFile $Installer
      $InstallerArgs = @('/quiet','InstallAllUsers=0',('TargetDir="' + $PythonHome + '"'),'Include_pip=1','Include_launcher=0','Include_test=0','Include_doc=0','Shortcuts=0','PrependPath=0')
      $Proc = Start-Process -FilePath $Installer -ArgumentList $InstallerArgs -Wait -PassThru
      if ($Proc.ExitCode -ne 0 -and $Proc.ExitCode -ne 3010) { throw "Python installer failed with exit code $($Proc.ExitCode)." }
    }
  }

  if (-not (Test-Path $PythonExe)) { throw 'A compatible Python interpreter could not be found or installed.' }
  Write-Host ('Using ' + (& $PythonExe --version)) -ForegroundColor Green

  Write-Step 'Creating the isolated MAQAM environment'
  $Venv = Join-Path $BridgeRoot '.venv'
  if (-not (Test-Path (Join-Path $Venv 'Scripts\python.exe'))) {
    & $PythonExe -m venv $Venv
    if ($LASTEXITCODE -ne 0) { throw 'Could not create the Python virtual environment.' }
  }
  $VenvPython = Join-Path $Venv 'Scripts\python.exe'

  Write-Step 'Installing LiveSynth, PyTorch and the local API'
  & $VenvPython -m pip install --upgrade pip
  if ($LASTEXITCODE -ne 0) { throw 'Could not update pip.' }
  & $VenvPython -m pip install -r (Join-Path $BridgeRoot 'requirements.txt')
  if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed. See the transcript log.' }

  Write-Step 'Checking installed packages'
  & $VenvPython -c "import fastapi, uvicorn, torch, livesynth, soundfile; print('PyTorch:', torch.__version__); print('CUDA available:', torch.cuda.is_available()); print('LiveSynth:', livesynth.__version__)"
  if ($LASTEXITCODE -ne 0) { throw 'The installed AI environment did not pass its import check.' }

  Write-Host ''
  Write-Host 'AI bridge setup completed.' -ForegroundColor Green
  Write-Host 'Model weights (~439 MB) and the CLAP encoder download on first model load.' -ForegroundColor Yellow
  Write-Host 'Use the MAQAM Stream Sound Lab shortcut to start the local bridge and open the web app.'
  Stop-Transcript | Out-Null
  exit 0
}
catch {
  Write-Host ''
  Write-Host ('SETUP FAILED: ' + $_.Exception.Message) -ForegroundColor Red
  Write-Host ('Log: ' + $LogFile) -ForegroundColor Yellow
  try { Stop-Transcript | Out-Null } catch {}
  Read-Host 'Press Enter to close'
  exit 1
}
