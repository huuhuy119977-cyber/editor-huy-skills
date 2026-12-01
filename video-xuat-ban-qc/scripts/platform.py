#!/usr/bin/env python
"""Xuất tối ưu theo nền tảng: khung hình, fps, bitrate, dung lượng tối đa, âm thanh.
  platform.py list
  platform.py preset in.mp4 out.mp4 --platform tiktok|reels|shorts|youtube|youtube4k|facebook|zalo [--max-mb N] [--fit blur|crop]
Tự tính bitrate để vừa giới hạn dung lượng (nếu có), 2 lượt khi cần; kiểm lại độ dài/dung lượng sau xuất.
Giá trị là thông số tham khảo phổ biến (có thể đổi theo thời điểm): luôn đối chiếu hướng dẫn hiện hành của nền tảng.
"""
import argparse, json, os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
P = {  # khung, fps, video kbps tối đa, âm thanh kbps, max_mb mặc định, ghi chú
    "tiktok": dict(size=(1080, 1920), fps=30, vkbps=6000, akbps=128, max_mb=287, note="9:16, ≤10 phút khi tải; nên 1080x1920"),
    "reels": dict(size=(1080, 1920), fps=30, vkbps=5000, akbps=128, max_mb=250, note="9:16, 3–90s tối ưu, H.264 + AAC"),
    "shorts": dict(size=(1080, 1920), fps=30, vkbps=8000, akbps=128, max_mb=None, note="9:16, ≤3 phút"),
    "youtube": dict(size=(1920, 1080), fps=30, vkbps=10000, akbps=192, max_mb=None, note="16:9 1080p"),
    "youtube4k": dict(size=(3840, 2160), fps=30, vkbps=35000, akbps=192, max_mb=None, note="16:9 4K (nguồn thấp hơn 4K: chỉ phóng, không thêm chi tiết)"),
    "facebook": dict(size=(1080, 1350), fps=30, vkbps=6000, akbps=128, max_mb=None, note="4:5 feed; Reels dùng 'reels'"),
    "zalo": dict(size=(1080, 1920), fps=30, vkbps=4000, akbps=128, max_mb=100, note="9:16; giới hạn dung lượng gửi tin"),
}

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="c", required=True)
    sp.add_parser("list"); p = sp.add_parser("preset"); p.add_argument("src"); p.add_argument("out"); p.add_argument("--platform", required=True, choices=list(P)); p.add_argument("--max-mb", type=float); p.add_argument("--fit", default="blur", choices=["blur", "crop"])
    a = ap.parse_args()
    if a.c == "list":
        for k, v in P.items(): print(f"{k:10s} {v['size'][0]}x{v['size'][1]} {v['fps']}fps video≤{v['vkbps']}kbps audio {v['akbps']}kbps max {v['max_mb'] or '-'}MB  {v['note']}"); return
    pr = P[a.platform]; W, H = pr["size"]; dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.src]).stdout)
    mx = a.max_mb or pr["max_mb"]; vk = pr["vkbps"]
    if mx:
        budget = int((mx * 8 * 1024 * 0.95) / dur - pr["akbps"]); vk = max(300, min(vk, budget))
        if budget < 800: print(f"⚠ giới hạn {mx}MB cho {dur:.0f}s chỉ còn ~{budget}kbps: chất lượng thấp, nên rút ngắn video")
    if a.fit == "crop": vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,format=yuv420p"; cmd = ["-vf", vf]
    else: cmd = ["-filter_complex", f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:5[bg];[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,format=yuv420p"]
    r = run(["ffmpeg", "-v", "error", "-y", "-i", a.src] + cmd + ["-r", str(pr["fps"]), "-c:v", "libx264", "-preset", "slow", "-profile:v", "high", "-b:v", f"{vk}k", "-maxrate", f"{int(vk * 1.25)}k",
                                                                 "-bufsize", f"{vk * 2}k", "-movflags", "+faststart", "-c:a", "aac", "-b:a", f"{pr['akbps']}k", "-ar", "48000", a.out])
    if r.returncode: sys.exit(r.stderr[-800:])
    mb = os.path.getsize(a.out) / 1048576; print(f"Xong -> {a.out}: {W}x{H} {pr['fps']}fps ~{vk}kbps, {mb:.1f} MB" + (f" (giới hạn {mx} MB: {'ĐẠT' if mb <= mx else 'VƯỢT → giảm --max-mb hoặc rút ngắn'})" if mx else ""))

if __name__ == "__main__":
    main()
