$ErrorActionPreference = 'Stop'
$AppRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$BridgeRoot = Join-Path $AppRoot 'ai-bridge'
$Venv = Join-Path $BridgeRoot '.venv'
$LogRoot = Join-Path $env:LOCALAPPDATA 'MAQAMStream'
$LogFile = Join-Path $LogRoot 'runtime-install.log'
New-Item -ItemType Directory -Force -Path $LogRoot | Out-Null
Start-Transcript -Path $LogFile -Append | Out-Null
try {
  Write-Host 'MAQAM STREAM - LOCAL RUNTIME SETUP' -ForegroundColor Magenta
  $PythonExe = $null
  $InstalledPython = $false
  if (Get-Command py -ErrorAction SilentlyContinue) {
    foreach ($Version in @('3.12','3.11','3.10')) {
      try {
        $Candidate = (& py "-$Version" -c "import sys; print(sys.executable)" 2>$null | Select-Object -First 1)
        if ($LASTEXITCODE -eq 0 -and $Candidate -and (Test-Path $Candidate)) { $PythonExe = $Candidate; break }
      } catch {}
    }
  }
  if (-not $PythonExe) {
    Write-Host 'Downloading Python 3.12.10 from python.org...' -ForegroundColor Cyan
    $Installer = Join-Path $env:TEMP 'python-3.12.10-amd64.exe'
    $PythonHome = Join-Path $env:LOCALAPPDATA 'Programs\MAQAMStream\Python312'
    $PythonExe = Join-Path $PythonHome 'python.exe'
    if (-not (Test-Path $PythonExe)) {
      Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' -OutFile $Installer
      $InstallerArgs = @('/quiet','InstallAllUsers=0',('TargetDir="' + $PythonHome + '"'),'Include_pip=1','Include_launcher=0','Include_test=0','Include_doc=0','Shortcuts=0','PrependPath=0')
      $Proc = Start-Process -FilePath $Installer -ArgumentList $InstallerArgs -Wait -PassThru
      if ($Proc.ExitCode -ne 0 -and $Proc.ExitCode -ne 3010) { throw "Python installer failed with exit code $($Proc.ExitCode)." }
      $InstalledPython = $true
    }
  }
  if (-not (Test-Path $PythonExe)) { throw 'A supported Python runtime could not be found or installed.' }
  Write-Host ('Using ' + (& $PythonExe --version)) -ForegroundColor Green
  if (-not (Test-Path (Join-Path $Venv 'Scripts\python.exe'))) {
    Write-Host 'Creating isolated Sound Lab environment...' -ForegroundColor Cyan
    & $PythonExe -m venv $Venv
    if ($LASTEXITCODE -ne 0) { throw 'Could not create the isolated Python environment.' }
  }
  if ($InstalledPython) {
    Set-Content -Path (Join-Path $LogRoot 'python-installed-by-maqam.flag') -Value '1' -Encoding ascii
  }
  Write-Host 'Local web runtime is ready.' -ForegroundColor Green
  Stop-Transcript | Out-Null
  exit 0
}
catch {
  Write-Host ('RUNTIME SETUP FAILED: ' + $_.Exception.Message) -ForegroundColor Red
  Write-Host ('Log: ' + $LogFile) -ForegroundColor Yellow
  try { Stop-Transcript | Out-Null } catch {}
  Read-Host 'Press Enter to close'
  exit 1
}
