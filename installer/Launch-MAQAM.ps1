$ErrorActionPreference = 'Stop'
$AppRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$BridgeRoot = Join-Path $AppRoot 'ai-bridge'
$Python = Join-Path $BridgeRoot '.venv\Scripts\python.exe'
$WebScript = Join-Path $AppRoot 'Serve-Web.py'
$PidRoot = Join-Path $env:LOCALAPPDATA 'MAQAMStream'
$WebPidFile = Join-Path $PidRoot 'soundlab-web.pid'
$AIPidFile = Join-Path $PidRoot 'soundlab-ai.pid'
$Url = 'http://127.0.0.1:4173/'

if (-not (Test-Path $Python)) {
  Add-Type -AssemblyName PresentationFramework
  [System.Windows.MessageBox]::Show('لم يتم إعداد بيئة التشغيل. أعد تشغيل مثبت MAQAM Stream لإصلاح التثبيت.','MAQAM Stream') | Out-Null
  exit 1
}
New-Item -ItemType Directory -Force -Path $PidRoot | Out-Null
try { $null = Invoke-WebRequest -Uri $Url -TimeoutSec 2 } catch {
  $webProc = Start-Process -FilePath $Python -ArgumentList ('"' + $WebScript + '"') -WorkingDirectory $AppRoot -WindowStyle Hidden -PassThru
  Set-Content -Path $WebPidFile -Value $webProc.Id -Encoding ascii
  $webReady = $false
  for ($i=0; $i -lt 20; $i++) {
    Start-Sleep -Milliseconds 300
    try { $null = Invoke-WebRequest -Uri $Url -TimeoutSec 2; $webReady = $true; break } catch {}
  }
  if (-not $webReady) {
    Add-Type -AssemblyName PresentationFramework
    [System.Windows.MessageBox]::Show('تعذر تشغيل واجهة Sound Lab المحلية. راجع ملفات التثبيت.','MAQAM Stream') | Out-Null
    exit 1
  }
}
try {
  & $Python -c "import fastapi, uvicorn" 2>$null
  $hasAI = ($LASTEXITCODE -eq 0)
} catch { $hasAI = $false }
if ($hasAI) {
  try { $null = Invoke-RestMethod -Uri 'http://127.0.0.1:8765/api/health' -TimeoutSec 2 } catch {
    $aiProc = Start-Process -FilePath $Python -ArgumentList @('-m','uvicorn','server:app','--host','127.0.0.1','--port','8765') -WorkingDirectory $BridgeRoot -WindowStyle Hidden -PassThru
    Set-Content -Path $AIPidFile -Value $aiProc.Id -Encoding ascii
  }
}
Start-Process $Url
