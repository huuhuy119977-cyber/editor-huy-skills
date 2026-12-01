#!/usr/bin/env python
"""Kiểm soát chất lượng video thành phẩm -> báo cáo PASS / WARN / FAIL.
  qc.py <video.mp4> [--ratio 9:16] [--lufs -14] [--json out.json] [--snap DIR]
Kiểm: giải mã sạch, khung/fps/codec, độ dài, âm lượng LUFS + true peak, khoảng lặng dài, khung đen, hình đứng yên, clipping.
--snap DIR: trích 8 khung hình đều nhau để xem bằng mắt (việc kiểm chữ/đè mặt vẫn cần người/Claude xem ảnh).
"""
import argparse, json, os, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
RATIOS = {"9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350), "16:9": (1920, 1080)}

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--ratio"); ap.add_argument("--lufs", type=float, default=-14)
    ap.add_argument("--json"); ap.add_argument("--snap")
    a = ap.parse_args(); v = a.video; res = []

    def add(level, name, msg): res.append({"level": level, "check": name, "msg": msg})

    dec = run(["ffmpeg", "-v", "error", "-i", v, "-f", "null", "-"])
    add("PASS" if not dec.stderr.strip() else "FAIL", "Giải mã", "sạch" if not dec.stderr.strip() else dec.stderr.strip()[:200])
    j = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration",
                        "-of", "json", v]).stdout or "{}")
    vs = next((s for s in j.get("streams", []) if s["codec_type"] == "video"), None)
    au = next((s for s in j.get("streams", []) if s["codec_type"] == "audio"), None)
    dur = float(j.get("format", {}).get("duration", 0))
    if not vs: sys.exit("Không có luồng hình")
    n, d = vs["r_frame_rate"].split("/"); fps = float(n) / float(d)
    add("PASS", "Thông số", f"{vs['width']}x{vs['height']} {fps:.0f}fps {vs['codec_name']} · {dur:.1f}s")
    if a.ratio:
        tw, th = RATIOS[a.ratio]
        if abs(vs["width"] / vs["height"] - tw / th) > 0.01:
            add("FAIL", "Khung hình", f"sai tỉ lệ: yêu cầu {a.ratio}, thực tế {vs['width']}x{vs['height']}")
        elif vs["width"] < tw:
            add("WARN", "Khung hình", f"đúng {a.ratio} nhưng {vs['width']}x{vs['height']} thấp hơn chuẩn {tw}x{th} (nguồn thấp; chạy export.py fmt để lên chuẩn)")
        else:
            add("PASS", "Khung hình", f"{a.ratio} {vs['width']}x{vs['height']}")
    if vs["codec_name"] != "h264": add("WARN", "Codec", f"{vs['codec_name']} (nên h264 để đăng mọi nền tảng)")
    if not au:
        add("FAIL", "Âm thanh", "không có luồng âm thanh")
    else:
        r = run(["ffmpeg", "-hide_banner", "-i", v, "-vn", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
        if m:
            s = json.loads(m.group(0)); li, tp = float(s["input_i"]), float(s["input_tp"])
            add("PASS" if abs(li - a.lufs) <= 1.5 else "WARN", "Âm lượng", f"{li:.1f} LUFS (mục tiêu {a.lufs})")
            add("PASS" if tp <= -1.0 else "WARN", "True peak", f"{tp:.1f} dB (nên ≤ -1.0)")
        sil = run(["ffmpeg", "-hide_banner", "-i", v, "-vn", "-af", "silencedetect=n=-45dB:d=1.5", "-f", "null", "-"])
        longs = re.findall(r"silence_duration: ([\d.]+)", sil.stderr)
        add("PASS" if not longs else "WARN", "Khoảng lặng >1.5s", "không có" if not longs else f"{len(longs)} đoạn ({', '.join(longs[:4])}s)")
    blk = run(["ffmpeg", "-hide_banner", "-i", v, "-vf", "blackdetect=d=0.3:pix_th=0.1", "-an", "-f", "null", "-"])
    bl = re.findall(r"black_start:([\d.]+).*?black_duration:([\d.]+)", blk.stderr)
    add("PASS" if not bl else "WARN", "Khung đen", "không có" if not bl else f"{len(bl)} đoạn, đầu tiên tại {bl[0][0]}s (chủ ý dip thì bỏ qua)")
    fr = run(["ffmpeg", "-hide_banner", "-i", v, "-vf", "freezedetect=n=-60dB:d=2.0", "-an", "-f", "null", "-"])
    fz = re.findall(r"freeze_duration: ([\d.]+)", fr.stderr)
    add("PASS" if not fz else "WARN", "Hình đứng yên >2s", "không có" if not fz else f"{len(fz)} đoạn")
    if a.snap:
        os.makedirs(a.snap, exist_ok=True)
        for i in range(8):
            t = dur * (i + 0.5) / 8
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", v, "-frames:v", "1", "-vf", "scale=360:-2", os.path.join(a.snap, f"qc_{i + 1}.jpg")])
        add("PASS", "Ảnh kiểm", f"8 khung trong {a.snap} — cần xem bằng mắt: chữ, đè mặt, dấu tiếng Việt")
    for r_ in res: print(f"[{r_['level']}] {r_['check']}: {r_['msg']}")
    worst = "FAIL" if any(r_["level"] == "FAIL" for r_ in res) else "WARN" if any(r_["level"] == "WARN" for r_ in res) else "PASS"
    print("KẾT QUẢ:", worst)
    if a.json: json.dump({"result": worst, "checks": res}, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(1 if worst == "FAIL" else 0)

if __name__ == "__main__":
    main()
