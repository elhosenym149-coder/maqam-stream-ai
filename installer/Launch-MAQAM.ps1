$ErrorActionPreference = 'Stop'
$AppRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$BridgeRoot = Join-Path $AppRoot 'ai-bridge'
$Python = Join-Path $BridgeRoot '.venv\Scripts\python.exe'
$PidRoot = Join-Path $env:LOCALAPPDATA 'MAQAMStream'
$PidFile = Join-Path $PidRoot 'soundlab-bridge.pid'
$Url = 'https://elhosenym149-coder.github.io/maqam-stream-ai/'

if (-not (Test-Path $Python)) {
  Add-Type -AssemblyName PresentationFramework
  [System.Windows.MessageBox]::Show('لم يتم إعداد محرك الذكاء الاصطناعي بعد. شغّل Install AI Engine من قائمة Start أولاً.','MAQAM Stream') | Out-Null
  exit 1
}
try {
  $health = Invoke-RestMethod -Uri 'http://127.0.0.1:8765/api/health' -TimeoutSec 2
} catch {
  $proc = Start-Process -FilePath $Python -ArgumentList @('-m','uvicorn','server:app','--host','127.0.0.1','--port','8765') -WorkingDirectory $BridgeRoot -WindowStyle Hidden -PassThru
  New-Item -ItemType Directory -Force -Path $PidRoot | Out-Null
  Set-Content -Path $PidFile -Value $proc.Id -Encoding ascii
  $ready = $false
  for ($i=0; $i -lt 25; $i++) {
    Start-Sleep -Milliseconds 500
    try { $null = Invoke-RestMethod -Uri 'http://127.0.0.1:8765/api/health' -TimeoutSec 2; $ready = $true; break } catch {}
  }
  if (-not $ready) {
    Add-Type -AssemblyName PresentationFramework
    [System.Windows.MessageBox]::Show('تعذر تشغيل محرك الصوت المحلي. راجع سجل التثبيت داخل LocalAppData\MAQAMStream.','MAQAM Stream') | Out-Null
    exit 1
  }
}
Start-Process $Url
