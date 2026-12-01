"""Đếm chữ lời thoại trong kịch bản (bảng markdown cột "Lời thoại") và ước thời lượng.
python -I dem_chu.py <script.md> [toc_do_chu_moi_giay=3.5]
In ra từng đoạn: số chữ, số giây ước tính, mốc thời gian cộng dồn; cảnh báo câu > 20 chữ.
"""
import sys, re

path = sys.argv[1]
rate = float(sys.argv[2]) if len(sys.argv) > 2 else 3.5
lines = open(path, encoding="utf-8").read().splitlines()

col = None
rows = []
for ln in lines:
    if not ln.strip().startswith("|"):
        col = None
        continue
    cells = [c.strip() for c in ln.strip().strip("|").split("|")]
    if col is None:
        for i, c in enumerate(cells):
            if c.lower().startswith("lời thoại"):
                col = i
        continue
    if set("".join(cells)) <= set("-: "):
        continue
    if col < len(cells):
        rows.append((cells[1] if len(cells) > 1 else "", cells[col]))

out = []
t = 0.0
total = 0
for doan, text in rows:
    clean = re.sub(r"[*_`]", "", text)
    n = len(clean.split())
    sec = n / rate
    warn = []
    for s in re.split(r"[.!?…]+", clean):
        if len(s.split()) > 20:
            warn.append("câu dài %d chữ" % len(s.split()))
    out.append("%5.1f-%5.1fs | %3d chữ | %-14s | %s" % (t, t + sec, n, doan[:14], "; ".join(warn)))
    t += sec
    total += n
out.append("TỔNG: %d chữ ≈ %.0f giây (tốc độ %.1f chữ/giây)" % (total, t, rate))
sys.stdout.buffer.write(("\n".join(out) + "\n").encode("utf-8"))
