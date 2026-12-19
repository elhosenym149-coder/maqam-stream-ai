$PidFile = Join-Path $env:LOCALAPPDATA 'MAQAMStream\soundlab-bridge.pid'
if (Test-Path $PidFile) {
  $id = Get-Content $PidFile -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($id -match '^\d+$') {
    try {
      $proc = Get-CimInstance Win32_Process -Filter ("ProcessId=" + [int]$id) -ErrorAction Stop
      if ($proc -and $proc.CommandLine -match 'uvicorn.*server:app' -and $proc.CommandLine -match '127\.0\.0\.1') {
        Stop-Process -Id ([int]$id) -Force -ErrorAction Stop
      }
    } catch {}
  }
  Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
}
