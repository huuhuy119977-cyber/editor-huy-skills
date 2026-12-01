"""KIỂM TRA TOÀN BỘ VIDEO sau khi dựng (BẮT BUỘC mỗi lần render): tạo các bảng ảnh có nhãn thời gian để XEM bằng mắt.
usage: python qa_video.py final.mp4 outdir
  - timeline_*.jpg : 1 khung / 5s toàn video (5x4 ô / bảng)
  - events_*.jpg   : khung giữa mỗi sự kiện: phụ đề, zoom, thẻ minh họa, sketch, CTA, Like/Sub, chuyển cảnh
Rồi đối chiếu CHECKLIST (references/checklist-kiem-tra-video.md) từng mục trước khi báo hoàn thành."""
import json, os, subprocess, sys
import numpy as np, cv2
V, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
BASE = os.path.dirname(os.path.abspath(__file__)); WK = os.path.join(BASE, "..", "work")
def frame(t):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", V, "-frames:v", "1", "-vf", "scale=480:270", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(270, 480, 3).copy() if p.stdout else np.zeros((270, 480, 3), np.uint8)
def label(img, text):
    cv2.rectangle(img, (0, 0), (len(text) * 11 + 10, 24), (0, 0, 0), -1); cv2.putText(img, text, (5, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 1, cv2.LINE_AA); return img
def sheet(items, name, cols=4):
    rows = [np.hstack([label(f, l) for f, l in items[i:i + cols]] + [np.zeros((270, 480, 3), np.uint8)] * (cols - len(items[i:i + cols]))) for i in range(0, len(items), cols)]
    for k in range(0, len(rows), 4): cv2.imwrite(os.path.join(OUT, f"{name}_{k // 4 + 1:02d}.jpg"), np.vstack(rows[k:k + 4]), [cv2.IMWRITE_JPEG_QUALITY, 88])
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", V]))
sheet([(frame(t), f"{int(t//60)}:{t%60:04.1f}") for t in np.arange(1, dur - 0.5, 5.0)], "timeline")
EV = json.load(open(os.path.join(WK, "events.json"), encoding="utf-8")); SUBS = json.load(open(os.path.join(WK, "subs.json"), encoding="utf-8"))
its = []
for s in SUBS: t = (s["s"] + s["e"]) / 2; its.append((frame(t), f"SUB {int(t//60)}:{t%60:04.1f}"))
sheet(its, "events_subs")
its = []
for e in EV:
    if e["kind"] in ("zoom", "card", "sketch", "cta", "likesub", "trans"):
        t = e["t0"] + (e["dur"] * 0.5 if e["kind"] != "trans" else 0.25); its.append((frame(t), f"{e['kind'].upper()} {int(t//60)}:{t%60:04.1f}"))
sheet(its, "events_other")
print("xong:", OUT)
