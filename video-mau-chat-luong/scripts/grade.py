#!/usr/bin/env python
"""Chỉnh màu + chất lượng hình: tự cân sáng, preset màu, da, khử nhiễu, làm nét, chống nhấp nháy, chống rung.
  grade.py <in.mp4> <out.mp4> [--look natural|warm|cinematic|bright|none] [--auto-exposure]
           [--denoise] [--sharpen] [--deflicker] [--stabilize] [--skin 0..1]
Âm thanh giữ nguyên. Cần ffmpeg (bản full có vidstab cho --stabilize).
"""
import argparse, os, re, subprocess, sys, tempfile
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

LOOKS = {
    "none": [],
    "natural": ["eq=contrast=1.05:saturation=1.05"],
    "warm": ["colorbalance=rs=.04:gs=.01:bs=-.04:rm=.03:bm=-.03", "eq=contrast=1.05:saturation=1.08"],
    "bright": ["eq=brightness=0.03:contrast=1.06:saturation=1.1:gamma=1.04"],
    "cinematic": ["curves=preset=medium_contrast", "colorbalance=rs=-.03:bs=.05:rh=.05:bh=-.04", "eq=saturation=0.92:contrast=1.08"],
}

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def mean_rgb(src):
    """Màu trung bình (R,G,B) lấy mẫu ~1 khung/2s; ảnh thì đọc trực tiếp."""
    out = []  # đo từng kênh bằng cách tách planar
    for ch in ("r", "g", "b"):
        q = run(["ffmpeg", "-hide_banner", "-i", src, "-vf", f"fps=0.5,scale=64:-2,format=gbrp,extractplanes={ch},signalstats,metadata=print:key=lavfi.signalstats.YAVG", "-frames:v", "40", "-an", "-f", "null", "-"])
        v = [float(x) for x in re.findall(r"YAVG=([\d.]+)", q.stderr)]; out.append(sum(v) / len(v) if v else 128.0)
    return tuple(out)

def mean_luma(src):
    """Độ sáng trung bình (0-255) lấy mẫu ~1 khung/2s."""
    r = run(["ffmpeg", "-hide_banner", "-i", src, "-vf", "fps=0.5,signalstats,metadata=print:key=lavfi.signalstats.YAVG", "-an", "-f", "null", "-"])
    v = [float(x) for x in re.findall(r"YAVG=([\d.]+)", r.stderr)]
    return sum(v) / len(v) if v else None

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--look", default="natural", choices=LOOKS)
    ap.add_argument("--auto-exposure", action="store_true"); ap.add_argument("--denoise", action="store_true")
    ap.add_argument("--sharpen", action="store_true"); ap.add_argument("--deflicker", action="store_true")
    ap.add_argument("--stabilize", action="store_true"); ap.add_argument("--skin", type=float, default=0.0)
    ap.add_argument("--hsl", default="", help='chỉnh từng dải màu: "red:hue=-5,sat=1.2;green:sat=0.8,light=0.1" (dải: red yellow green cyan blue magenta)')
    ap.add_argument("--auto-wb", action="store_true", help="cân bằng trắng tự động (giả định thế giới xám)")
    ap.add_argument("--skin-smooth", type=float, default=0.0, help="0..1 làm mịn da CHỌN LỌC (chỉ vùng màu da); 0.3–0.5 là đẹp tự nhiên")
    ap.add_argument("--match", help="video/ảnh tham chiếu: kéo màu trung bình về giống tham chiếu (color matching)")
    a = ap.parse_args()
    src = os.path.abspath(a.src)
    work = src
    if a.stabilize:  # hai lượt vidstab
        wt = os.environ.get("SKILLS_TMP", r"D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\_tmp"); os.makedirs(wt, exist_ok=True)  # tạm trên ổ D
        tmp = tempfile.mkdtemp(prefix="stab_", dir=wt); trf = os.path.join(tmp, "t.trf").replace("\\", "/")
        r = run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", f"vidstabdetect=shakiness=5:result='{trf}'", "-f", "null", "-"])
        if r.returncode:
            sys.exit("vidstab không có trong ffmpeg này:\n" + r.stderr[-500:])
        work = src
        stab = f"vidstabtransform=input='{trf}':smoothing=12:zoom=3,unsharp=5:5:0.4"
    vf = []
    if a.deflicker: vf.append("deflicker=size=5:mode=pm")
    if a.denoise: vf.append("hqdn3d=3:2:4:3")
    if a.stabilize: vf.append(stab)
    if a.auto_exposure:
        y = mean_luma(src)
        if y:
            br = max(-0.15, min(0.15, (118 - y) / 255 * 0.8))
            vf.append(f"eq=brightness={br:.3f}"); print(f"Độ sáng TB {y:.0f}/255 -> chỉnh brightness {br:+.3f}")
    if a.auto_wb or a.match:
        g = mean_rgb(src)
        if a.match:  # kéo trung bình RGB về tham chiếu
            ref = mean_rgb(a.match); tgt = ref
        else:        # thế giới xám: kéo từng kênh về trung bình chung
            m = sum(g) / 3; tgt = (m, m, m)
        gains = [max(0.8, min(1.25, tgt[i] / max(g[i], 1.0))) for i in range(3)]
        vf.append(f"colorchannelmixer=rr={gains[0]:.3f}:gg={gains[1]:.3f}:bb={gains[2]:.3f}")
        print(f"{'Khớp màu với tham chiếu' if a.match else 'Cân bằng trắng tự động'}: RGB TB {tuple(round(x) for x in g)} -> hệ số {tuple(round(x, 3) for x in gains)}")
    vf += LOOKS[a.look]
    if a.hsl:  # "red:hue=-5,sat=1.2;green:sat=0.8"
        cmap = {"red": "r", "yellow": "y", "green": "g", "cyan": "c", "blue": "b", "magenta": "m"}
        for part in a.hsl.split(";"):
            if ":" not in part: continue
            band, params = part.split(":", 1); band = band.strip().lower()
            if band not in cmap: sys.exit(f"Dải màu không hợp lệ: {band} (red yellow green cyan blue magenta)")
            kv = dict(x.split("=") for x in params.split(",") if "=" in x); o = [f"colors={cmap[band]}"]
            if "hue" in kv: o.append(f"hue={float(kv['hue'])}")
            if "sat" in kv: o.append(f"saturation={max(-1, min(1, float(kv['sat']) - 1)):.3f}")
            if "light" in kv: o.append(f"lightness={max(-1, min(1, float(kv['light']))):.3f}")
            vf.append("huesaturation=" + ":".join(o) + ":strength=1")
    if a.skin > 0:  # trắng/ấm da nhẹ, không ngả vàng: nâng sáng vùng sáng + chút hồng
        s = min(1.0, a.skin)
        vf.append(f"colorbalance=rm={0.02 * s:.3f}:gm={-0.005 * s:.3f}:bm={0.0:.3f},eq=gamma={1 + 0.05 * s:.3f}")
    if a.sharpen: vf.append("unsharp=5:5:0.5:5:5:0.0")
    vf.append("format=yuv420p")
    if a.skin_smooth > 0:  # làm mịn CHỌN LỌC vùng màu da: mặt nạ da (Cb/Cr) làm mềm biên, chỉ nhoè vùng da, giữ tóc/mắt/nền nét
        k = min(1.0, a.skin_smooth); sig = 1.5 + 2.5 * k
        fc = (f"[0:v]{','.join(vf[:-1]) if len(vf) > 1 else 'null'},format=yuv444p,split=3[o][s][m];"
              f"[s]gblur=sigma={sig:.2f}[sm];[m]geq=lum='if(between(cb(X,Y),98,128)*between(cr(X,Y),136,174),255,0)':cb=128:cr=128,gblur=sigma=6,format=gray[mask];"
              f"[o][sm][mask]maskedmerge,format=yuv420p[V]")
        r = run(["ffmpeg", "-v", "error", "-y", "-i", work, "-filter_complex", fc, "-map", "[V]", "-map", "0:a?", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-c:a", "copy", a.out])
    else:
        r = run(["ffmpeg", "-v", "error", "-y", "-i", work, "-vf", ",".join(vf), "-map", "0:v", "-map", "0:a?", "-c:v", "libx264",
                 "-preset", "medium", "-crf", "17", "-c:a", "copy", a.out])
    if r.returncode:
        sys.exit("ffmpeg lỗi:\n" + r.stderr[-1500:])
    print("Bộ lọc:", ",".join(vf), "+ làm mịn da chọn lọc" if a.skin_smooth > 0 else ""); print("Xong ->", a.out)

if __name__ == "__main__":
    main()
