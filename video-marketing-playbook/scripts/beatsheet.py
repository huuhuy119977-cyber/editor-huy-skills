#!/usr/bin/env python
"""Beat sheet (khung nhịp) theo loại video + kiểm định A/B bằng kiểm định tỉ lệ hai mẫu.
  beatsheet.py plan --len 30 --type problem|demo|ugc|story|proof [--out beats.md]   khung thời gian: hook, vấn đề, giải pháp, bằng chứng, CTA + gợi ý cảm xúc/nhịp
  beatsheet.py abtest metrics.csv [--metric ctr|hook|hold]     so từng cặp biến thể: z-test hai tỉ lệ, p-value, khoảng tin cậy (cột: name,impressions,views_3s,thruplays,clicks,spend,conversions)
Không bịa số liệu: chỉ dùng file người dùng đưa; mẫu nhỏ -> báo chưa kết luận.
"""
import argparse, csv, math, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TYPES = {
    "problem": [("HOOK vấn đề", 0.00, 0.10, "căng/tò mò", "chữ to + zoom vào ngay"), ("Hậu quả/đau", 0.10, 0.30, "đồng cảm", "nhịp vừa, B-roll minh hoạ vấn đề"), ("Giải pháp", 0.30, 0.55, "nhẹ nhõm", "đổi nhịp, màu sáng hơn"),
                ("Lợi ích 1-3", 0.55, 0.80, "tin tưởng", "mỗi lợi ích 1 chữ ✓, 3–4s"), ("Bằng chứng (thật)", 0.80, 0.90, "tin cậy", "lower third nguồn"), ("CTA", 0.90, 1.00, "thúc đẩy", "chữ to + mũi tên")],
    "demo": [("HOOK kết quả", 0.00, 0.10, "wow", "cho thấy kết quả cuối trước"), ("Bối cảnh ngắn", 0.10, 0.20, "rõ ràng", "1 câu"), ("Demo bước 1-3", 0.20, 0.75, "theo dõi được", "zoom vào thao tác, mũi tên chỉ"), ("Kết quả/so sánh", 0.75, 0.90, "thoả mãn", "before/after"), ("CTA", 0.90, 1.00, "thúc đẩy", "1 hành động")],
    "ugc": [("Câu mở tự nhiên", 0.00, 0.12, "gần gũi", "nhìn thẳng camera, không hiệu ứng mạnh"), ("Câu chuyện trải nghiệm", 0.12, 0.60, "đồng cảm", "cắt nhẹ, ít chữ"), ("Kết quả cảm nhận", 0.60, 0.88, "chân thật", "cận mặt"), ("CTA mềm", 0.88, 1.00, "mời gọi", "chữ pill gọn")],
    "story": [("HOOK tình huống", 0.00, 0.10, "tò mò", "mở giữa hành động"), ("Bối cảnh", 0.10, 0.25, "dẫn dắt", ""), ("Xung đột/khó khăn", 0.25, 0.55, "căng", "nhịp nhanh dần"), ("Bước ngoặt", 0.55, 0.70, "cao trào", "zoom/flash đúng câu then chốt"), ("Giải quyết", 0.70, 0.90, "nhẹ nhõm", "nhịp chậm lại"), ("Bài học + CTA", 0.90, 1.00, "truyền cảm hứng", "chữ chốt")],
    "proof": [("HOOK kết quả thật", 0.00, 0.10, "wow", "con số có nguồn"), ("Bối cảnh", 0.10, 0.25, "rõ", ""), ("Bằng chứng (thật, có nguồn)", 0.25, 0.65, "tin cậy", "ảnh/số liệu người dùng cung cấp + lower third nguồn"), ("Giải thích vì sao", 0.65, 0.88, "hiểu", ""), ("CTA", 0.88, 1.00, "thúc đẩy", "")],
}

def cmd_plan(L, typ, out):
    rows = ["# Beat sheet — " + typ + f" ({L:.0f}s)", "", "| Khúc | Thời gian | Cảm xúc | Nhịp/hình |", "|---|---|---|---|"]
    for name, a, b, emo, note in TYPES[typ]: rows.append(f"| {name} | {a * L:.0f}–{b * L:.0f}s | {emo} | {note} |")
    rows += ["", f"Nhịp tham khảo: thay đổi hình/chữ mỗi 3–5s; hook xong trong {min(3, L * 0.1):.0f}s; không chồng quá 2 hiệu ứng cùng lúc. Social proof chỉ dùng dữ liệu thật."]
    txt = "\n".join(rows); print(txt)
    if out: open(out, "w", encoding="utf-8").write(txt)

def ztest(x1, n1, x2, n2):
    p1, p2 = x1 / n1, x2 / n2; p = (x1 + x2) / (n1 + n2); se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2)) or 1e-9; z = (p1 - p2) / se
    pv = 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2)))); se2 = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2); return p1, p2, z, pv, (p1 - p2 - 1.96 * se2, p1 - p2 + 1.96 * se2)

def cmd_abtest(path, metric):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig"))); g = lambda r, k: float(r[k]) if r.get(k) not in (None, "") else None; data = []
    for r in rows:
        imp = g(r, "impressions")
        if metric == "ctr": x, n = g(r, "clicks"), imp
        elif metric == "hook": x, n = g(r, "views_3s"), imp
        else: x, n = g(r, "thruplays"), g(r, "views_3s")
        if x is not None and n: data.append((r["name"], x, n))
    print(f"Chỉ số: {metric} · {len(data)} biến thể")
    for i in range(len(data)):
        for j in range(i + 1, len(data)):
            (a, x1, n1), (b, x2, n2) = data[i], data[j]
            if min(n1, n2) < 1000: print(f"  {a} vs {b}: mẫu nhỏ (n={int(min(n1, n2))}<1000): chưa kết luận"); continue
            p1, p2, z, pv, ci = ztest(x1, n1, x2, n2); verdict = "KHÁC BIỆT có ý nghĩa (p<0.05)" if pv < 0.05 else "chưa đủ bằng chứng khác biệt (p≥0.05)"
            print(f"  {a} {p1 * 100:.2f}% vs {b} {p2 * 100:.2f}% · chênh {(p1 - p2) * 100:+.2f} điểm% (CI95 {ci[0] * 100:+.2f}…{ci[1] * 100:+.2f}) · z={z:.2f} p={pv:.3f} → {verdict}")
    print("Lưu ý: p<0.05 chưa chắc đúng nếu chạy khác thời điểm/đối tượng/ngân sách; thử nhiều cặp làm tăng dương tính giả. Chỉ đổi MỘT yếu tố mỗi vòng.")

def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="c", required=True)
    p = sp.add_parser("plan"); p.add_argument("--len", type=float, default=30); p.add_argument("--type", default="problem", choices=list(TYPES)); p.add_argument("--out")
    p = sp.add_parser("abtest"); p.add_argument("csv"); p.add_argument("--metric", default="ctr", choices=["ctr", "hook", "hold"])
    a = ap.parse_args()
    cmd_plan(a.len, a.type, a.out) if a.c == "plan" else cmd_abtest(a.csv, a.metric)

if __name__ == "__main__":
    main()
