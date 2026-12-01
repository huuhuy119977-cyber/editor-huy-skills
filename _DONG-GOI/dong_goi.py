"""Nén MỖI skill thành 1 file .zip (không giữ bản sao nào khác) vào _DONG-GOI\\zip, kèm SHA256 và danh sách.
python dong_goi.py [tên_skill ...]     (không tham số = tất cả)
Bỏ qua: __pycache__, *.pyc, .venv (môi trường theo máy: tạo lại bằng setup của skill). Giữ node_modules để chạy ngay."""
import hashlib, os, sys, zipfile, datetime
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "zip")
SKIP_DIRS = {"__pycache__", ".venv", ".git"}
os.makedirs(OUT, exist_ok=True)
names = sys.argv[1:] or sorted(d for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d)) and not d.startswith("_"))
rows = []
for n in names:
    src = os.path.join(ROOT, n); zp = os.path.join(OUT, n + ".zip")
    if os.path.exists(zp): os.remove(zp)
    cnt = 0
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for dp, dn, fn in os.walk(src):
            dn[:] = [d for d in dn if d not in SKIP_DIRS]
            for f in fn:
                if f.endswith(".pyc"): continue
                full = os.path.join(dp, f); z.write(full, os.path.join(n, os.path.relpath(full, src)).replace("\\", "/")); cnt += 1
    h = hashlib.sha256(open(zp, "rb").read()).hexdigest(); mb = os.path.getsize(zp) / 1048576
    rows.append((n, cnt, mb, h)); print(f"{n:32s} {cnt:5d} tệp  {mb:7.1f} MB")
with open(os.path.join(OUT, "DANH_SACH.txt"), "w", encoding="utf-8") as f:
    f.write(f"Nén ngày {datetime.date.today()} — {len(rows)} skill\n\n")
    for n, c, mb, h in rows: f.write(f"{n}.zip\t{c} tệp\t{mb:.1f} MB\tSHA256 {h}\n")
print(f"\nTổng {len(rows)} file zip, {sum(r[2] for r in rows):.0f} MB -> {OUT}")
