"""Gắn nội dung / Tag / ghi chú / đề xuất tay vào catalog.json rồi dựng lại bảng.
  python -I gan_tag.py <thư mục analysis> <tags.json>
tags.json: {"S001": {"noi_dung": "...", "tags_ai": ["...", "..."], "ghi_chu": "...", "de_xuat_tay": "Giữ|Xem lại|Bỏ khi dựng|Minh hoạ"}, ...}
Có thể dùng khoảng: {"S001-S006": {...}} áp cho mọi cảnh trong khoảng (theo số).
Các trường này được giữ lại khi chạy lại phan_tich_source.py (file không đổi).
"""
import json, os, sys, subprocess

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
out, tag_path = sys.argv[1], sys.argv[2]
cat = os.path.join(out, "catalog.json")
data = json.load(open(cat, encoding="utf-8"))
tags = json.load(open(tag_path, encoding="utf-8"))
by_id = {s["id"]: s for s in data["scenes"]}
n = 0
for key, val in tags.items():
    if "-" in key:
        a, b = key.split("-")
        ids = [f"S{i:03d}" for i in range(int(a[1:]), int(b[1:]) + 1)]
    else:
        ids = [key]
    for i in ids:
        if i not in by_id:
            print("không có cảnh", i)
            continue
        for k in ("noi_dung", "tags_ai", "ghi_chu", "de_xuat_tay"):
            if k in val:
                by_id[i][k] = val[k]
        n += 1
tmp = cat + ".tmp"
json.dump(data, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
os.replace(tmp, cat)
print("đã gắn", n, "cảnh")
here = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, "-I", os.path.join(here, "phan_tich_source.py"), "--bang", "--out", out])
