"""Kiểm tra: chữ/đồ họa của thẻ minh họa & phụ đề KHÔNG chồng lên ô cam (talking head) ở bất kỳ thời điểm nào của sự kiện."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import render_tv as R, tvlib as L
bad = 0
# (thẻ minh họa toàn màn hình đè lên cả talng head theo yêu cầu -> không kiểm chồng cam; chỉ kiểm phụ đề)
for sb in R.SUBS:
    for t in (sb["s"] + 0.5, (sb["s"] + sb["e"]) / 2, sb["e"] - 0.3):
        cx0, cy0, cx1, cy1 = R.cam_rect(t)
        free = (cx1 + 30, 1890) if cx1 < 960 else (30, cx0 - 30)
        for mode, y in (("bottom", 930), ("top", 140)):
            r = L.sub_layer(sb["text"], t, sb["s"], sb["e"], y=y, free=free, mode=mode)
            if not r: continue
            lay, x, yy = r; rgba = np.asarray(lay)
            txt = (rgba[..., 3] > 200) & (rgba[..., :3].max(2) > 120)    # chữ trắng/vàng
            ys, xs = np.where(txt)
            if len(xs) == 0: continue
            X0, X1, Y0, Y1 = xs.min() + x, xs.max() + x, ys.min() + yy, ys.max() + yy
            if X1 > cx0 and X0 < cx1 and Y1 > cy0 and Y0 < cy1:
                bad += 1; print(f"⚠ sub '{sb['text'][:40]}' @{t:.1f}s mode {mode}: chữ [{X0},{Y0},{X1},{Y1}] chồng cam [{cx0},{cy0},{cx1},{cy1}]")
            if X1 - X0 > 1250: print(f"ℹ sub dài {X1-X0}px: {sb['text'][:50]}")
print("xong;", bad, "lỗi chồng cam")
