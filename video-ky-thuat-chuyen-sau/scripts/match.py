#!/usr/bin/env python
"""Gợi ý nối cảnh theo HÀNH ĐỘNG (match on action): so hướng và tốc độ chuyển động cuối cảnh A với đầu cảnh B (luồng quang học).
  match.py action video scenes.json [--top 6]
Điểm cao = chuyển động tiếp nối cùng hướng/tốc độ (tay vung, quay đầu, đi vào khung...) -> cắt ở đó mượt nhất. Chỉ là gợi ý để người dùng duyệt bằng mắt.
"""
import argparse, json, sys
import cv2, numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def flow_at(cap, fps, t):
    i = max(1, int(t * fps)); cap.set(cv2.CAP_PROP_POS_FRAMES, i - 1); ok1, f1 = cap.read(); ok2, f2 = cap.read()
    if not (ok1 and ok2): return None
    g1, g2 = [cv2.cvtColor(cv2.resize(f, (160, int(160 * f.shape[0] / f.shape[1]))), cv2.COLOR_BGR2GRAY) for f in (f1, f2)]
    fl = cv2.calcOpticalFlowFarneback(g1, g2, None, 0.5, 3, 15, 3, 5, 1.2, 0); m = fl.reshape(-1, 2).mean(axis=0); mag = float(np.linalg.norm(fl, axis=2).mean())
    return m, mag

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["action"]); ap.add_argument("video"); ap.add_argument("scenes"); ap.add_argument("--top", type=int, default=6); a = ap.parse_args()
    raw = json.load(open(a.scenes, encoding="utf-8-sig")); sc = [dict(s, id=s.get("id", s.get("scene"))) for s in (raw["scenes"] if isinstance(raw, dict) else raw)]; cap = cv2.VideoCapture(a.video); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    end = {s["id"]: flow_at(cap, fps, s["end"] - 0.15) for s in sc}; start = {s["id"]: flow_at(cap, fps, s["start"] + 0.15) for s in sc}; pairs = []
    for x in sc:
        for y in sc:
            if x["id"] == y["id"] or end[x["id"]] is None or start[y["id"]] is None: continue
            (v1, m1), (v2, m2) = end[x["id"]], start[y["id"]]
            if m1 < 0.15 or m2 < 0.15: continue  # cả hai phải có chuyển động đủ rõ
            cos = float(np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-9)); spd = 1 - min(1, abs(m1 - m2) / max(m1, m2))
            pairs.append((0.65 * (cos + 1) / 2 + 0.35 * spd, x["id"], y["id"], round(cos, 2), round(spd, 2), round(m1, 2), round(m2, 2)))
    pairs.sort(reverse=True)
    if not pairs: print("Không có cặp cảnh nào có chuyển động đủ rõ ở mép cắt (người nói đứng yên). Match on action cần cảnh có hành động."); return
    print("Gợi ý cắt theo hành động (cuối cảnh A -> đầu cảnh B): điểm cao = cùng hướng + cùng tốc độ")
    for s, x, y, cos, spd, m1, m2 in pairs[:a.top]: print(f"  cảnh {x} -> {y}: {s:.2f} (hướng {cos}, tốc độ {spd}; mạnh {m1}/{m2})")
    print("Chỉ là gợi ý: người dùng duyệt bằng mắt; quay/ra khỏi khung theo hướng nào cần xem thật.")

if __name__ == "__main__":
    main()
