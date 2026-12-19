$PidFile = Join-Path $env:LOCALAPPDATA 'MAQAMStream\soundlab-bridge.pid'
if (Test-Path $PidFile) {
  $id = Get-Content $PidFile -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($id -match '^\d+$') {
    try { Stop-Process -Id ([int]$id) -Force -ErrorAction Stop } catch {}
  }
  Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
}
