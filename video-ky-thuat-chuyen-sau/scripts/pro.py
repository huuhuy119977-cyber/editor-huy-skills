#!/usr/bin/env python
"""Kỹ thuật chuyên sâu: bám vật thể (tracking), multi-camera, beat sync, chữ động theo nhịp nói, gợi ý match cut.
  pro.py track    in out --bbox x,y,w,h --t0 2 --t1 8 (--text "..."|--emoji 🔥|--arrow down) [--dx 0 --dy -80]   gắn đồ hoạ bám theo vật thể
  pro.py sync     camA camB                              độ lệch thời gian B so với A (đồng bộ bằng âm thanh)
  pro.py multicam camA camB out [--offset s] [--min-shot 2.5] [--audio a|b|mix]   tự chuyển góc máy theo người đang nói
  pro.py beats    <audio|video> [--out beats.json]        nhịp nhạc (BPM + mốc beat)
  pro.py snap     plan_fx.json beats.json out.json [--tol 0.3]   dời mốc zoom/chuyển cảnh vào đúng beat
  pro.py kinetic  words.json out_items.json [--group 3] [--style bold]   chữ động theo từng cụm lời nói (items cho video-minh-hoa-bo-cuc)
  pro.py matchcut video scenes.json [--top 6]             gợi ý cặp cảnh nối "match cut" (hình/bố cục giống nhau)
Làm việc trên ổ D (TMP/TEMP trỏ D). Cần ffmpeg, OpenCV, numpy, Pillow.
"""
import argparse, json, os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import cv2, numpy as np
SK = os.environ.get("SKILLS_AI") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def run(cmd, **k):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **k)

def pcm(path, sr=8000, secs=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(sr)] + (["-t", str(secs)] if secs else []) + ["-f", "s16le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, dtype=np.int16).astype(np.float32) / 32768.0

def probe(v):
    j = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration", "-of", "json", v]).stdout)
    s = j["streams"][0]; n, d = s["r_frame_rate"].split("/"); return s["width"], s["height"], float(n) / float(d), float(j["format"]["duration"])

# ---------- tracking ----------
def cmd_track(src, out, bbox, t0, t1, text, emoji, arrow, dx, dy):
    sys.path.insert(0, os.path.join(SK, "video-minh-hoa-bo-cuc", "scripts")); import overlay as ov
    W, H, fps, dur = probe(src); x, y, w, h = [int(float(v)) for v in bbox.split(",")]
    item = {"type": "text", "text": text} if text else {"type": "icon", "emoji": emoji} if emoji else {"type": "arrow", "dir": arrow or "down"}
    item.update({"style": "pill"})
    pil = {"text": ov.render_text, "icon": ov.render_icon, "arrow": ov.render_arrow}[item["type"]](item, W, H).convert("RGBA")
    ov_img = cv2.cvtColor(np.array(pil), cv2.COLOR_RGBA2BGRA)
    cap = cv2.VideoCapture(src); cap.set(cv2.CAP_PROP_POS_MSEC, t0 * 1000)
    ok, prev = cap.read()
    if not ok: sys.exit("Không đọc được khung tại t0")
    g0 = cv2.cvtColor(prev, cv2.COLOR_BGR2GRAY); mask = np.zeros_like(g0); mask[y:y + h, x:x + w] = 255
    pts = cv2.goodFeaturesToTrack(g0, 60, 0.01, 5, mask=mask)
    if pts is None: sys.exit("Không tìm thấy điểm bám trong khung bbox: chọn vùng có chi tiết/tương phản hơn")
    pos = np.array([x + w / 2.0, y + h / 2.0]); path = {}; gp = g0; nframe = int(t0 * fps)
    # quét từ t0 đến t1, lưu vị trí theo số khung
    while True:
        path[nframe] = pos.copy(); ok, fr = cap.read()
        if not ok or nframe / fps >= t1: break
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        new, st, _ = cv2.calcOpticalFlowPyrLK(gp, g, pts, None, winSize=(21, 21), maxLevel=3)
        good = st.flatten() == 1
        if good.sum() >= 5:
            d = np.median((new[good] - pts[good]).reshape(-1, 2), axis=0); pos = pos + d; pts = new[good].reshape(-1, 1, 2)
        if good.sum() < 15:  # bổ sung điểm quanh vị trí hiện tại
            m2 = np.zeros_like(g); cx, cy = int(pos[0]), int(pos[1]); m2[max(0, cy - h // 2):cy + h // 2, max(0, cx - w // 2):cx + w // 2] = 255
            extra = cv2.goodFeaturesToTrack(g, 60, 0.01, 5, mask=m2)
            if extra is not None: pts = extra
        gp = g; nframe += 1
    cap.release()
    ks = sorted(path); xs = np.array([path[k][0] for k in ks]); ys = np.array([path[k][1] for k in ks])
    k = np.ones(5) / 5; xs = np.convolve(np.pad(xs, 2, mode="edge"), k, mode="valid"); ys = np.convolve(np.pad(ys, 2, mode="edge"), k, mode="valid")  # làm mượt
    sm = {f: (xs[i], ys[i]) for i, f in enumerate(ks)}
    wt = os.environ.get("SKILLS_TMP", r"D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\_tmp"); os.makedirs(wt, exist_ok=True); tmpv = os.path.join(wt, "track_noaudio.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264",
                            "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p", tmpv], stdin=subprocess.PIPE)
    cap = cv2.VideoCapture(src); i = 0; oh, ow = ov_img.shape[:2]
    while True:
        ok, fr = cap.read()
        if not ok: break
        if i in sm:
            cx, cy = sm[i]; px, py = int(cx - ow / 2 + dx), int(cy - oh / 2 + dy)
            x0, y0, x1, y1 = max(px, 0), max(py, 0), min(px + ow, W), min(py + oh, H)
            if x1 > x0 and y1 > y0:
                crop = ov_img[y0 - py:y1 - py, x0 - px:x1 - px]; a = crop[:, :, 3:4].astype(np.float32) / 255
                fr[y0:y1, x0:x1] = (crop[:, :, :3] * a + fr[y0:y1, x0:x1] * (1 - a)).astype(np.uint8)
        enc.stdin.write(fr.tobytes()); i += 1
    cap.release(); enc.stdin.close(); enc.wait()
    r = run(["ffmpeg", "-v", "error", "-y", "-i", tmpv, "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "copy", "-c:a", "copy", out]); os.remove(tmpv)
    if r.returncode: sys.exit(r.stderr[-500:])
    print(f"Xong -> {out} (bám {len(sm)} khung từ {t0}s đến {t1}s). Vật thể che khuất/ra khỏi khung làm đồ hoạ trôi: xem lại bằng mắt.")

# ---------- multicam ----------
def xcorr_offset(a, b, sr=8000):
    n = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    A, B = np.fft.rfft(a - a.mean(), n), np.fft.rfft(b - b.mean(), n)
    c = np.fft.irfft(A * np.conj(B), n); k = int(np.argmax(c)); k = k - n if k > n // 2 else k
    return k / sr, float(c.max() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))

def cmd_sync(a, b):
    k, conf = xcorr_offset(pcm(a, secs=180), pcm(b, secs=180))
    off = -k  # quy ước: thời điểm t trên A ứng với t + off trên B  (off>0: B bắt đầu TRƯỚC A; off<0: B bắt đầu SAU A)
    print(f"Offset B(t) = A(t) {off:+.3f}s: B bắt đầu {'trước' if off > 0 else 'sau'} A {abs(off):.3f}s (độ tin cậy {conf:.2f})")
    if conf < 0.05: print("⚠ độ tin cậy thấp: hai clip có thể không chung nguồn âm thanh (cần tiếng/tiếng vỗ tay chung)")
    return off

def cmd_multicam(a, b, out, offset, min_shot, audio):
    if offset is None: offset = cmd_sync(a, b)
    Wa, Ha, fps, da = probe(a); Wb, Hb, fpsb, db = probe(b)
    # thời điểm t trên A tương ứng t + offset trên B?  off>0: B bắt đầu trước A => B(t) = A(t) + off
    sa, sb = pcm(a, secs=None), pcm(b, secs=None); sr = 8000; step = int(0.5 * sr); T0 = max(0, -offset); T1 = min(da, db - offset)
    ea = [float(np.sqrt(np.mean(sa[int(t * sr):int(t * sr) + step] ** 2)) + 1e-6) for t in np.arange(T0, T1, 0.5)]
    eb = [float(np.sqrt(np.mean(sb[int((t + offset) * sr):int((t + offset) * sr) + step] ** 2)) + 1e-6) for t in np.arange(T0, T1, 0.5)]
    cur, shots, start = "a", [], T0; last_switch = T0
    for i, (x, y) in enumerate(zip(ea, eb)):
        t = T0 + i * 0.5; want = "a" if x > y * 1.3 else "b" if y > x * 1.3 else cur
        if want != cur and t - last_switch >= min_shot: shots.append((start, t, cur)); cur, start, last_switch = want, t, t
    shots.append((start, T1, cur))
    fc = []
    for i, (s, e, c) in enumerate(shots):
        if c == "a": fc.append(f"[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS,scale={Wa}:{Ha}:force_original_aspect_ratio=increase,crop={Wa}:{Ha},fps={fps:.3f},setsar=1[v{i}]")
        else: fc.append(f"[1:v]trim={s + offset:.3f}:{e + offset:.3f},setpts=PTS-STARTPTS,scale={Wa}:{Ha}:force_original_aspect_ratio=increase,crop={Wa}:{Ha},fps={fps:.3f},setsar=1[v{i}]")
    fc.append("".join(f"[v{i}]" for i in range(len(shots))) + f"concat=n={len(shots)}:v=1:a=0[V]")
    ain = {"a": f"[0:a]atrim={T0:.3f}:{T1:.3f},asetpts=PTS-STARTPTS[A]", "b": f"[1:a]atrim={T0 + offset:.3f}:{T1 + offset:.3f},asetpts=PTS-STARTPTS[A]",
           "mix": f"[0:a]atrim={T0:.3f}:{T1:.3f},asetpts=PTS-STARTPTS[x];[1:a]atrim={T0 + offset:.3f}:{T1 + offset:.3f},asetpts=PTS-STARTPTS[y];[x][y]amix=inputs=2:normalize=0[A]"}[audio]
    fc.append(ain)
    wt = os.environ.get("SKILLS_TMP", r"D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\_tmp"); os.makedirs(wt, exist_ok=True); fs = os.path.join(wt, "multicam.filter.txt")
    open(fs, "w", encoding="utf-8").write(";".join(fc))
    r = run(["ffmpeg", "-v", "error", "-y", "-i", a, "-i", b, "-/filter_complex", fs, "-map", "[V]", "-map", "[A]", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", out]); os.remove(fs)
    if r.returncode: sys.exit(r.stderr[-800:])
    print(f"Xong -> {out}: {len(shots)} shot (mỗi shot ≥{min_shot}s), phủ {T1 - T0:.1f}s. Chọn góc theo người nói to hơn: xem lại các chỗ chuyển bằng mắt/tai.")

# ---------- beat sync ----------
def beat_times(path):
    sr = 22050; x = pcm(path, sr=sr, secs=240); hop, nfft = 512, 1024
    if len(x) < nfft * 4: return 0.0, []
    win = np.hanning(nfft); fr = np.lib.stride_tricks.sliding_window_view(x, nfft)[::hop]
    mag = np.abs(np.fft.rfft(fr * win, axis=1)); flux = np.maximum(0, np.diff(mag, axis=0)).sum(axis=1)
    flux = (flux - flux.mean()) / (flux.std() + 1e-9); fps = sr / hop
    ac = np.correlate(flux, flux, "full")[len(flux) - 1:]; lo, hi = int(fps * 60 / 180), int(fps * 60 / 60)
    lag = lo + int(np.argmax(ac[lo:hi])); bpm = 60 * fps / lag
    thr = flux.mean() + 0.8 * flux.std(); peaks = [i for i in range(1, len(flux) - 1) if flux[i] > thr and flux[i] >= flux[i - 1] and flux[i] > flux[i + 1]]
    beats, last = [], -1
    for p in peaks:
        if last < 0 or (p - last) / fps >= 0.6 * 60 / bpm: beats.append(round((p + 1) / fps, 3)); last = p
    return round(bpm, 1), beats

def cmd_beats(path, out):
    bpm, beats = beat_times(path)
    print(f"BPM ước lượng: {bpm} · {len(beats)} beat, đầu tiên: {beats[:8]}")
    if bpm == 0 or len(beats) < 4: print("⚠ ít beat: nhạc không rõ nhịp hoặc chỉ có giọng nói")
    if out: json.dump({"bpm": bpm, "beats": beats}, open(out, "w"), indent=1)

def cmd_snap(plan, beats_json, out, tol):
    p = json.load(open(plan, encoding="utf-8-sig")); bt = np.array(json.load(open(beats_json))["beats"]); moved = 0
    def snap(t):
        nonlocal moved
        if len(bt) == 0: return t
        j = int(np.argmin(np.abs(bt - t)))
        if abs(bt[j] - t) <= tol: moved += 1; return float(bt[j])
        return t
    for z in p.get("zooms", []): z["t0"], z["t1"] = round(snap(z["t0"]), 3), round(snap(z["t1"]), 3)
    for t in p.get("transitions", []): t["at"] = round(snap(t["at"]), 3)
    for c in p.get("cuts", []): c["at"] = round(snap(c["at"]), 3)
    json.dump(p, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(f"Dời {moved} mốc vào beat (dung sai {tol}s) -> {out}")

# ---------- chữ động ----------
def cmd_kinetic(words_json, out, group, style):
    ws = json.load(open(words_json, encoding="utf-8-sig")); items, cur = [], []
    for w in ws:
        if cur and (len(cur) >= group or w["start"] - cur[-1]["end"] > 0.5 or cur[-1]["text"][-1:] in ".?!,"): items.append(cur); cur = []
        cur.append(w)
    if cur: items.append(cur)
    res = [{"type": "text", "text": " ".join(x["text"] for x in g).upper(), "t0": round(g[0]["start"], 2), "t1": round(g[-1]["end"] + 0.15, 2), "style": style, "slot": "lower"} for g in items]
    json.dump({"items": res}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(res)} cụm chữ -> {out}. Chạy: video-minh-hoa-bo-cuc overlay.py render ... (mỗi cụm là 1 đầu vào ffmpeg: video >60s nên chia đoạn, hoặc dùng edit-video-sub-va-hieu-ung cho sub cả video)")

# ---------- match cut ----------
def cmd_matchcut(video, scenes_json, top):
    sc = json.load(open(scenes_json, encoding="utf-8-sig"))["scenes"]; cap = cv2.VideoCapture(video); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    def grab(t):
        cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, int(t * fps))); ok, f = cap.read()
        return cv2.resize(f, (96, 96)) if ok else None
    first = {s["id"]: grab(s["start"] + 0.1) for s in sc}; last = {s["id"]: grab(s["end"] - 0.1) for s in sc}; cap.release(); pairs = []
    for a in sc:
        for b in sc:
            if a["id"] == b["id"] or last[a["id"]] is None or first[b["id"]] is None: continue
            A, B = last[a["id"]], first[b["id"]]
            ha = cv2.calcHist([cv2.cvtColor(A, cv2.COLOR_BGR2HSV)], [0, 1], None, [16, 16], [0, 180, 0, 256]); hb = cv2.calcHist([cv2.cvtColor(B, cv2.COLOR_BGR2HSV)], [0, 1], None, [16, 16], [0, 180, 0, 256])
            cv2.normalize(ha, ha); cv2.normalize(hb, hb); hs = cv2.compareHist(ha, hb, cv2.HISTCMP_CORREL)
            ea, eb = cv2.Canny(cv2.cvtColor(A, cv2.COLOR_BGR2GRAY), 60, 120).astype(np.float32), cv2.Canny(cv2.cvtColor(B, cv2.COLOR_BGR2GRAY), 60, 120).astype(np.float32)
            es = float((ea * eb).sum() / (np.linalg.norm(ea) * np.linalg.norm(eb) + 1e-9)); pairs.append((0.5 * hs + 0.5 * es, a["id"], b["id"], round(hs, 2), round(es, 2)))
    pairs.sort(reverse=True); print("Gợi ý cặp match cut (cuối cảnh A → đầu cảnh B): cao = giống màu + hình dạng")
    for s, a, b, hs, es in pairs[:top]: print(f"  cảnh {a} → cảnh {b}: điểm {s:.2f} (màu {hs}, đường nét {es})")
    print("Chỉ là gợi ý: match cut hay cần hành động/hình dạng/ý nghĩa tiếp nối. Người dùng duyệt bằng mắt; cảnh cùng một người nói thường điểm cao do cùng bối cảnh.")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="c", required=True)
    p = sp.add_parser("track"); p.add_argument("src"); p.add_argument("out"); p.add_argument("--bbox", required=True); p.add_argument("--t0", type=float, default=0); p.add_argument("--t1", type=float, default=9999)
    p.add_argument("--text"); p.add_argument("--emoji"); p.add_argument("--arrow"); p.add_argument("--dx", type=int, default=0); p.add_argument("--dy", type=int, default=0)
    p = sp.add_parser("sync"); p.add_argument("a"); p.add_argument("b")
    p = sp.add_parser("multicam"); p.add_argument("a"); p.add_argument("b"); p.add_argument("out"); p.add_argument("--offset", type=float); p.add_argument("--min-shot", type=float, default=2.5)
    p.add_argument("--audio", default="mix", choices=["a", "b", "mix"])
    p = sp.add_parser("beats"); p.add_argument("path"); p.add_argument("--out")
    p = sp.add_parser("snap"); p.add_argument("plan"); p.add_argument("beats"); p.add_argument("out"); p.add_argument("--tol", type=float, default=0.3)
    p = sp.add_parser("kinetic"); p.add_argument("words"); p.add_argument("out"); p.add_argument("--group", type=int, default=3); p.add_argument("--style", default="bold")
    p = sp.add_parser("matchcut"); p.add_argument("video"); p.add_argument("scenes"); p.add_argument("--top", type=int, default=6)
    a = ap.parse_args()
    if a.c == "track": cmd_track(a.src, a.out, a.bbox, a.t0, a.t1, a.text, a.emoji, a.arrow, a.dx, a.dy)
    elif a.c == "sync": cmd_sync(a.a, a.b)
    elif a.c == "multicam": cmd_multicam(a.a, a.b, a.out, a.offset, a.min_shot, a.audio)
    elif a.c == "beats": cmd_beats(a.path, a.out)
    elif a.c == "snap": cmd_snap(a.plan, a.beats, a.out, a.tol)
    elif a.c == "kinetic": cmd_kinetic(a.words, a.out, a.group, a.style)
    else: cmd_matchcut(a.video, a.scenes, a.top)

if __name__ == "__main__":
    main()
