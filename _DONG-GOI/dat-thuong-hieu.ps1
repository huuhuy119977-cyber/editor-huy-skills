# DAT THUONG HIEU CUA BAN cho bo skill (ten, viet tat, logo, khau hieu, loi keu goi, ten kenh).
# Chay:  powershell -ExecutionPolicy Bypass -File "D:\EDIT VIDEO CLAUDE\SKILLS-AI\_DONG-GOI\dat-thuong-hieu.ps1" -Ten "An Nhien Studio"
#        them neu co: -VietTat AN  -Logo "D:\logo.png"  -Slogan "..."  -Cta "Theo doi de xem them"  -Kenh "@annhien"
# Chay lai de doi sang thuong hieu khac bat cu luc nao.
param([Parameter(Mandatory=$true)][string]$Ten, [string]$VietTat, [string]$Logo, [string]$Slogan, [string]$Cta, [string]$Kenh)
$py = 'D:\EDIT VIDEO CLAUDE\TOOLS\Python312\python.exe'
$a = @('-I', (Join-Path $PSScriptRoot 'dat_thuong_hieu.py'), '--ten', $Ten)
if ($VietTat) { $a += @('--viet-tat', $VietTat) }; if ($Logo) { if (-not (Test-Path $Logo)) { throw "Khong thay file logo: $Logo" }; $a += @('--logo', (Resolve-Path $Logo).Path) }
if ($Slogan) { $a += @('--slogan', $Slogan) }; if ($Cta) { $a += @('--cta', $Cta) }; if ($Kenh) { $a += @('--kenh', $Kenh) }
& $py @a
