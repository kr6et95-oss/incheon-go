$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$appUrl = "http://127.0.0.1:4173/?source=tribowl-v86-reviewed-safe-source"

function Test-IncheonGoServer {
  try {
    $response = Invoke-WebRequest -UseBasicParsing -Uri $appUrl -TimeoutSec 2
    return $response.StatusCode -eq 200
  } catch {
    return $false
  }
}

if (-not (Test-IncheonGoServer)) {
  $python = Get-Command python -ErrorAction SilentlyContinue
  if (-not $python) {
    Add-Type -AssemblyName PresentationFramework
    [System.Windows.MessageBox]::Show(
      "Python을 찾을 수 없습니다. Codex에서 인천 GO 서버를 먼저 실행해주세요.",
      "인천 GO"
    ) | Out-Null
    exit 1
  }

  Start-Process `
    -FilePath $python.Source `
    -ArgumentList @("-m", "http.server", "4173", "--bind", "127.0.0.1") `
    -WorkingDirectory $projectRoot `
    -WindowStyle Hidden

  for ($attempt = 0; $attempt -lt 20; $attempt++) {
    Start-Sleep -Milliseconds 250
    if (Test-IncheonGoServer) { break }
  }
}

if (-not (Test-IncheonGoServer)) {
  throw "인천 GO 로컬 서버를 시작하지 못했습니다."
}

Start-Process $appUrl
