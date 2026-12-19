$AppRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$StopScript = Join-Path $AppRoot 'Stop-MAQAM.ps1'
if (Test-Path $StopScript) {
  try { & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $StopScript } catch {}
}
$LogRoot = Join-Path $env:LOCALAPPDATA 'MAQAMStream'
$Marker = Join-Path $LogRoot 'python-installed-by-maqam.flag'
if (Test-Path $Marker) {
  $PythonHome = Join-Path $env:LOCALAPPDATA 'Programs\MAQAMStream\Python312'
  if (Test-Path $PythonHome) {
    try { Remove-Item $PythonHome -Recurse -Force -ErrorAction Stop } catch {}
  }
  Remove-Item $Marker -Force -ErrorAction SilentlyContinue
}
