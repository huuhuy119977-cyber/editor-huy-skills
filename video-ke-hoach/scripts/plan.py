#!/usr/bin/env python
"""Kế hoạch dựng: phân tích cảnh, shot list, storyboard, EDL/timecode, kiểm footage, phân tích video tham khảo.
  plan.py breakdown <scenes.json> --out DIR        -> shotlist.md/.csv, storyboard.html, markers.csv, timeline.edl
  plan.py footage   <thư_mục_footage> [--out r.json]   chấm chất lượng (nét, sáng, độ phân giải, mặt) + kiểm giấy phép
  plan.py reference <video> [--out r.json]         phong cách video mẫu: nhịp cắt, độ dài shot, bảng màu, âm lượng, khung hình
"""
import argparse, base64, csv, json, os, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import cv2, numpy as np

IMG = {".jpg", ".jpeg", ".png", ".webp"}; VID = {".mp4", ".mov", ".mkv", ".webm"}

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def tc(t, fps=30):
    f = int(round(t * fps)); return f"{f // (fps * 3600):02d}:{f // (fps * 60) % 60:02d}:{f // fps % 60:02d}:{f % fps:02d}"

# ---------- breakdown ----------
def classify(s, i, n):
    text = s["text"].lower(); wps = len(text.split()) / max(s["duration"], 0.1)
    role = "HOOK" if i == 0 else "CHỐT/CTA" if i == n - 1 else "NỘI DUNG"
    notes, shot, broll = [], "Cận mặt, nhìn thẳng", ""
    if re.search(r"\d", text): shot = "Cận mặt + số liệu to"; notes.append("có con số: nhấn bằng chữ lớn")
    if "?" in s["text"] or re.search(r"\b(tại sao|vì sao|làm sao|bao nhiêu)\b", text): shot = "Cận mặt + zoom nhẹ"; notes.append("câu hỏi: zoom vào")
    if re.search(r"\b(ví dụ|như là|chẳng hạn|giống như)\b", text): broll = "cần B-roll minh hoạ ví dụ"
    if re.search(r"\b(phần mềm|app|ứng dụng|công cụ|màn hình|website)\b", text): broll = "cần cảnh màn hình/sản phẩm"
    if wps > 3.8: notes.append("nói nhanh: dễ mệt, cân nhắc giãn bằng B-roll")
    if wps < 1.6: notes.append("nói chậm/ngắt nhiều: có thể cắt gọn")
    if s["duration"] > 9: notes.append("cảnh dài >9s: cần ≥1 điểm nhấn (zoom/chữ/B-roll)")
    return role, shot, broll, "; ".join(notes), round(wps, 1)

def cmd_breakdown(scenes_json, out):
    d = json.load(open(scenes_json, encoding="utf-8-sig")); sc = d["scenes"]; fps = round(d["info"].get("fps", 30)); os.makedirs(out, exist_ok=True)
    rows = []
    for i, s in enumerate(sc):
        role, shot, broll, notes, wps = classify(s, i, len(sc))
        rows.append({"scene": s["id"], "in": tc(s["start"], fps), "out": tc(s["end"], fps), "dur": s["duration"], "role": role, "text": s["text"],
                     "keywords": ", ".join(s.get("keywords", [])[:4]), "shot": shot, "broll": broll, "on_screen": " ".join(s.get("keywords", [])[:3]).upper(),
                     "wps": wps, "notes": notes, "thumb": s.get("thumb", "")})
    cols = ["scene", "in", "out", "dur", "role", "text", "keywords", "shot", "broll", "on_screen", "wps", "notes"]
    with open(os.path.join(out, "shotlist.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    with open(os.path.join(out, "shotlist.md"), "w", encoding="utf-8") as f:
        f.write(f"# Shot list ({len(rows)} cảnh, {d['info']['duration']:.1f}s, {d['info']['orientation']})\n\n| # | Vào–Ra | Vai trò | Nội dung | Shot | B-roll | Chữ nhấn (gợi ý) | Ghi chú |\n|---|---|---|---|---|---|---|---|\n")
        for r in rows:
            f.write(f"| {r['scene']} | {r['in']}–{r['out']} | {r['role']} | {r['text'][:70]} | {r['shot']} | {r['broll'] or '—'} | {r['on_screen'] or '—'} | {r['notes'] or '—'} |\n")
    with open(os.path.join(out, "markers.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["Name", "Start", "Description"]); [w.writerow([f"S{r['scene']:02d} {r['role']}", r["in"], r["text"][:80]]) for r in rows]
    with open(os.path.join(out, "timeline.edl"), "w", encoding="utf-8") as f:  # CMX3600: mỗi cảnh một sự kiện (mở được trong Premiere/DaVinci)
        f.write("TITLE: SCENES\nFCM: NON-DROP FRAME\n\n")
        for r in rows: f.write(f"{r['scene']:03d}  AX       V     C        {r['in']} {r['out']} {r['in']} {r['out']}\n* FROM CLIP NAME: {os.path.basename(d.get('source', 'source'))}\n* COMMENT: {r['role']} {r['text'][:50]}\n\n")
    cards = ""
    for r in rows:
        img = ""
        if r["thumb"] and os.path.exists(r["thumb"]): img = "<img src='data:image/jpeg;base64," + base64.b64encode(open(r["thumb"], "rb").read()).decode() + "'>"
        cards += (f"<div class=c>{img}<b>#{r['scene']} · {r['role']} · {r['in']}–{r['out']} ({r['dur']}s)</b><p>{r['text'][:110]}</p>"
                  f"<small>Shot: {r['shot']}<br>Chữ: {r['on_screen'] or '—'}<br>B-roll: {r['broll'] or '—'}<br>{r['notes']}</small></div>")
    open(os.path.join(out, "storyboard.html"), "w", encoding="utf-8").write(
        "<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><title>Storyboard</title><style>body{font:14px system-ui;margin:16px;background:#111;color:#eee}"
        ".g{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}.c{background:#1c1c1c;border-radius:8px;padding:8px}img{width:100%;border-radius:6px}"
        "p{margin:6px 0}small{color:#aaa}</style><h2>Storyboard</h2><div class=g>" + cards + "</div>")
    print(f"{len(rows)} cảnh -> {out}\\ (shotlist.md/.csv, storyboard.html, markers.csv, timeline.edl)")

# ---------- kiểm footage ----------
def img_stats(fr):
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(g, cv2.CV_64F).var()), float(g.mean())

def check_file(p, cas):
    ext = os.path.splitext(p)[1].lower(); r = {"file": os.path.basename(p), "flags": []}
    frames = []
    if ext in IMG:
        fr = cv2.imread(p)
        if fr is None: r["flags"].append("không đọc được"); return r
        frames = [fr]; r["res"] = f"{fr.shape[1]}x{fr.shape[0]}"
    else:
        cap = cv2.VideoCapture(p); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); fps = cap.get(cv2.CAP_PROP_FPS) or 30
        r["res"] = f"{int(cap.get(3))}x{int(cap.get(4))}"; r["dur"] = round(n / fps, 1); r["fps"] = round(fps)
        for k in range(5):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * (k + 0.5) / 5)); ok, fr = cap.read()
            if ok: frames.append(fr)
        cap.release()
        if fps < 24: r["flags"].append(f"fps thấp ({fps:.0f})")
    if not frames: r["flags"].append("không lấy được khung"); return r
    sh, br, faces = [], [], []
    for fr in frames:
        s, b = img_stats(cv2.resize(fr, (640, int(640 * fr.shape[0] / fr.shape[1])))); sh.append(s); br.append(b)
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY); faces.append(len(cas.detectMultiScale(g, 1.1, 5, minSize=(g.shape[1] // 12,) * 2)))
    r["sharp"] = round(float(np.median(sh))); r["luma"] = round(float(np.mean(br))); r["faces"] = int(np.median(faces))
    w, h = [int(x) for x in r["res"].split("x")]
    if min(w, h) < 720: r["flags"].append("độ phân giải thấp (<720p)")
    if r["sharp"] < 60: r["flags"].append("mờ/nhoè (độ nét thấp)")
    if r["luma"] < 55: r["flags"].append("thiếu sáng")
    if r["luma"] > 200: r["flags"].append("cháy sáng")
    side = p + ".json"
    if os.path.exists(side):
        try: m = json.load(open(side, encoding="utf-8-sig")); r["license"] = m.get("license", "?"); r["source"] = m.get("source", "?")
        except Exception: r["flags"].append("file giấy phép hỏng")
    else:
        r["license"] = None; r["flags"].append("CHƯA RÕ giấy phép/nguồn (không có .json đi kèm): chỉ dùng nếu là của người dùng")
    r["score"] = max(0, 100 - 20 * len(r["flags"]))
    return r

def cmd_footage(folder, out):
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml"); res = []
    for root, _, fs in os.walk(folder):
        for fn in sorted(fs):
            if os.path.splitext(fn)[1].lower() in IMG | VID: res.append(check_file(os.path.join(root, fn), cas))
    res.sort(key=lambda r: -r.get("score", 0))
    print(f"{'điểm':>4}  {'file':32} {'khung':>10} {'nét':>5} {'sáng':>5} mặt  cờ")
    for r in res: print(f"{r.get('score', 0):4d}  {r['file'][:32]:32} {r.get('res', ''):>10} {r.get('sharp', ''):>5} {r.get('luma', ''):>5} {r.get('faces', ''):>3}  {'; '.join(r['flags']) or 'OK'}")
    if out: json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Dùng: file điểm cao, đúng nội dung. Footage còn thiếu (so với shotlist 'B-roll') -> video-footage-tu-tim.")

# ---------- video tham khảo ----------
def cmd_reference(video, out):
    j = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", video]).stdout)
    vs = next(s for s in j["streams"] if s["codec_type"] == "video"); dur = float(j["format"]["duration"])
    cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", run(["ffmpeg", "-hide_banner", "-i", video, "-vf", "select='gt(scene,0.3)',showinfo", "-an", "-f", "null", "-"]).stderr)]
    edges = [0] + cuts + [dur]; shots = [b - a for a, b in zip(edges, edges[1:]) if b - a > 0.2]
    cap = cv2.VideoCapture(video); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); px = []
    for k in range(12):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * (k + 0.5) / 12)); ok, fr = cap.read()
        if ok: px.append(cv2.resize(fr, (64, 64)).reshape(-1, 3))
    cap.release()
    data = np.float32(np.vstack(px)); _, lab, cen = cv2.kmeans(data, 4, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0), 3, cv2.KMEANS_PP_CENTERS)
    cnt = np.bincount(lab.flatten(), minlength=4); pal = ["#%02x%02x%02x" % (int(c[2]), int(c[1]), int(c[0])) for c in cen[np.argsort(-cnt)]]
    ls = run(["ffmpeg", "-hide_banner", "-i", video, "-vn", "-af", "loudnorm=I=-14:print_format=json", "-f", "null", "-"]).stderr
    m = re.search(r"\"input_i\" : \"(-?[\d.]+)\"", ls); lufs = float(m.group(1)) if m else None
    avg = float(np.mean(shots)) if shots else dur; cpm = len(cuts) / dur * 60
    tempo = "rất nhanh" if avg < 1.8 else "nhanh" if avg < 3 else "vừa" if avg < 6 else "chậm"
    style = "nhanh" if avg < 3 else "doi-thuong" if avg < 6 else "sang"
    rep = {"duration": round(dur, 1), "res": f"{vs['width']}x{vs['height']}", "ratio": "9:16" if vs["height"] > vs["width"] else "16:9",
           "cuts": len(cuts), "cuts_per_min": round(cpm, 1), "avg_shot_s": round(avg, 2), "tempo": tempo, "palette": pal, "lufs": lufs, "suggest_style": style}
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    print(f"→ Nhịp {tempo} (trung bình {avg:.1f}s/shot, {cpm:.0f} cắt/phút). Gợi ý chạy bộ với --style {style}; màu chủ đạo {', '.join(pal[:3])}.")
    print("Lưu ý: chỉ phân tích nhịp/màu/âm lượng/khung. Font, kiểu chữ, hiệu ứng cụ thể cần xem bằng mắt (trích khung rồi Read).")
    if out: json.dump(rep, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="c", required=True)
    p = sp.add_parser("breakdown"); p.add_argument("scenes"); p.add_argument("--out", required=True)
    p = sp.add_parser("footage"); p.add_argument("folder"); p.add_argument("--out")
    p = sp.add_parser("reference"); p.add_argument("video"); p.add_argument("--out")
    a = ap.parse_args()
    if a.c == "breakdown": cmd_breakdown(a.scenes, a.out)
    elif a.c == "footage": cmd_footage(a.folder, a.out)
    else: cmd_reference(a.video, a.out)

if __name__ == "__main__":
    main()
