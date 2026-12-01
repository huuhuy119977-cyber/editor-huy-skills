# DONG GOI DAY DU bo skill edit video de mang sang may khac (o cung ngoai / USB / o mang).
# Chay:  powershell -ExecutionPolicy Bypass -File dong-goi.ps1 -Dich "E:\GOI-EDIT-VIDEO"
#        them -ThuNghiem de chi liet ke + tinh dung luong, khong chep gi.
# Ket qua: <Dich>\EDIT VIDEO CLAUDE\...  (chep nguyen thu muc nay vao D:\ cua may moi, roi chay cai-may-moi.ps1)
# Mang theo: SKILLS-AI (51 skill + .venv + node_modules), TOOLS\{ffmpeg,node,Python312,skill-repos}, TU-LIEU (phong, logo, nhac),
#            CACHE\{huggingface (model Whisper), ms-playwright (trinh duyet)}, DANH-SACH-SKILL.md.
# KHONG mang: video (VIDEO-GOC, VIDEO-XUAT, VIEC-DANG-LAM), TOOLS\{npm-global, rea, Python314, _installers}, CACHE\{npm, pip}, zip cu.
#            + am thanh AI: TOOLS\am-thanh-ai (VieNeu, Demucs, WhisperX, deep-filter, auto-editor), kho SFX/nhac CC0, .mcp.json.
# (mac dinh = GOI FULL): them thu vien AI ban GPU (.venv) + ACE-Step kem model (~34 GB tong) - cho PC co card NVIDIA.
# -ChoBan : GOI CHIA SE / LAPTOP (~10 GB) - xoa ten tac gia (giu file giay phep), bo font/anh/video co rui ro ban quyen,
#           thay thuong hieu bang chu giu cho "EDITOR HUY", bo logo that; chi kem thu vien AI ban CPU (.venv-cpu),
#           KHONG kem ACE-Step. Nguoi nhan chay dat-thuong-hieu.ps1 de dat thuong hieu cua ho.
param([Parameter(Mandatory=$true)][string]$Dich, [switch]$ThuNghiem, [switch]$ChoBan)
$ErrorActionPreference = 'Stop'
$GOC = 'D:\EDIT VIDEO CLAUDE'
$DST = Join-Path $Dich 'EDIT VIDEO CLAUDE'
if ($DST.TrimEnd('\') -ieq $GOC) { throw 'Dich khong duoc trung thu muc goc.' }

# (nguon tuong doi, thu muc bo qua)
$phan = @(
  @('SKILLS-AI',              @('zip','__pycache__')),
  @('TOOLS\ffmpeg',           @()),
  @('TOOLS\node',             @()),
  @('TOOLS\Python312',        @('__pycache__')),
  @('TOOLS\skill-repos',      @('.git','__pycache__')),
  @('TU-LIEU',                @()),
  @('CACHE\huggingface',      @()),
  @('CACHE\ms-playwright',    @())
)
if ($ChoBan) {
  # Goi chia se / laptop: thu vien AI ban CPU (.venv-cpu), KHONG kem ban GPU (.venv) va ACE-Step (can card NVIDIA, ~15 GB)
  $phan += ,@('TOOLS\am-thanh-ai', @('__pycache__', '.venv'))
} else {
  # Goi Full: ca ban GPU + CPU, ACE-Step kem model (checkpoints) de khong phai tai lai
  $phan += ,@('TOOLS\am-thanh-ai', @('__pycache__'))
  $phan += ,@('TOOLS\ACE-Step-1.5', @('.git', '__pycache__', 'gradio_outputs', 'outputs'))
}
$tong = 0
foreach ($p in $phan) {
  $s = Join-Path $GOC $p[0]
  if (-not (Test-Path $s)) { Write-Host "  THIEU (bo qua): $s" -ForegroundColor Yellow; continue }
  $mb = [math]::Round(((Get-ChildItem $s -Recurse -File -Force -ErrorAction SilentlyContinue | Where-Object { $f=$_.FullName; -not ($p[1] | Where-Object { $f -match ('\\' + [regex]::Escape($_) + '\\') }) } | Measure-Object Length -Sum).Sum) / 1MB)
  $tong += $mb; Write-Host ("{0,8} MB  {1}" -f $mb, $p[0])
}
Write-Host ("{0,8} MB  TONG (~{1:N1} GB)" -f $tong, ($tong / 1024))
if ($ThuNghiem) { Write-Host "`nChe do thu nghiem: khong chep gi."; return }

New-Item -ItemType Directory -Force $DST | Out-Null
$root = [IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Dich))
if ($root -match '^[A-Za-z]:\\$') {   # o dia thuong: kiem dung luong trong; duong dan mang (\\...) thi bo qua
  $free = (Get-PSDrive $root.Substring(0,1)).Free / 1MB
  if ($free -lt $tong * 1.05) { throw ("O dich chi con {0:N0} MB, can ~{1:N0} MB." -f $free, $tong) }
}

foreach ($p in $phan) {
  $s = Join-Path $GOC $p[0]; if (-not (Test-Path $s)) { continue }
  $d = Join-Path $DST $p[0]
  $xd = @(); foreach ($x in $p[1]) { $xd += '/XD'; $xd += $x }
  Write-Host "Chep $($p[0]) ..."
  robocopy $s $d /E /COPY:DAT /DCOPY:DAT /R:1 /W:1 /NFL /NDL /NJH /NP @xd | Out-Null
  if ($LASTEXITCODE -ge 8) { throw "robocopy loi ($LASTEXITCODE) khi chep $($p[0])" }
}
Copy-Item (Join-Path $GOC 'DANH-SACH-SKILL.md') $DST -Force -ErrorAction SilentlyContinue
Copy-Item (Join-Path $GOC '.mcp.json') $DST -Force -ErrorAction SilentlyContinue   # MCP sfxmint (SFX CC0)
if ($ChoBan) {
  Write-Host "Lam sach ban sao (xoa ten tac gia, thay thuong hieu) ..."
  & "$GOC\TOOLS\Python312\python.exe" -I (Join-Path $PSScriptRoot 'lam-sach-ban-sao.py') $DST
  if ($LASTEXITCODE) { throw 'Lam sach that bai.' }
  Remove-Item (Join-Path $DST 'SKILLS-AI\_DONG-GOI\lam-sach-ban-sao.py'), (Join-Path $DST 'SKILLS-AI\_DONG-GOI\thuong-hieu-hien-tai.json') -Force -ErrorAction SilentlyContinue
  Remove-Item (Join-Path $DST '_bao-cao-lam-sach.json') -Force -ErrorAction SilentlyContinue
  Copy-Item (Join-Path $PSScriptRoot 'dat-thuong-hieu.ps1') $Dich -Force
}
foreach ($f in 'cai-may-moi.ps1','HUONG-DAN-CHUYEN-MAY.txt') { Copy-Item (Join-Path $PSScriptRoot $f) $Dich -Force }
foreach ($d in 'VIDEO-GOC','VIDEO-XUAT','VIEC-DANG-LAM\_tmp','CACHE\npm','CACHE\pip') { New-Item -ItemType Directory -Force (Join-Path $DST $d) | Out-Null }
Write-Host "`nXONG: $DST" -ForegroundColor Green
Write-Host "May moi: chep '$DST' thanh 'D:\EDIT VIDEO CLAUDE', roi chay cai-may-moi.ps1 (xem HUONG-DAN-CHUYEN-MAY.txt)."
