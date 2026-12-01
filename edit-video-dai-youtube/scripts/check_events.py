"""Kiểm tra chồng lấn: sketch (khoanh vùng) KHÔNG được đè lên thẻ animation, phụ đề, CTA, Like/Sub (theo thời gian ∧ không gian, có tính zoom)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_tv as R, tvlib as L
W, H = 1920, 1080
def to_screen(t, x0, y0, x1, y1):
    z = R.active_zoom(t); a = R.zoom_amount(t)
    if not z or a <= 1.001: return x0, y0, x1, y1
    cw, ch = W / a, H / a; cx, cy = R.zoom_center(t, z)
    ox = min(max(cx - cw / 2, 0), W - cw); oy = min(max(cy - ch / 2, 0), H - ch)
    return (x0 - ox) * a, (y0 - oy) * a, (x1 - ox) * a, (y1 - oy) * a
def inter(a, b): return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]
bad = 0
for e in R.EV:
    if e["kind"] != "sketch": continue
    bx = e["box"]; lw = int(L.text_w(e.get("label") or "", L.sans(30, "Bold"))) + 40
    base = (bx[0] - 12, bx[1] - 12, max(bx[2], bx[0] + lw) + 12, bx[3] + 80)
    t = e["t0"]
    while t < e["t0"] + e["dur"]:
        sk = to_screen(t, *base)
        for c in R.EV:
            if c["kind"] == "card" and c["t0"] <= t < c["t0"] + c["dur"]: bad += 1; print(f"⚠ sketch '{e['label']}' @{t:.1f}s đè thẻ {c['tpl']}")
            if c["kind"] in ("cta", "likesub") and c["t0"] <= t < c["t0"] + c["dur"]:
                r = (L.W // 2 - 360, 840, L.W // 2 + 360, 970) if c["kind"] == "cta" else (40, 36, 600, 176)
                if inter(sk, r): bad += 1; print(f"⚠ sketch '{e['label']}' @{t:.1f}s đè {c['kind']}")
        sb = next((x for x in R.SUBS if x["s"] <= t <= x["e"]), None)
        if sb:
            z = R.active_zoom(t); top = bool(z and R.zoom_amount(t) > 1.02 and z.get("c") and z["c"][1] > 640)
            cx0, cy0, cx1, cy1 = R.cam_rect(t); fr_ = (cx1 + 30, 1890) if cx1 < 960 else (30, cx0 - 30)
            sr = (fr_[0], 90, fr_[1], 215) if top else (fr_[0], 850, fr_[1], 1010)
            if inter(sk, sr): bad += 1; print(f"⚠ sketch '{e['label']}' @{t:.1f}s đè phụ đề '{sb['text'][:30]}' (sketch {tuple(int(v) for v in sk)}, sub {sr})")
        t += 0.5
print("xong;", bad, "chồng lấn")
