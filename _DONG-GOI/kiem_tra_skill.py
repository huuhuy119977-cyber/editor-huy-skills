"""Kiểm tra mọi skill trong SKILLS-AI trước khi nén: frontmatter hợp lệ, tên = tên thư mục, mô tả có, script nhắc trong SKILL.md có tồn tại, lỗi thời.
python kiem_tra_skill.py"""
import os, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = 0
for name in sorted(d for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d)) and not d.startswith("_")):
    p = os.path.join(ROOT, name); sm = os.path.join(p, "SKILL.md"); issues = []
    if not os.path.exists(sm):
        print(f"✗ {name}: thiếu SKILL.md"); bad += 1; continue
    t = open(sm, encoding="utf-8-sig").read()
    m = re.match(r"---\s*\n(.*?)\n---", t, re.S)
    if not m: issues.append("không có frontmatter")
    else:
        fm = m.group(1); nm = re.search(r"^name:\s*(.+)$", fm, re.M)
        # description một dòng, hoặc khối YAML nhiều dòng (>, >-, |, |-) gồm các dòng thụt lề phía sau
        ds = re.search(r"^description:[ \t]*(?:[>|][-+]?[ \t]*\n((?:[ \t]+.*\n?)+)|(.+))$", fm, re.M)
        dtext = ((ds.group(1) or ds.group(2) or "") if ds else "").strip().strip("'\"")
        if not nm or nm.group(1).strip().strip("'\"") != name: issues.append(f"name != thư mục ({nm.group(1).strip() if nm else None})")
        if len(dtext) < 40: issues.append("description thiếu/quá ngắn")
    for ref in set(re.findall(r"`((?:scripts|references|engine|runtime|assets)/[A-Za-z0-9_\-./]+\.[a-z]{2,4})`", t)):
        # đường dẫn có thể tính theo gốc skill hoặc theo dự án sinh từ template/ của skill
        if "scene-plan.json" not in ref and not any(os.path.exists(os.path.join(p, b, ref.replace("/", os.sep))) for b in ("", "template")): issues.append(f"nhắc tới {ref} nhưng không có")
    if re.search(r"chưa có bộ riêng", t) and name != "video-dieu-phoi": issues.append("còn câu 'chưa có bộ riêng'")

    print(("✓ " if not issues else "✗ ") + name + ("" if not issues else ": " + "; ".join(issues)))
    bad += bool(issues)
print(f"\n{'OK: tất cả skill hợp lệ' if not bad else f'{bad} skill cần sửa'}")

