"""Detect the Windows taskbar at the bottom of a raw 1920x1080 screen frame via its tray clock/date (OCR on a small crop).
taskbar_height(img_bgr, ocr) -> px to crop from the bottom (0 = no taskbar).
Per-RECORDING property (region capture has none, full-screen capture has one): decide per file by voting over several frames."""
import re
import numpy as np

CLOCK = re.compile(r"\d{1,2}[:.]\d{2}\s?([AP]M)?|\d{1,2}/\d{1,2}/\d{2,4}", re.I)


def taskbar_height(img, ocr):
    H, W = img.shape[:2]
    y0 = H - 110
    crop = img[y0:H, W - 520:W]
    res, _ = ocr(crop)
    ys = []
    for box, text, conf in (res or []):
        if CLOCK.search(text.replace(" ", "")) and conf > 0.6:
            cy = (box[0][1] + box[2][1]) / 2 + y0
            ys.append(cy)
    if not ys:
        return 0
    cy = float(np.median(ys))
    h = int(round(2 * (H - cy) + 4))
    # clock text is stacked (time over date) so the centre of the stack ~ taskbar centre
    return int(min(max(h, 44), 84))
