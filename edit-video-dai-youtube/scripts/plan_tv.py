"""Tác giả kế hoạch dựng (thời gian = giây trên video xuất). Sinh work/events.json. Số liệu lấy từ LỜI NÓI / màn hình."""
import json, os
BASE = os.path.dirname(os.path.abspath(__file__)); WK = os.path.join(BASE, "..", "work")
E = []
import subprocess, numpy as np
VID = r"D:/EDIT VIDEO CLAUDE/VIEC-DANG-LAM/topview-ai-film-studio-2-huong-dan-0.mp4"
def _crop_frames(box, a, b, fps):
    x0, y0, x1, y1 = [int(v) for v in box]; pad = 8; X0, Y0 = max(0, x0 - pad), max(0, y0 - pad); w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", VID, "-vf", f"crop={w}:{h}:{X0}:{Y0},fps={fps},format=gray", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w).astype(int)
def stable_ranges(box, t_from, t_to):
    """Các khoảng thời gian mục cần khoanh HIỂN THỊ ĐẦY ĐỦ (vùng có chi tiết: độ lệch chuẩn > 25) và ỔN ĐỊNH (khung liên tiếp gần như không đổi);
    nối các khoảng bị đứt ngắn (<=0.8s: con trỏ lướt qua/nhấp nháy) nếu nội dung hai bên giống nhau."""
    fr = _crop_frames(box, t_from, t_to, 10).astype(float)
    if len(fr) < 3: return []
    ok = [bool(f.std() > 25 and (np.abs(f - fr[i - 1]).mean() < 3.5 if i else False)) for i, f in enumerate(fr)]
    i = 1
    while i < len(ok):                                   # nối khoảng đứt
        if not ok[i] and ok[i - 1]:
            j = i
            while j < len(ok) and not ok[j] and j - i < 8: j += 1
            if j < len(ok) and ok[j] and (j - i <= 5 or np.abs(fr[i - 1] - fr[j]).mean() < 8):
                for q in range(i, j): ok[q] = True
            i = j
        else: i += 1
    runs = []; i = 0
    while i < len(ok):
        if ok[i]:
            k = i
            while k < len(ok) and ok[k]: k += 1
            runs.append((t_from + i / 10, t_from + k / 10)); i = k
        else: i += 1
    return [r for r in runs if r[1] - r[0] >= 1.0]
    return t_from
def mmss(m, s): return m * 60 + s
def card(tpl, t0, dur, bg="dim", **args): E.append(dict(kind="card", tpl=tpl, t0=t0, dur=dur, bg=bg, args=args))
def cta(t0, dur, text, emp=None): E.append(dict(kind="cta", t0=t0, dur=dur, args=dict(text=text, emp=emp or text)))
def likesub(t0, corner="tl", dur=8.1): E.append(dict(kind="likesub", t0=t0, dur=dur, corner=corner))
def sketch(t0, dur, box, label=None): E.append(dict(kind="sketch", t0=t0, dur=dur, box=box, label=label))
def zoom(t0, dur, z=1.25, typing=False, include=None):
    """Zoom VỪA PHẢI (1.25 thao tác, 1.4 gõ chữ), tâm CỐ ĐỊNH, luôn giữ con trỏ trong khung (render_tv.plan_zoom)."""
    e = dict(kind="zoom", t0=round(t0, 2), dur=dur, z=z)
    if typing: e["typing"] = True
    if include: e["include"] = include
    E.append(e)

# ---- Mở đầu / chi phí
card("caption", mmss(0, 34.6), 5.4, line1="tạo video không tốn", emp="credit", sub="Gói không giới hạn · cuối video")
cta(mmss(0, 45.5), 5.0, "Link đăng ký ở phần mô tả")
# ---- Bộ công cụ (0:55–1:33): danh sách theo lời nói
card("list", mmss(1, 14.6), 9.5, title="Film Studio 2.0 · Topview AI", items=["3D Builder", "Style & Camera movement", "Depth Extraction", "Video nháp giá rẻ"],
     times=[0.3, 0.9, 4.2, 7.0], caption=("làm phim", "kiểm soát tốt hơn"))
# ---- Chọn model (3:02–3:28)
card("compare", mmss(3, 14.5), 10.0, left=("Thế giới phức tạp", ["GPT-6 Astra", "Claude Fable 5", "Claude Opus 5"], "Giá cao"),
     right=("Thế giới đơn giản", ["Qwen 3.8 Flash"], "Rẻ hơn nhiều"), caption="chọn model", cap_emp="theo độ phức tạp")
# ---- Khoanh vùng: lập lịch bằng sketch_smart (xem phía dưới, sau khi đã có zoom/thẻ)
# ---- Upscale (10:48–11:17)
card("flow", 649.4, 8.0, nodes=[("Video nháp 480p", "play"), ("Upscale", "bolt"), ("1080p · 2K · 4K", "star")], caption="tạo nháp rẻ rồi", cap_emp="nâng chất lượng")
card("stat", mmss(11, 9.0), 8.0, kicker="SO VỚI TẠO TRỰC TIẾP 720P / 1080P", number="1/3", unit="hoặc 1/2", caption="chi phí", icon_kind="coin", count=False)
# ---- 200 skill
card("stat", mmss(12, 47.5), 6.5, kicker="CORE SKILL CHO LÀM PHIM", number=200, unit="+ skill", caption="dành riêng cho làm phim", icon_kind="gear")
cta(mmss(15, 5.0), 8.0, "Link ở phần mô tả")

# ---- Like & Subscribe (video của người dùng: 1/3, 2/3 và lời kêu gọi cuối)
likesub(308.0); likesub(630.0); likesub(915.5)

# ---- ZOOM vào thao tác đang hướng dẫn (typing = gõ chữ/ô nhập: 1.4; còn lại 1.25 — vừa phải, không quá to)
# Lưu ý: KHÔNG zoom trong đoạn B-roll/demo/minh họa có sẵn của người dùng (protected.json, gồm 0:23).
zoom(102.2, 5.0)                      # bấm 3D Builder (nút được dò bằng OCR)
zoom(129.2, 5.0)                      # Open 3D Builder
zoom(150.9, 4.8)                      # tải hình lên
zoom(168.8, 8.0, 1.4, typing=True)    # ô prompt tự viết / viết thêm
zoom(207.0, 5.5)                      # bấm tạo
zoom(304.5, 8.0, include=[(965, 14, 1057, 40)])  # snapshot -> Export
zoom(326.0, 9.5, 1.4, typing=True)    # gõ "tham chiếu mô hình 3D này"
zoom(379.3, 12.5, 1.4, typing=True)   # Click to Edit + gõ "mặc bộ vest màu đỏ" / 3 chú hề
zoom(453.3, 7.5, 1.4, typing=True)    # gõ prompt tạo video
zoom(530.0, 5.5, 1.3, include=[(786, 611, 868, 638)])                      # bật Draft 480p
zoom(562.0, 8.5, 1.4, include=[(1100, 968, 1245, 1006)])                   # chi phí "45 Generate" (thay thẻ số liệu)
zoom(573.2, 8.5, 1.4, include=[(786, 611, 868, 638), (1105, 968, 1245, 1006)])  # Draft bật -> chi phí giảm
zoom(696.0, 10.0, 1.3)                # bôi vùng + nhập yêu cầu ở Clip Edit
zoom(840.0, 8.0, 1.35, include=[(100, 95, 1000, 165)])       # banner 365 ngày / 30 ngày (con trỏ luôn trong khung)
zoom(892.5, 8.5, 1.35)     # giá gói Ultra sau khi cuộn trang (thay thẻ số liệu); tâm theo vùng con trỏ

# ---- SKETCH (khoanh vùng): chỉ vẽ khi (1) mục hiển thị ĐẦY ĐỦ & ỔN ĐỊNH, (2) không đang zoom vào/ra, (3) không đè animation toàn màn hình.
# render_tv vẽ sketch trên khung gốc TRƯỚC zoom nên luôn bám đúng vị trí nút kể cả khi đang zoom.
def sketch_smart(box, desired_from, desired_to, label, dur=3.0, min_dur=2.0):
    runs = stable_ranges(box, desired_from, desired_to)
    if not runs: print(f"⚠ sketch '{label}': không thấy mục hiển thị đủ & ổn định trong {desired_from}-{desired_to}s -> bỏ"); return
    zooms = [e for e in E if e["kind"] == "zoom"]; cards = [e for e in E if e["kind"] == "card"]
    def fit(s0, e0):
        for z in zooms:
            if s0 < z["t0"] + z["dur"] and e0 > z["t0"] - 0.5:
                if s0 < z["t0"] - 0.5: e0 = min(e0, z["t0"] - 0.5)          # kết thúc trước khi zoom bắt đầu
                else: s0 = max(s0, z["t0"] + 1.4); e0 = min(e0, z["t0"] + z["dur"] - 1.2)
        for c in cards:
            if s0 < c["t0"] + c["dur"] + 0.2 and e0 > c["t0"] - 0.25:
                if s0 < c["t0"]: e0 = min(e0, c["t0"] - 0.3)
                else: s0 = c["t0"] + c["dur"] + 0.3
        return s0, e0
    best = None
    for (r0, r1) in runs:
        base = max(desired_from, r0 + 0.4)
        opts = [fit(base, min(r1 - 0.15, base + dur))]
        for z in zooms:                                                           # phương án: bắt đầu sau khi zoom vào xong
            if base < z["t0"] + 1.4 and r1 > z["t0"] + 2.0:
                b2 = max(base, z["t0"] + 1.4); opts.append(fit(b2, min(r1 - 0.15, b2 + dur)))
        for (s0, e0) in opts:
            if best is None or (e0 - s0 >= min_dur and (best[1] - best[0] < min_dur)): best = (s0, e0, r0, r1)
            elif e0 - s0 >= min_dur and best[1] - best[0] >= min_dur and s0 < best[0] - 1e-6 and False: best = (s0, e0, r0, r1)
        if best and best[1] - best[0] >= min_dur: break                            # lấy khoảng khả dụng ĐẦU TIÊN đủ dài
    s0, e0, r0, r1 = best
    if e0 - s0 < min_dur: print(f"⚠ sketch '{label}': khoảng khả dụng quá ngắn ({s0:.1f}-{e0:.1f}s; ổn định {runs}) -> bỏ"); return
    print(f"sketch {label}: hiển thị ổn định {r0:.1f}-{r1:.1f}s -> vẽ {s0:.1f}-{e0:.1f}s"); sketch(round(s0, 2), round(e0 - s0, 2), box, label)

sketch_smart((687, 165, 785, 190), 373.5, 380.0, "Click to Edit", 3.6)
sketch_smart((786, 611, 868, 638), 530.0, 540.0, "Bản nháp 480p", 3.0)
sketch_smart((730, 184, 820, 212), 644.0, 649.0, "Upscale", 2.6, 1.8)
sketch_smart((591, 183, 691, 212), 688.6, 697.2, "Clip Edit", 3.4)
sketch_smart((838, 183, 994, 213), 729.8, 733.9, "Depth Extraction", 3.0, 1.6)

# ---- Zoom tự động bổ sung từ click (thưa, tránh chồng với mọi sự kiện khác)
PROT = [(a, b) for a, b, *_ in json.load(open(os.path.join(BASE, "..", "protected.json"), encoding="utf-8"))]
def busy_now():
    b = [(e["t0"] - 1.0, e["t0"] + e["dur"] + 1.0) for e in E if e["kind"] in ("card", "sketch")]
    b += [(e["t0"] - 8.0, e["t0"] + e["dur"] + 8.0) for e in E if e["kind"] == "zoom"]
    b += [(a - 1.5, bb + 1.5) for a, bb in PROT]
    return b
clicks = sorted({round(c[0], 1): c for c in json.load(open(os.path.join(WK, "clicks.json")))}.values())
auto = 0
for c in clicks:
    t0 = c[0] - 0.5
    if auto >= 4 or t0 < 2 or c[0] > 905: continue
    if any(a <= t0 + 4.8 and t0 <= bb for a, bb in busy_now()): continue
    if not (80 < c[1] < 1840 and 60 < c[2] < 1030): continue
    zoom(t0, 4.8, 1.25); auto += 1
print(auto, "zoom tự động;", sum(1 for e in E if e["kind"] == "zoom"), "zoom tổng,", round(sum(e["dur"] for e in E if e["kind"] == "zoom")), "s")

# ---- Chuyển cảnh đơn giản (dissolve + đẩy nhẹ) tại các điểm đổi cảnh/chủ đề thật (lấy từ dò cảnh), thưa
for t in (70.13, 100.77, 150.37, 218.1, 316.53, 340.17, 806.9, 813.87):
    if not any(a <= t <= bb for a, bb in [(e["t0"], e["t0"] + e["dur"]) for e in E if e["kind"] in ("card", "sketch")]):
        E.append(dict(kind="trans", t0=t, dur=0.5))

E.sort(key=lambda e: e["t0"])
json.dump(E, open(os.path.join(WK, "events.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(E), "events")
