#!/usr/bin/env python
"""Xuất bản đa nền tảng + phụ đề + bàn giao.
  export.py fmt <in.mp4> <out.mp4> --ratio 9:16|1:1|4:5|16:9 [--fit crop|blur] [--fps 30] [--crf 18]
  export.py srt <words.json> <out.srt> [--max-words 6]          phụ đề SRT từ words.json (của skill phân cảnh)
  export.py safe <ratio>                                         in vùng an toàn (tránh giao diện che)
  export.py handover <thư_mục_dự_án> <final.mp4>                 gom bản giao: final + srt + nguồn ảnh + ghi chú
"""
import argparse, json, os, shutil, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SIZES = {"9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350), "16:9": (1920, 1080)}
# Tỉ lệ vùng bị giao diện che (TikTok/Reels/Shorts): trên, dưới, trái, phải
SAFE = {"9:16": dict(top=0.10, bottom=0.22, left=0.05, right=0.14, note="Đáy 22% (mô tả, nút), cột phải 14% (like/share)"),
        "1:1": dict(top=0.05, bottom=0.10, left=0.05, right=0.05, note="Feed vuông: chừa mép 5-10%"),
        "4:5": dict(top=0.06, bottom=0.12, left=0.05, right=0.05, note="Feed dọc 4:5: đáy 12% cho tiêu đề"),
        "16:9": dict(top=0.07, bottom=0.14, left=0.05, right=0.05, note="YouTube: đáy 14% (thanh tiến trình, phụ đề)")}

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def cmd_fmt(src, out, ratio, fit, fps, crf):
    W, H = SIZES[ratio]
    if fit == "crop":
        vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    else:  # nền mờ phóng to + hình gốc nằm giữa
        vf = (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:5[bg];"
              f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src]
    cmd += (["-filter_complex", vf + ",setsar=1,format=yuv420p"] if fit == "blur" else ["-vf", vf + ",setsar=1,format=yuv420p"])
    cmd += ["-r", str(fps), "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-profile:v", "high", "-movflags", "+faststart",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out]
    r = run(cmd)
    if r.returncode:
        sys.exit("ffmpeg lỗi:\n" + r.stderr[-1500:])
    print(f"Xong -> {out} ({W}x{H}, {fps}fps, crf {crf})")

def ts(t):
    ms = int(round(t * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"

def cmd_srt(words_json, out, mx):
    ws = json.load(open(words_json, encoding="utf-8-sig")); blocks, cur = [], []
    for w in ws:
        if cur and (len(cur) >= mx or w["start"] - cur[-1]["end"] > 0.6 or cur[-1]["text"][-1:] in ".?!"):
            blocks.append(cur); cur = []
        cur.append(w)
    if cur: blocks.append(cur)
    with open(out, "w", encoding="utf-8") as f:
        for i, b in enumerate(blocks, 1):
            f.write(f"{i}\n{ts(b[0]['start'])} --> {ts(b[-1]['end'])}\n{' '.join(x['text'] for x in b)}\n\n")
    print(f"{len(blocks)} dòng phụ đề -> {out}")

def cmd_safe(ratio):
    s = SAFE[ratio]; W, H = SIZES[ratio]
    print(f"{ratio} ({W}x{H}): {s['note']}")
    print(f"  Vùng an toàn: x {int(W * s['left'])}-{int(W * (1 - s['right']))}, y {int(H * s['top'])}-{int(H * (1 - s['bottom']))}")

def cmd_handover(proj, final):
    os.makedirs(proj, exist_ok=True)
    pack = os.path.join(proj, "BAN_GIAO"); os.makedirs(pack, exist_ok=True)
    shutil.copy2(final, pack)
    for fn in ("words.json", "scenes.json", "plan_fx.json"):
        p = os.path.join(proj, fn)
        if os.path.exists(p): shutil.copy2(p, pack)
    credits = []
    for root, _, fs in os.walk(proj):
        for fn in fs:
            if fn.endswith(".json") and os.path.exists(os.path.join(root, fn[:-5])):
                try:
                    m = json.load(open(os.path.join(root, fn), encoding="utf-8-sig"))
                    if m.get("license"): credits.append(f"- {fn[:-5]}: {m.get('source')} · {m['license']} · {m.get('credit', '')} · {m.get('page', '')}")
                except Exception:
                    pass
    open(os.path.join(pack, "NGUON_ANH.txt"), "w", encoding="utf-8").write("\n".join(credits) or "Không dùng ảnh tải ngoài.")
    print("Bàn giao ->", pack, os.listdir(pack))

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="c", required=True)
    p = sp.add_parser("fmt"); p.add_argument("src"); p.add_argument("out"); p.add_argument("--ratio", required=True, choices=SIZES)
    p.add_argument("--fit", default="blur", choices=["crop", "blur"]); p.add_argument("--fps", type=int, default=30); p.add_argument("--crf", type=int, default=18)
    p = sp.add_parser("srt"); p.add_argument("words"); p.add_argument("out"); p.add_argument("--max-words", type=int, default=6)
    p = sp.add_parser("safe"); p.add_argument("ratio", choices=SIZES)
    p = sp.add_parser("handover"); p.add_argument("proj"); p.add_argument("final")
    a = ap.parse_args()
    if a.c == "fmt": cmd_fmt(a.src, a.out, a.ratio, a.fit, a.fps, a.crf)
    elif a.c == "srt": cmd_srt(a.words, a.out, a.max_words)
    elif a.c == "safe": cmd_safe(a.ratio)
    else: cmd_handover(a.proj, a.final)

if __name__ == "__main__":
    main()
