#!/usr/bin/env python
"""Soát giữ chân người xem (retention) cho video thành phẩm + đọc số liệu quảng cáo.
  retention.py video.mp4 [--win 3] [--json out.json]      vùng "chết" (hình + tiếng ít đổi), hook 3 giây đầu, nhịp thay đổi
  retention.py perf metrics.csv                           đọc số liệu quảng cáo -> chỉ ra biến thể cần giữ/sửa (không bịa số liệu)
metrics.csv cột: name,impressions,views_3s,thruplays,clicks,spend,conversions   (cột thiếu thì bỏ qua chỉ số đó)
"""
import argparse, csv, json, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def motion_per_sec(v):
    """Hoạt động hình ảnh mỗi giây: YDIF trung bình (độ khác biệt giữa khung liên tiếp)."""
    r = run(["ffmpeg", "-hide_banner", "-i", v, "-vf", "fps=10,scale=160:-2,signalstats,metadata=print:key=lavfi.signalstats.YDIF", "-an", "-f", "null", "-"])
    vals = [float(x) for x in re.findall(r"YDIF=([\d.]+)", r.stderr)]
    return [sum(vals[i:i + 10]) / max(1, len(vals[i:i + 10])) for i in range(0, len(vals), 10)]

def audio_per_sec(v):
    r = run(["ffmpeg", "-hide_banner", "-i", v, "-vn", "-af", "astats=metadata=1:reset=10:length=0.1,ametadata=print:key=lavfi.astats.Overall.RMS_level", "-f", "null", "-"])
    vals = [float(x) for x in re.findall(r"RMS_level=(-?[\d.inf]+)", r.stderr) if x not in ("-inf",)]
    vals = [max(-90.0, x) for x in vals]
    return [sum(vals[i:i + 10]) / max(1, len(vals[i:i + 10])) for i in range(0, len(vals), 10)]

def cmd_video(v, win, out):
    m = motion_per_sec(v); a = []; n = len(m)
    if n < 4: sys.exit("Video quá ngắn để phân tích")
    base = sorted(m)[n // 2] or 0.01
    warn, rows = [], []
    for s in range(0, n, win):
        seg = m[s:s + win]; aud = a[s:s + win] if a else []
        mv = sum(seg) / len(seg); rel = mv / base
        rows.append({"t": s, "motion": round(mv, 2), "rel": round(rel, 2), "audio_db": round(sum(aud) / len(aud), 1) if aud else None})
    # vùng chết: >=2 cửa sổ liên tiếp (>=2*win s) hoạt động thấp hơn 60% mức trung vị
    run_start = None
    for i, r in enumerate(rows + [{"rel": 9}]):
        if r["rel"] < 0.6 and run_start is None: run_start = i
        if r["rel"] >= 0.6 and run_start is not None:
            if i - run_start >= 2: warn.append(f"⚠ {rows[run_start]['t']}s–{rows[i - 1]['t'] + win}s: hình gần như không đổi (≥{(i - run_start) * win}s): thêm zoom/chữ/B-roll")
            run_start = None
    hook = sum(m[:3]) / max(1, len(m[:3])); hrel = hook / base
    if hrel < 0.8: warn.append(f"⚠ 3 giây đầu ít chuyển động ({hrel:.1f}x mức trung bình): hook chưa đủ mạnh — thêm chữ hook lớn/zoom/cắt vào ngay")
    sil = [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", run(["ffmpeg", "-hide_banner", "-i", v, "-vn", "-af", "silencedetect=n=-40dB:d=0.6", "-f", "null", "-"]).stderr)]
    if sil and sum(sil) >= 2.0:
        warn.append(f"⚠ {len(sil)} khoảng lặng ≥0.6s, tổng {sum(sil):.1f}s: cắt bớt để nhịp nhanh hơn")
    print(f"Video {n}s · hoạt động hình (tương đối, 1.0 = trung vị) mỗi {win}s:")
    print("  " + " ".join(f"{r['t']}s:{r['rel']}" for r in rows))
    print("\n".join(warn) if warn else "Không thấy vùng chết rõ ràng (vẫn cần xem bằng mắt: chữ, giọng, nội dung hấp dẫn).")
    print("Lưu ý: đo chuyển động/âm lượng, KHÔNG đo nội dung có hấp dẫn không. Retention thật phải đọc từ số liệu nền tảng.")
    if out: json.dump({"rows": rows, "warnings": warn}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def num(x):
    try: return float(x)
    except Exception: return None

def cmd_perf(csv_path):
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8-sig"))); res = []
    for r in rows:
        imp, v3, th, ck, sp, cv = (num(r.get(k)) for k in ("impressions", "views_3s", "thruplays", "clicks", "spend", "conversions"))
        m = {"name": r.get("name", "?"), "imp": imp}
        if imp and v3 is not None: m["hook_rate"] = v3 / imp
        if v3 and th is not None: m["hold_rate"] = th / v3
        if imp and ck is not None: m["ctr"] = ck / imp
        if cv and sp is not None: m["cpa"] = sp / cv
        res.append(m)
    print(f"{'biến thể':16} {'lượt hiển thị':>12} {'hook(3s)':>9} {'giữ chân':>9} {'CTR':>7} {'CPA':>10}")
    for m in res:
        f = lambda k, p=True: ("-" if m.get(k) is None else (f"{m[k] * 100:.1f}%" if p else f"{m[k]:,.0f}"))
        print(f"{m['name'][:16]:16} {f'{m['imp']:,.0f}' if m['imp'] else '-':>12} {f('hook_rate'):>9} {f('hold_rate'):>9} {f('ctr'):>7} {f('cpa', False):>10}")
    print("\nNhận định (ngưỡng tham khảo thô, phụ thuộc ngành/nền tảng; đừng coi là chuẩn tuyệt đối):")
    for m in res:
        tips = []
        if (m["imp"] or 0) < 1000: tips.append("mẫu quá nhỏ (<1.000 lượt hiển thị): chưa kết luận được")
        else:
            if m.get("hook_rate") is not None and m["hook_rate"] < 0.25: tips.append("hook yếu → thử hook khác (nêu kết quả/vấn đề ngay giây 1)")
            if m.get("hold_rate") is not None and m["hold_rate"] < 0.30: tips.append("giữ chân kém sau 3s → thêm điểm nhấn mỗi 3–5s, rút gọn đoạn giữa")
            if m.get("ctr") is not None and m["ctr"] < 0.01: tips.append("CTR thấp → CTA rõ và sớm hơn, ưu đãi cụ thể")
        print(f"  {m['name']}: " + ("; ".join(tips) if tips else "không có cờ đỏ theo ngưỡng thô"))
    ok = [m for m in res if (m["imp"] or 0) >= 1000 and m.get("cpa")]
    if len(ok) >= 2: b = min(ok, key=lambda m: m["cpa"]); print(f"\nCPA thấp nhất: {b['name']} ({b['cpa']:,.0f}). Chỉ coi là thắng nếu đủ chuyển đổi và đã chạy cùng điều kiện; đổi MỘT yếu tố mỗi vòng thử.")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target"); ap.add_argument("arg", nargs="?"); ap.add_argument("--win", type=int, default=3); ap.add_argument("--json")
    a = ap.parse_args()
    if a.target == "perf": cmd_perf(a.arg)
    else: cmd_video(a.target, a.win, a.json)

if __name__ == "__main__":
    main()
