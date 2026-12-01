#!/usr/bin/env python
"""Xử lý âm thanh giọng nói: khử ồn, EQ, nén, de-ess, cân âm lượng, nhạc nền có ducking, chuẩn -14 LUFS.
  audio.py master <in.mp4> <out.mp4> [--preset voice|soft|none] [--lufs -14] [--music nhac.mp3 --music-db -24]
  audio.py measure <file>        đo LUFS / true peak / LRA
Hình giữ nguyên (copy), chỉ thay âm thanh. Cần ffmpeg trong PATH.
"""
import argparse, json, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PRESETS = {
    # highpass bỏ ù, afftdn khử ồn nền, EQ bớt đục 250Hz + tăng rõ 3kHz, nén nhẹ, de-ess
    "voice": "highpass=f=80,afftdn=nr=12:nf=-30:tn=1,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1:g=2.5,"
             "acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=3,deesser=i=0.35:m=0.5",
    "soft": "highpass=f=70,afftdn=nr=8:nf=-35,acompressor=threshold=-22dB:ratio=2:attack=10:release=120:makeup=2",
    "none": "anull",
}

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def measure(path, pre=""):
    af = (pre + "," if pre else "") + "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json"
    r = run(["ffmpeg", "-hide_banner", "-i", path, "-vn", "-af", af, "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    return json.loads(m.group(0)) if m else None

def master(src, out, preset, lufs, music, music_db):
    chain = PRESETS[preset]
    if music:
        # nhạc nền ducking dưới giọng: sidechain theo giọng đã xử lý
        pre = (f"[0:a]{chain},asplit=2[v1][v2];[1:a]volume={music_db}dB,aloop=loop=-1:size=2e9[m];"
               f"[m][v2]sidechaincompress=threshold=0.04:ratio=9:attack=15:release=450[md];[v1][md]amix=inputs=2:duration=first:normalize=0[mix]")
        probe_chain = None
    # đo bước 1 trên bản đã qua chain (không nhạc) để chuẩn hoá hai lượt chính xác
    st = measure(src, chain if not music else chain)
    if not st:
        sys.exit("Không đo được âm lượng (video có tiếng không?)")
    ln = (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
          f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:offset={st['target_offset']}:linear=true")
    lim = "alimiter=limit=0.75:level=disabled"  # đỉnh mẫu ≤ −2.5 dBFS (chừa dư cho overshoot khi mã hoá AAC; loudnorm tuyến tính + AAC từng để true peak −0.3 dB)
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src]
    if music:
        cmd += ["-i", music, "-filter_complex", pre + f";[mix]{ln.replace('linear=true', 'linear=false')},{lim}[a]", "-map", "0:v?", "-map", "[a]"]
    else:
        cmd += ["-af", f"{chain},{ln},{lim}", "-map", "0:v?", "-map", "0:a"]
    cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out]
    r = run(cmd)
    if r.returncode:
        sys.exit("ffmpeg lỗi:\n" + r.stderr[-1500:])
    after = measure(out)
    print(f"Trước: {st['input_i']} LUFS / peak {st['input_tp']} dB  ->  Sau: {after['input_i']} LUFS / peak {after['input_tp']} dB")
    print("Xong ->", out)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="c", required=True)
    p = sp.add_parser("master"); p.add_argument("src"); p.add_argument("out")
    p.add_argument("--preset", default="voice", choices=PRESETS); p.add_argument("--lufs", type=float, default=-14)
    p.add_argument("--music"); p.add_argument("--music-db", type=float, default=-24)
    p = sp.add_parser("measure"); p.add_argument("file")
    a = ap.parse_args()
    if a.c == "measure":
        print(json.dumps(measure(a.file), indent=1))
    else:
        master(a.src, a.out, a.preset, a.lufs, a.music, a.music_db)

if __name__ == "__main__":
    main()
