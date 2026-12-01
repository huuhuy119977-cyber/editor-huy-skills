#!/usr/bin/env python
"""Kiểm tra typography/độ tương phản của chữ trước khi render.
  lint.py video items.json
Với mỗi mục chữ: đo độ tương phản giữa màu chữ và nền video tại vùng đặt chữ (tỉ lệ WCAG), cỡ chữ so với khung, số dòng/độ dài, vùng an toàn, thời lượng đủ đọc.
Cảnh báo -> tăng cỡ chữ, đổi style `pill` (nền tối), đổi màu hoặc vị trí. Không thay mắt người.
"""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, numpy as np
import overlay as ov

def lum(rgb):
    c = [x / 255.0 for x in rgb]; c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]; return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def contrast(a, b):
    la, lb = lum(a), lum(b); hi, lo = max(la, lb), min(la, lb); return (hi + 0.05) / (lo + 0.05)

def main():
    video, items_json = sys.argv[1], sys.argv[2]
    W, H, fps, items, imgs = ov.prepare(video, items_json, None); cap = cv2.VideoCapture(video); warn = 0
    for it, im in zip(items, imgs):
        if it["type"] not in ("text", "lower"): continue
        x, y = it["_xy"]; w, h = im.width, im.height; style = it.get("style", "pill"); mid = (it["t0"] + it["t1"]) / 2
        cap.set(cv2.CAP_PROP_POS_MSEC, mid * 1000); ok, fr = cap.read()
        if not ok: continue
        reg = fr[max(0, y):min(H, y + h), max(0, x):min(W, x + w)]
        bg = tuple(int(v) for v in reg.reshape(-1, 3).mean(axis=0)[::-1]) if reg.size else (128, 128, 128)
        col = ov.hex_rgb(it.get("color", "#FFD400")) if style != "pill" and it["type"] == "text" else (255, 255, 255)
        eff_bg = (0, 0, 0) if style == "pill" or it["type"] == "lower" else bg  # pill/lower có nền đen
        cr = contrast(col, eff_bg); msgs = []
        if cr < 3.0 and style not in ("pill",): msgs.append(f"tương phản thấp {cr:.1f}:1 (nền sáng/chữ sáng) → dùng style pill hoặc đổi màu")
        px = ov.render_text(it, W, H).height if it["type"] == "text" else 0
        text = it.get("text", ""); lines = text.count("\n") + 1
        if len(text) > 42 and it["type"] == "text": msgs.append(f"dài {len(text)} ký tự: rút ≤ 5 từ nhấn")
        dur = it["t1"] - it["t0"]; need = max(1.2, len(text.split()) * 0.33)
        if dur < need and it["type"] == "text": msgs.append(f"hiện {dur:.1f}s < ~{need:.1f}s đủ đọc")
        if im.width > W * 0.92: msgs.append("quá rộng so với khung (có thể cắt mép)")
        sz = it.get("size") or int(W * (0.075 if W < H else 0.045))
        if sz < W * 0.035: msgs.append(f"cỡ chữ nhỏ ({sz}px/{W}px) khó đọc trên điện thoại")
        print(f"{'⚠' if msgs else '✓'} {it['t0']:5.1f}-{it['t1']:5.1f}s [{style}] '{text[:28]}' tương phản {cr:.1f}:1 vị trí {it.get('_slot')}" + ("" if not msgs else "  → " + "; ".join(msgs)))
        warn += bool(msgs)
    print(f"\n{'Không có cảnh báo' if not warn else str(warn) + ' mục cần xem lại'} (kiểm bằng ảnh thật vẫn bắt buộc).")

if __name__ == "__main__":
    main()
