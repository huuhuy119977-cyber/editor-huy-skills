"""OCR+QR scan of the exported base video every STEP s -> work/ocr.json {"<t>": {"items":[[x0,y0,x1,y1,text,conf]], "qr":[[x0,y0,x1,y1]]}}. 1 process."""
import json, os, subprocess, sys, numpy as np, cv2
from rapidocr_onnxruntime import RapidOCR
BASE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(BASE, "..", "work")
V = r"D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\topview-ai-film-studio-2-huong-dan-0.mp4"; STEP = 4
OUT = os.path.join(W, "ocr.json"); done = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
ocr = RapidOCR(); qrd = cv2.QRCodeDetector(); n = 0
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", V]))
t = 1.0
while t < dur:
    if f"{t:.1f}" not in done:
        p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", V, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        img = cv2.imdecode(np.frombuffer(p.stdout, np.uint8), cv2.IMREAD_COLOR) if p.stdout else None
        if img is not None:
            r, _ = ocr(img); items = []
            for box, text, conf in (r or []):
                xs = [q[0] for q in box]; ys = [q[1] for q in box]
                items.append([int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys)), text, round(float(conf), 2)])
            qr = []
            try:
                ok, pts = qrd.detect(img)
                if ok and pts is not None:
                    pts = pts.reshape(-1, 2); qr.append([int(pts[:, 0].min()), int(pts[:, 1].min()), int(pts[:, 0].max()), int(pts[:, 1].max())])
            except Exception: pass
            done[f"{t:.1f}"] = {"items": items, "qr": qr}
        n += 1
        if n % 10 == 0:
            json.dump(done, open(OUT, "w", encoding="utf-8"), ensure_ascii=False); print(f"{t:.0f}/{dur:.0f}", flush=True)
    t += STEP
json.dump(done, open(OUT, "w", encoding="utf-8"), ensure_ascii=False); print("DONE", len(done), flush=True)
