"""Sinh nền giấy trắng nhăn nhẹ (crumpled paper) → runtime/paper.jpg.
Mặt giấy = tổng nhiều nếp gấp ngắn (2 tầng to/nhỏ), chiếu sáng xiên theo độ dốc + sợi giấy mịn.
Chạy: python make_paper.py [rộng] [cao] [seed] [độ nhăn]"""
import sys
from pathlib import Path

import cv2
import numpy as np

W = int(sys.argv[1]) if len(sys.argv) > 1 else 1440
H = int(sys.argv[2]) if len(sys.argv) > 2 else 2560
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 7
STR = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
rng = np.random.default_rng(SEED)
L = np.array([-0.5, -0.7, 0.9]); L /= np.linalg.norm(L)


def folds(n, amp, soft, s=4):
    """mặt giấy = tổng các nếp gấp (|khoảng cách tới đường gấp|, mềm ở chân nếp) → cao độ"""
    w, h = W // s, H // s
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    hf = np.zeros((h, w), np.float32)
    for _ in range(n):
        cx, cy = rng.uniform(-0.1, 1.1) * w, rng.uniform(-0.1, 1.1) * h
        a = rng.uniform(0, np.pi)
        d = (xx - cx) * np.cos(a) + (yy - cy) * np.sin(a)
        # nếp chỉ dài một đoạn: tắt dần theo phương dọc nếp
        along = -(xx - cx) * np.sin(a) + (yy - cy) * np.cos(a)
        ln = rng.uniform(0.25, 0.9) * max(w, h)
        win = np.exp(-(along / ln) ** 2)
        hf += rng.uniform(0.4, 1.0) * amp * rng.choice([-1, 1]) * np.sqrt(d * d + soft ** 2) * win
    return cv2.resize(hf, (W, H), interpolation=cv2.INTER_CUBIC)


hf = folds(40, 1.0, 1.5) + folds(110, 0.4, 0.7)
hf = cv2.GaussianBlur(hf, (0, 0), 1.3)
gx = cv2.Sobel(hf, cv2.CV_32F, 1, 0, ksize=3)
gy = cv2.Sobel(hf, cv2.CV_32F, 0, 1, ksize=3)
shade = -(gx * L[0] + gy * L[1])
shade = shade - cv2.GaussianBlur(shade, (0, 0), 260)  # bỏ dốc lớn, giữ nếp
shade = np.tanh(shade / (2.2 * np.std(shade))) * 0.06
lo = cv2.resize(rng.normal(0, 1, (H // 160 + 2, W // 160 + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
shade += lo * 0.006

fib = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7) * 0.010
yv, xv = np.mgrid[0:H, 0:W].astype(np.float32)
vig = 1 - 0.09 * (((xv / W - 0.5) * 1.6) ** 2 + ((yv / H - 0.48) * 1.2) ** 2)
v = np.clip((0.915 + shade * STR + fib) * vig, 0, 1)
img = np.dstack([v * 0.985, v * 0.99, v]) * 255  # BGR, trắng xám trung tính như mẫu
out = Path(__file__).resolve().parent.parent / "runtime" / "paper.jpg"
cv2.imwrite(str(out), img.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
print(out, f"std={float(np.std(v)):.3f}")
