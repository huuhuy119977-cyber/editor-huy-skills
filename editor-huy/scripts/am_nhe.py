"""SFX nhẹ theo chuẩn Editor Huy (đã duyệt 16/11/2026): chỉ whoosh nhẹ + pop mềm bằng FILE THẬT, âm lượng thấp, thưa.
Thay cho foley.py (tiếng tổng hợp bằng code nghe gắt).

  python -I am_nhe.py place <video> events.json <out.mp4>
  python -I am_nhe.py check events.json

events.json: [{"t":2.5,"kind":"whoosh"}, {"t":7.4,"kind":"pop","gain":-22}, {"t":30,"file":"D:/.../ten.wav","gain":-20}]
- kind: "whoosh" (chuyển cảnh, cảnh trám vào) | "pop" (bảng chữ hiện). Muốn tiếng khác: đưa "file" (bộ SFX người dùng duyệt).
- gain: dB, mặc định -22; cao hơn -18 sẽ bị hạ về -18.
- Tối đa 1 tiếng mỗi 4 giây; tiếng nào sát hơn sẽ bị bỏ (in cảnh báo).
"""
import argparse, json, os, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
K = r"D:\EDIT VIDEO CLAUDE\TU-LIEU\SFX\kenney"
BANK = {"whoosh": [os.path.join(K, "casino-audio", "Audio", "card-slide-%d.ogg" % i) for i in (1, 2, 3, 4)],
        "pop": [os.path.join(K, "interface-sounds", "Audio", "drop_00%d.ogg" % i) for i in (1, 2, 3, 4)]}
USER_BANK = r"D:\EDIT VIDEO CLAUDE\TU-LIEU\SFX\editor-huy"   # nếu có whoosh*.wav / pop*.wav ở đây thì ưu tiên dùng
MAX_GAIN, DEF_GAIN, MIN_GAP = -18.0, -22.0, 4.0


def bank(kind):
    if os.path.isdir(USER_BANK):
        mine = sorted(os.path.join(USER_BANK, f) for f in os.listdir(USER_BANK) if f.lower().startswith(kind) and f.lower().endswith((".wav", ".mp3", ".ogg")))
        if mine:
            return mine
    return [p for p in BANK.get(kind, []) if os.path.exists(p)]


def plan(events):
    out, warn, last, cnt = [], [], -99.0, {}
    for e in sorted(events, key=lambda x: x["t"]):
        kind = e.get("kind")
        if not e.get("file") and kind not in BANK:
            warn.append("%.1fs: loại '%s' không dùng nữa (chỉ whoosh/pop hoặc file của anh), bỏ" % (e["t"], kind)); continue
        if e["t"] - last < MIN_GAP:
            warn.append("%.1fs: cách tiếng trước %.1fs (< %.0fs), bỏ" % (e["t"], e["t"] - last, MIN_GAP)); continue
        g = float(e.get("gain", DEF_GAIN))
        if g > MAX_GAIN:
            warn.append("%.1fs: gain %.0f dB quá to, hạ về %.0f dB" % (e["t"], g, MAX_GAIN)); g = MAX_GAIN
        f = e.get("file")
        if not f:
            b = bank(kind)
            if not b:
                warn.append("%.1fs: không tìm thấy file cho '%s', bỏ" % (e["t"], kind)); continue
            f = b[cnt.get(kind, 0) % len(b)]; cnt[kind] = cnt.get(kind, 0) + 1
        if not os.path.exists(f):
            warn.append("%.1fs: không thấy file %s, bỏ" % (e["t"], f)); continue
        out.append(dict(t=float(e["t"]), file=f, gain=g)); last = e["t"]
    return out, warn


def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="c", required=True)
    p = sp.add_parser("place"); p.add_argument("video"); p.add_argument("events"); p.add_argument("out")
    p = sp.add_parser("check"); p.add_argument("events")
    a = ap.parse_args()
    with open(a.events, encoding="utf-8-sig") as fh:
        ev = json.load(fh)
    ev = ev.get("events", ev) if isinstance(ev, dict) else ev
    use, warn = plan(ev)
    for w in warn:
        print("  ⚠ " + w)
    print("SFX dùng: %d/%d tiếng" % (len(use), len(ev)))
    if a.c == "check":
        sys.exit(0)
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.video]
    fc, labs = [], ["[0:a]"]
    for i, e in enumerate(use, 1):
        cmd += ["-i", e["file"]]; ms = int(e["t"] * 1000)
        fc.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=120,lowpass=f=7000,volume={e['gain']}dB,adelay={ms}|{ms}[s{i}]")
        labs.append(f"[s{i}]")
    fc.append("[0:a]aformat=sample_rates=48000:channel_layouts=stereo[m0]"); labs[0] = "[m0]"
    fc.append("".join(labs) + f"amix=inputs={len(labs)}:duration=first:normalize=0,alimiter=limit=0.89:level=disabled[a]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", a.out]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("ffmpeg lỗi: " + r.stderr[-1200:])
    print("Xong ->", a.out)


if __name__ == "__main__":
    main()
