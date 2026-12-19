$PidRoot = Join-Path $env:LOCALAPPDATA 'MAQAMStream'
$Targets = @(
  @{ File = (Join-Path $PidRoot 'soundlab-ai.pid'); Pattern = 'uvicorn.*server:app' },
  @{ File = (Join-Path $PidRoot 'soundlab-web.pid'); Pattern = 'Serve-Web.py' }
)
foreach ($target in $Targets) {
  if (Test-Path $target.File) {
    $id = Get-Content $target.File -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($id -match '^\d+$') {
      try {
        $proc = Get-CimInstance Win32_Process -Filter ("ProcessId=" + [int]$id) -ErrorAction Stop
        if ($proc -and $proc.CommandLine -match $target.Pattern) {
          Stop-Process -Id ([int]$id) -Force -ErrorAction Stop
        }
      } catch {}
    }
    Remove-Item $target.File -Force -ErrorAction SilentlyContinue
  }
}
