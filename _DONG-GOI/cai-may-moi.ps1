# CAI BO SKILL EDIT VIDEO TREN MAY MOI (sau khi da chep goi vao D:\EDIT VIDEO CLAUDE).
# Chay:  powershell -ExecutionPolicy Bypass -File "D:\EDIT VIDEO CLAUDE\SKILLS-AI\_DONG-GOI\cai-may-moi.ps1"
#        -ChiKiemTra : chi kiem tra, khong thay doi gi (chay lai bao nhieu lan cung duoc).
# Lam: tao lien ket ~\.claude\skills -> SKILLS-AI, them ffmpeg/node/Python312 vao PATH nguoi dung, dat HF_HOME,
#      PLAYWRIGHT_BROWSERS_PATH, npm cache ve o D, tao thu muc lam viec; roi kiem tra tung thanh phan.
# Khong ghi de: neu ~\.claude\skills la thu muc that dang co noi dung, script dung lai va huong dan.
param([switch]$ChiKiemTra)
$ErrorActionPreference = 'Stop'
$R = 'D:\EDIT VIDEO CLAUDE'
$ok = 0; $loi = 0; $canhbao = 0
function OK($m){ Write-Host "  [OK]  $m" -ForegroundColor Green; $script:ok++ }
function LOI($m){ Write-Host "  [LOI] $m" -ForegroundColor Red; $script:loi++ }
function CB($m){ Write-Host "  [!]   $m" -ForegroundColor Yellow; $script:canhbao++ }

if (-not (Test-Path "$R\SKILLS-AI\video-dieu-phoi\SKILL.md")) { throw "Khong thay $R\SKILLS-AI. Bo skill phai nam dung o $R (moi duong dan trong skill co dinh o day)." }
$PY = "$R\TOOLS\Python312"; $FF = (Get-ChildItem "$R\TOOLS\ffmpeg" -Recurse -Filter ffmpeg.exe | Select -First 1).DirectoryName
$NODE = (Get-ChildItem "$R\TOOLS\node" -Recurse -Filter node.exe -Depth 2 | Select -First 1).DirectoryName
$link = Join-Path $env:USERPROFILE '.claude\skills'

if (-not $ChiKiemTra) {
  Write-Host "== Cai dat"
  foreach ($d in 'VIDEO-GOC','VIDEO-XUAT','VIEC-DANG-LAM\_tmp','CACHE\npm','CACHE\pip','CACHE\huggingface','CACHE\ms-playwright') { New-Item -ItemType Directory -Force "$R\$d" | Out-Null }
  # 1. lien ket skills
  New-Item -ItemType Directory -Force (Split-Path $link) | Out-Null
  if (Test-Path $link) {
    $it = Get-Item $link -Force
    if ($it.LinkType) {
      if (($it.Target | Select -First 1) -ieq "$R\SKILLS-AI") { Write-Host "  lien ket skills da dung" }
      else { CB "~\.claude\skills dang tro toi '$($it.Target)'. Neu muon doi: (Get-Item '$link').Delete() roi chay lai." }
    } elseif ((Get-ChildItem $link -Force | Measure-Object).Count -gt 0) {
      CB "~\.claude\skills la thu muc that dang co skill khac. KHONG ghi de. Chuyen cac skill do vao $R\SKILLS-KHAC (hoac SKILLS-AI), xoa thu muc rong ~\.claude\skills, roi chay lai."
    } else { Remove-Item $link -Force; New-Item -ItemType Junction -Path $link -Target "$R\SKILLS-AI" | Out-Null; Write-Host "  tao lien ket skills" }
  } else { New-Item -ItemType Junction -Path $link -Target "$R\SKILLS-AI" | Out-Null; Write-Host "  tao lien ket skills" }
  # 2. PATH nguoi dung (sao luu truoc)
  $old = [Environment]::GetEnvironmentVariable('Path','User'); if (-not $old) { $old = '' }
  $bk = "$R\TOOLS\path_user_backup_$(Get-Date -Format yyyyMMdd_HHmmss).txt"; Set-Content $bk $old -Encoding UTF8
  $dau = @($PY, "$PY\Scripts"); $cuoi = @($FF, $NODE)
  $giua = @($old -split ';' | Where-Object { $_ -and ($dau + $cuoi) -notcontains $_ })
  [Environment]::SetEnvironmentVariable('Path', (($dau + $giua + $cuoi) -join ';'), 'User')
  Write-Host "  PATH nguoi dung: them Python312 (dau), ffmpeg, node (cuoi). Sao luu: $bk"
  # 3. bien moi truong
  [Environment]::SetEnvironmentVariable('HF_HOME', "$R\CACHE\huggingface", 'User')
  [Environment]::SetEnvironmentVariable('PLAYWRIGHT_BROWSERS_PATH', "$R\CACHE\ms-playwright", 'User')
  & "$NODE\npm.cmd" config set cache "$R\CACHE\npm" --location=user | Out-Null
  & "$PY\python.exe" -m pip config --user set global.cache-dir "$R\CACHE\pip" 2>$null | Out-Null
  Write-Host "  HF_HOME, PLAYWRIGHT_BROWSERS_PATH, npm/pip cache -> o D"
}

# nap lai bien cho phien nay
$env:Path = [Environment]::GetEnvironmentVariable('Path','User') + ';' + [Environment]::GetEnvironmentVariable('Path','Machine')
$env:HF_HOME = [Environment]::GetEnvironmentVariable('HF_HOME','User'); $env:PLAYWRIGHT_BROWSERS_PATH = [Environment]::GetEnvironmentVariable('PLAYWRIGHT_BROWSERS_PATH','User')

Write-Host "`n== Kiem tra"
$it = Get-Item $link -Force -ErrorAction SilentlyContinue
if ($it -and $it.LinkType -and (($it.Target | Select -First 1) -ieq "$R\SKILLS-AI")) { OK "lien ket ~\.claude\skills -> SKILLS-AI" } else { LOI "chua co lien ket ~\.claude\skills -> SKILLS-AI" }
function Ver($ten, $exe, $args2, $mau) { try { $v = (& $exe @args2 2>&1 | Select -First 1) -as [string]; if ($v -match $mau) { OK "$ten : $v" } else { LOI "$ten : $v" } } catch { LOI "$ten : khong chay duoc ($exe)" } }
Ver 'ffmpeg' 'ffmpeg' @('-version') 'ffmpeg version'
Ver 'ffprobe' 'ffprobe' @('-version') 'ffprobe version'
Ver 'node' 'node' @('-v') '^v2[0-9]'
Ver 'python (PATH)' 'python' @('--version') '3\.12'
function PyImp($ten, $py, $mods) { if (-not (Test-Path $py)) { LOI "$ten : thieu $py"; return }; $o = & $py -c "import $mods; print('ok')" 2>&1 | Select -Last 1; if ("$o" -eq 'ok') { OK "$ten : $mods" } else { LOI "$ten : $o" } }
PyImp 'Python312' "$PY\python.exe" 'faster_whisper, cv2, PIL, numpy, edge_tts'
PyImp 'effects .venv' "$R\SKILLS-AI\effects\.venv\Scripts\python.exe" 'mediapipe, cv2'
PyImp 'giai-thich-noi-bat .venv' "$R\SKILLS-AI\tao-video-giai-thich-noi-bat\.venv\Scripts\python.exe" 'edge_tts'
PyImp 'lemo-opuscar .venv' "$R\TOOLS\skill-repos\lemo-opuscar\.venv\Scripts\python.exe" 'numpy, scipy, soundfile'
$amv = @('.venv', '.venv-cpu') | Where-Object { Test-Path "$R\TOOLS\am-thanh-ai\$_\Scripts\python.exe" }
if ($amv) { foreach ($v in $amv) { PyImp "am thanh AI $v (VieNeu, Demucs, WhisperX)" "$R\TOOLS\am-thanh-ai\$v\Scripts\python.exe" 'torch, vieneu, demucs, whisperx' } }
else { LOI 'thieu TOOLS\am-thanh-ai\.venv hoac .venv-cpu (giong doc, tach giong, phu de)' }
if (Test-Path "$R\TOOLS\ACE-Step-1.5\.venv\Scripts\python.exe") { PyImp 'ACE-Step .venv (nhac AI, can card NVIDIA)' "$R\TOOLS\ACE-Step-1.5\.venv\Scripts\python.exe" 'torch, acestep' }
else { CB 'khong co ACE-Step (tao nhac AI) - binh thuong voi ban laptop; dung kho nhac CC0 hoac music.py gen' }
foreach ($x in 'deep-filter.exe','auto-editor.exe') { if (Test-Path "$R\TOOLS\am-thanh-ai\bin\$x") { OK "cong cu am thanh: $x" } else { LOI "thieu TOOLS\am-thanh-ai\bin\$x" } }
$ns = (Get-ChildItem "$R\TU-LIEU\SFX" -Recurse -File -Include *.ogg,*.wav,*.mp3 -ErrorAction SilentlyContinue | Measure-Object).Count
$nn = (Get-ChildItem "$R\TU-LIEU\NHAC" -Recurse -File -Include *.mp3,*.wav,*.ogg -ErrorAction SilentlyContinue | Measure-Object).Count
if ($ns -gt 0) { OK "kho SFX CC0: $ns tep" } else { CB 'chua co kho SFX (TU-LIEU\SFX)' }
if ($nn -gt 0) { OK "kho nhac nen CC0: $nn bai" } else { CB 'chua co kho nhac (TU-LIEU\NHAC)' }
if (Test-Path "$R\.mcp.json") { OK 'MCP sfxmint (.mcp.json) - Claude hoi cho phep o lan dau mo thu muc' } else { CB 'thieu .mcp.json (MCP sfxmint)' }
foreach ($n in 'SKILLS-AI\tao-video-giai-thich-noi-bat','SKILLS-AI\tao-video-giai-thich','TOOLS\skill-repos\explainer-studio','TOOLS\skill-repos\claude-motion','TOOLS\skill-repos\lemo-opuscar') { if (Test-Path "$R\$n\node_modules") { OK "node_modules: $n" } else { LOI "thieu node_modules: $n (vao thu muc do chay: npm ci)" } }
if (Get-ChildItem "$env:HF_HOME" -Recurse -Directory -Filter 'models--Systran--faster-whisper-small' -ErrorAction SilentlyContinue) { OK 'model Whisper small' } else { CB 'chua co model Whisper small (se tu tai ~460 MB khi dung lan dau)' }
if ((Get-ChildItem "$env:PLAYWRIGHT_BROWSERS_PATH" -Directory -ErrorAction SilentlyContinue | Measure-Object).Count -gt 0) { OK 'trinh duyet Playwright dung chung' } else { CB 'chua co trinh duyet Playwright (skill se tu tai khi can)' }
if ((Test-Path 'C:\Program Files\Google\Chrome\Application\chrome.exe') -or (Test-Path "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe") -or (Test-Path "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe")) { OK 'Google Chrome' } else { LOI 'chua cai Google Chrome (can cho render video giai thich): https://www.google.com/chrome' }
$nf = (Get-ChildItem "$R\TU-LIEU\FONT" -Recurse -File -Include *.ttf,*.otf -ErrorAction SilentlyContinue | Measure-Object).Count
if ($nf -gt 0) { OK "thu vien phong: $nf tep" } else { LOI 'thieu TU-LIEU\FONT' }
$kai = @(Get-ChildItem 'C:\Windows\Fonts', "$env:LOCALAPPDATA\Microsoft\Windows\Fonts" -File -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'kaiti|simkai|STKAITI|AdobeKaiti|msyh|simsun|mingliu' })
if ($kai.Count) { OK "phong chu Han (theme thuy-mac): $($kai[0].Name)" } else { CB 'khong thay phong chu Han (KaiTi/YaHei/SimSun): theme thuy-mac se dung phong thay the; cai them goi phong tieng Trung trong Windows Settings > Fonts neu can' }
if (Test-Path "$env:USERPROFILE\.claude") { OK 'Claude Code da tung chay tren may nay' } else { CB 'chua thay ~\.claude: cai Claude Code (claude.com/download) va dang nhap' }
if ((Test-Path "$R\SKILLS-AI\video-bo-nhan-dien\brand\mac-dinh.json") -and -not (Test-Path "$R\SKILLS-AI\_DONG-GOI\thuong-hieu-hien-tai.json")) { CB 'chua dat thuong hieu: chay dat-thuong-hieu.ps1 -Ten "Ten cua ban" [-Logo logo.png] (xem HUONG-DAN-CHUYEN-MAY.txt)' }
$k = & "$PY\python.exe" -I "$R\SKILLS-AI\_DONG-GOI\kiem_tra_skill.py" 2>&1 | Select -Last 1
if ("$k" -match '^OK') { OK "skill: $k" } else { LOI "skill: $k" }

Write-Host ("`n== KET QUA: {0} OK, {1} canh bao, {2} loi" -f $ok, $canhbao, $loi) -ForegroundColor ($(if ($loi) {'Red'} elseif ($canhbao) {'Yellow'} else {'Green'}))
if (-not $ChiKiemTra) { Write-Host 'Mo PHIEN MOI cua Claude Code (de nhan PATH + skill), go / de thay 51 skill, hoac /video-dieu-phoi.' }
