"""Kiểm mật độ dựng so với chuẩn của phong cách (chuan.json) TRƯỚC khi render.

  python -I kiem_mat_do.py --dur 66.2 --style quang-cao-ugc --plan plan_fx.json
         [--items items.json] [--inserts inserts.json] [--map ban-do-dung.json]

Đọc: plan_fx.json (zooms, transitions), items.json (text/icon/image), inserts.json (footage trám),
ban-do-dung.json (mục "dong_bang": [{"at":..,"dur":..}], "hieu_ung": [{"t0":..,"t1":..}]).
In báo cáo, thoát mã 1 nếu còn mục CHƯA ĐẠT.
"""
import argparse, json, os, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))


def load(path):
    if not path:
        return None
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def as_list(obj, key):
    if obj is None:
        return []
    if isinstance(obj, list):
        return obj
    return obj.get(key) or []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dur", type=float, required=True, help="độ dài video (giây)")
    ap.add_argument("--style", required=True)
    ap.add_argument("--plan"); ap.add_argument("--items"); ap.add_argument("--inserts"); ap.add_argument("--map")
    ap.add_argument("--panels", help="panels.json của hien_thi.py (bảng chữ vùng trên, thẻ câu chốt)")
    a = ap.parse_args()

    chuan_all = load(os.path.join(os.path.dirname(HERE), "chuan.json"))
    if a.style not in chuan_all or a.style.startswith("_"):
        sys.exit("Không có phong cách '%s'. Có: %s" % (a.style, ", ".join(k for k in chuan_all if not k.startswith("_"))))
    c = chuan_all[a.style]
    chung = chuan_all.get("_chung", {})
    dur = a.dur
    k = dur / 60.0

    plan = load(a.plan) or {}
    zooms = as_list(plan, "zooms")
    trans = as_list(plan, "transitions") + as_list(plan, "cuts")
    items = as_list(load(a.items), "items")
    inserts = as_list(load(a.inserts), "inserts")
    emap = load(a.map) or {}
    freezes = as_list(emap, "dong_bang") if isinstance(emap, dict) else []
    fx = as_list(emap, "hieu_ung") if isinstance(emap, dict) else []

    rows = []  # (ok, tên, thực tế, yêu cầu, gợi ý)

    def need(lo_hi):
        return max(1, round(lo_hi[0] * k)), max(1, round(lo_hi[1] * k))

    # 1. số zoom
    lo, hi = need(c["zoom_moi_60s"])
    n = len(zooms)
    rows.append((lo <= n <= hi, "Số lần zoom", str(n), "%d–%d" % (lo, hi),
                 "thêm zoom ở câu nhấn" if n < lo else "bớt zoom, đang rối"))

    # 2. độ sâu zoom + đa dạng
    if zooms:
        tos = [float(z.get("to", 1)) for z in zooms]
        zmin, zmax = c["zoom_max"]
        rows.append((max(tos) >= zmin, "Zoom sâu nhất", "%.2f" % max(tos), "≥ %.2f (tối đa %.2f)" % (zmin, zmax),
                     "ít nhất một zoom mạnh ở câu chốt"))
        rows.append((max(tos) <= zmax + 1e-6, "Zoom không quá tay", "%.2f" % max(tos), "≤ %.2f" % zmax, "giảm mức zoom (mờ hình)"))
        if chung.get("zoom_da_dang", True):
            levels = len({round(t, 2) for t in tos})
            centres = len({(round(float(z.get("cx", .5)), 1), round(float(z.get("cy", .4)), 1)) for z in zooms})
            want = 3 if n >= 4 else min(2, n)
            rows.append((levels >= want, "Mức zoom khác nhau", str(levels), "≥ %d" % want, "đừng zoom cùng một mức"))
            rows.append((centres >= 2 or n < 3, "Tâm zoom khác nhau", str(centres), "≥ 2", "zoom vào mặt, tay, sản phẩm chứ không chỉ giữa khung"))

    # 3. điểm nhấn mạnh: punch + đóng băng + hiệu ứng
    punches = [t for t in trans if t.get("type") == "punch"]
    if "punch_toi_da" in chung:  # 18/11/2026: anh không muốn giật zoom
        rows.append((len(punches) <= chung["punch_toi_da"], "Giật zoom (punch)", str(len(punches)), "≤ %d" % chung["punch_toi_da"],
                     "đổi punch sang flash/dip; giật zoom làm rối mắt và đẩy sản phẩm ra khỏi khung"))
    n_emph = len(punches) + len(freezes) + len(fx)
    lo, hi = need(c["nhan_manh_moi_60s"])
    rows.append((n_emph >= lo, "Điểm nhấn mạnh (punch + đóng băng + hiệu ứng)", "%d (punch %d, đóng băng %d, hiệu ứng %d)" % (n_emph, len(punches), len(freezes), len(fx)),
                 "%d–%d" % (lo, hi), "thêm đóng băng/punch ở câu chốt, con số, cú twist"))
    rows.append((len(freezes) + len(fx) >= 1 or dur < 20, "Có ít nhất 1 đóng băng hoặc hiệu ứng đặc biệt", str(len(freezes) + len(fx)), "≥ 1", "chọn 1 câu đáng dừng hình nhất"))

    # 4. trám
    img_items = [i for i in items if i.get("type") == "image"]
    spans = [(float(x["t0"]), float(x["t1"])) for x in inserts + img_items if "t0" in x and "t1" in x]
    spans.sort(); cover = 0.0; end = -1.0
    for s, e in spans:
        s = max(s, end); cover += max(0.0, e - s); end = max(end, e)
    pct = 100 * cover / dur if dur else 0
    lo_p, hi_p = c["tram_phan_tram"]
    rows.append((lo_p <= pct <= hi_p, "Cảnh trám (% thời lượng)", "%.0f%% (%d cảnh)" % (pct, len(spans)), "%d–%d%%" % (lo_p, hi_p),
                 "thêm cảnh trám: footage, cảnh cận trong clip gốc, đồ hoạ motion-broll" if pct < lo_p else "bớt trám, giữ mặt người nói"))

    # 5. khoảng trống không có thay đổi hình
    ev = [float(z["t0"]) for z in zooms if "t0" in z] + [float(t["at"]) for t in trans if "at" in t]
    ev += [float(i["t0"]) for i in items if "t0" in i] + [s for s, _ in spans]
    ev += [float(f["at"]) for f in freezes if "at" in f] + [float(f["t0"]) for f in fx if "t0" in f]
    panels = as_list(load(a.panels), "panels")
    for p in panels:
        ev.append(float(p["t0"]))
        ev += [float(l["at"]) for l in p.get("lines", []) if "at" in l]
    ev = sorted(set(ev))
    pts = [0.0] + ev + [dur]

    fx_spans = [(float(f["t0"]), float(f["t1"])) for f in fx if "t0" in f and "t1" in f]

    def uncovered(a0, b0):  # phần khoảng (a0,b0) không nằm trong cảnh trám / hiệu ứng (tự chúng đã là hình đổi)
        segs = [(a0, b0)]
        for s, e in spans + fx_spans:
            nxt = []
            for x, y in segs:
                if e <= x or s >= y:
                    nxt.append((x, y))
                else:
                    if s > x: nxt.append((x, s))
                    if e < y: nxt.append((e, y))
            segs = nxt
        return max([y - x for x, y in segs] + [0.0])

    gaps = [(uncovered(pts[i], pts[i + 1]), pts[i]) for i in range(len(pts) - 1)]
    g, at = max(gaps) if gaps else (dur, 0)
    rows.append((g <= c["khoang_trong_toi_da_s"], "Khoảng dài nhất không đổi hình", "%.1fs (từ %.1fs)" % (g, at), "≤ %.1fs" % c["khoang_trong_toi_da_s"],
                 "chèn zoom/chữ/trám vào đoạn này"))

    # 6. hook
    n3 = len([t for t in ev if t <= 3.0])
    rows.append((n3 >= c["su_kien_3s_dau"], "Sự kiện hình trong 3 giây đầu", str(n3), "≥ %d" % c["su_kien_3s_dau"], "hook: chữ lớn + zoom/punch ngay đầu"))

    # 7. chuẩn hiển thị (duyệt 16/11/2026): không icon/sticker; chữ nhấn là bảng vùng trên, thưa
    icons = [i for i in items if i.get("type") in ("icon", "sticker", "emoji")]
    rows.append((len(icons) == 0, "Icon / sticker", str(len(icons)), "0", "bỏ icon; chỉ dùng sticker khi anh đưa bộ riêng và dặn dùng"))
    old_text = [i for i in items if i.get("type") == "text"]
    rows.append((len(old_text) == 0, "Chữ nhấn kiểu cũ (items.json)", str(len(old_text)), "0", "chuyển sang panels.json của hien_thi.py"))
    pc = sorted([p for p in panels if p.get("type", "panel") in ("panel", "card")], key=lambda p: p["t0"])
    max_p = max(1, int(dur / 6.0))
    rows.append((len(pc) <= max_p, "Số bảng chữ / thẻ câu chốt", str(len(pc)), "≤ %d (1 bảng mỗi 6–8s)" % max_p, "bớt bảng, gộp ý thành danh sách hiện dần"))
    over = sum(1 for i in range(1, len(pc)) if pc[i]["t0"] < pc[i - 1]["t1"])
    rows.append((over == 0, "Bảng chữ chồng thời gian", str(over), "0", "cùng lúc chỉ phụ đề + 1 bảng"))
    # 18/11/2026: chữ và hiệu ứng phải đọc kịp
    if "dong_hien_dan_giu_s" in chung:
        need_s = chung["dong_hien_dan_giu_s"]
        short = [p for p in pc for l in p.get("lines", []) if "at" in l and float(p["t1"]) - float(l["at"]) < need_s - 1e-6]
        rows.append((not short, "Dòng hiện dần còn giữ đủ lâu", "%d dòng ngắn" % len(short), "≥ %.1fs sau khi hiện" % need_s,
                     "cho dòng hiện sớm hơn hoặc kéo dài bảng"))
    if "hieu_ung_toi_thieu_s" in chung and fx:
        need_s = chung["hieu_ung_toi_thieu_s"]
        short = [f for f in fx if "t0" in f and "t1" in f and float(f["t1"]) - float(f["t0"]) < need_s - 1e-6]
        rows.append((not short, "Hiệu ứng giữ đủ lâu", ", ".join("%s %.1fs" % (f.get("ten", "?"), float(f["t1"]) - float(f["t0"])) for f in short) or "đạt",
                     "≥ %.1fs mỗi hiệu ứng" % need_s, "kéo dài hiệu ứng để người xem đọc kịp"))

    # 8. chuyển cảnh không lặp liên tiếp
    seq = [t.get("type") for t in sorted(trans, key=lambda x: x.get("at", 0))]
    rep = sum(1 for i in range(1, len(seq)) if seq[i] == seq[i - 1])
    rows.append((rep == 0, "Chuyển cảnh lặp kiểu liên tiếp", str(rep), "0", "xen kẽ kiểu chuyển cảnh"))
    if len(seq) >= 4:
        rows.append((len(set(seq)) >= 3, "Số kiểu chuyển cảnh", str(len(set(seq))), "≥ 3", "thêm kiểu khác (xfade slide/wipe, whip, zoom-through)"))

    bad = [r for r in rows if not r[0]]
    print("KIỂM MẬT ĐỘ DỰNG — phong cách: %s (%s) — video %.1fs" % (a.style, c["mo_ta"], dur))
    for ok, name, got, want, tip in rows:
        print("  [%s] %-48s %-34s yêu cầu %s%s" % ("ĐẠT" if ok else "CHƯA", name, got, want, "" if ok else "  → " + tip))
    print("KẾT QUẢ: %d/%d đạt.%s" % (len(rows) - len(bad), len(rows), "" if not bad else " Sửa kế hoạch rồi kiểm lại trước khi render."))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
