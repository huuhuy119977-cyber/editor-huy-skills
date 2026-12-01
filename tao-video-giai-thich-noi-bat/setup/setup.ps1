# Cài tự động mọi thứ skill tao-video-giai-thich-noi-bat cần trên Windows:
# Node.js 22+, ffmpeg/ffprobe, Google Chrome, Python 3 (qua winget) + môi trường Python riêng có edge-tts + thư viện npm.
# Chạy: powershell -NoProfile -ExecutionPolicy Bypass -File "<thư mục skill>\setup\setup.ps1"
# Chạy lại bao nhiêu lần cũng được: thứ đã có thì bỏ qua.
$ErrorActionPreference = 'Continue'
$Skill = Split-Path -Parent $PSScriptRoot
$missing = @()

function Refresh-Path {
  $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
}
function Has($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
function WingetInstall($id, $name) {
  if (-not (Has 'winget')) { Write-Host "  Không có winget: cài $name thủ công rồi chạy lại setup." -ForegroundColor Red; return }
  Write-Host "  Đang cài $name ($id)..." -ForegroundColor Yellow
  winget install --id $id -e --silent --accept-source-agreements --accept-package-agreements | Out-Host
  Refresh-Path
}
function NodeMajor { if (Has 'node') { try { [int]((node -v) -replace '^v(\d+).*', '$1') } catch { 0 } } else { 0 } }
function ChromePath {
  @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe") | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
}
function PythonExe {
  foreach ($c in 'python', 'py', 'python3') {
    $p = Get-Command $c -ErrorAction SilentlyContinue
    if ($p -and $p.Source -notmatch 'WindowsApps') {   # bỏ qua lối tắt Microsoft Store (không phải Python thật)
      & $p.Source -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" 2>$null
      if ($LASTEXITCODE -eq 0) { return $p.Source }
    }
  }
  $null
}

Write-Host "== Cài đặt skill tao-video-giai-thich-noi-bat ==" -ForegroundColor Cyan
Refresh-Path

Write-Host "[1/6] Node.js 22+"
if ((NodeMajor) -lt 22) { WingetInstall 'OpenJS.NodeJS.LTS' 'Node.js LTS' }
if ((NodeMajor) -ge 22) { Write-Host "  OK node $(node -v)" } else { $missing += 'Node.js 22+' }

Write-Host "[2/6] ffmpeg + ffprobe"
if (-not ((Has 'ffmpeg') -and (Has 'ffprobe'))) { WingetInstall 'Gyan.FFmpeg' 'FFmpeg' }
if ((Has 'ffmpeg') -and (Has 'ffprobe')) { Write-Host "  OK ffmpeg" } else { $missing += 'ffmpeg/ffprobe' }

Write-Host "[3/6] Google Chrome"
if (-not (ChromePath)) { WingetInstall 'Google.Chrome' 'Google Chrome' }
if (ChromePath) { Write-Host "  OK $(ChromePath)" } else { $missing += 'Google Chrome' }

Write-Host "[4/6] Python 3"
if (-not (PythonExe)) { WingetInstall 'Python.Python.3.12' 'Python 3.12' }
$py = PythonExe
if ($py) { Write-Host "  OK $py" } else { $missing += 'Python 3' }

Write-Host "[5/6] Môi trường Python riêng + edge-tts"
$venvPy = Join-Path $Skill '.venv\Scripts\python.exe'
if ($py -and -not (Test-Path $venvPy)) { & $py -m venv (Join-Path $Skill '.venv') }
if (Test-Path $venvPy) {
  & $venvPy -c "import edge_tts" 2>$null
  if ($LASTEXITCODE -ne 0) { & $venvPy -m pip install --quiet --disable-pip-version-check edge-tts | Out-Host }
  & $venvPy -c "import edge_tts" 2>$null
  if ($LASTEXITCODE -eq 0) { Write-Host "  OK edge-tts" } else { $missing += 'edge-tts (Python)' }
} else { $missing += 'edge-tts (Python)' }

Write-Host "[6/6] Thư viện npm (khoảng 445 MB, chỉ tải lần đầu)"
if ((NodeMajor) -ge 22) {
  if (-not (Test-Path (Join-Path $Skill 'node_modules\gsap'))) {
    Push-Location $Skill; npm ci --no-audit --no-fund | Out-Host; Pop-Location
  }
  if (Test-Path (Join-Path $Skill 'node_modules\gsap')) { Write-Host "  OK node_modules" } else { $missing += 'thư viện npm' }
} else { $missing += 'thư viện npm (cần Node trước)' }

if ($missing.Count) {
  Write-Host "CHƯA XONG, còn thiếu: $($missing -join ', ')" -ForegroundColor Red
  exit 1
}
Set-Content -Path (Join-Path $Skill '.setup-ok') -Value (Get-Date -Format s) -Encoding utf8
Write-Host "SETUP XONG. Video sẽ lưu ở: $(node (Join-Path $Skill 'engine\cli.mjs') where)" -ForegroundColor Green
exit 0
