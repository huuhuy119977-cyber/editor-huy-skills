"""Dựng lại video từ THƯ MỤC VIDEO Editor Huy (chạy được dù thư mục chuyển chỗ).

  python -I dung_lai.py            # chạy trong thư mục video (cạnh editor.json)

Đọc editor.json + ke-hoach/*.json, rồi: video nền -> phụ đề + bảng chữ (hien_thi.py) -> SFX nhẹ (am_nhe.py)
-> nhạc + chuẩn âm -14 LUFS (audio.py) -> xuat/<tên>.mp4. File tạm ở _tmp/. Bản cũ trong xuat/ chép vào _lich-su/.
"""
import datetime, json, os, shutil, subprocess, sys, time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
D = os.path.dirname(os.path.abspath(__file__))
SK = r"D:\EDIT VIDEO CLAUDE\SKILLS-AI"
PY = [sys.executable, "-I"]
M = json.load(open(os.path.join(D, "editor.json"), encoding="utf-8-sig"))
R = lambda p: p if os.path.isabs(p) else os.path.join(D, p)
T = os.path.join(D, "_tmp"); os.makedirs(T, exist_ok=True)


def clean(p):
    if not os.path.exists(p) or os.path.getsize(p) < 1000:
        return False
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode == 0 and not r.stderr.strip()


def step(name, args, out):
    for k in range(1, 4):
        if os.path.exists(out):
            os.remove(out)
        r = subprocess.run(args)
        if r.returncode == 0 and clean(out):
            print("  OK", name, flush=True); return
        print("  LỖI", name, "lần", k, flush=True); time.sleep(3)
    sys.exit("Thất bại: " + name)


nen = R(M["video_nen"]); out = R(M["video_cuoi"])
step("phụ đề + bảng chữ", PY + [os.path.join(SK, r"editor-huy\scripts\hien_thi.py"), "render", nen, os.path.join(T, "a_chu.mp4"),
                              "--words", R(M["words"]), "--panels", R(M["panels"])], os.path.join(T, "a_chu.mp4"))
step("SFX nhẹ", PY + [os.path.join(SK, r"editor-huy\scripts\am_nhe.py"), "place", os.path.join(T, "a_chu.mp4"), R(M["sfx"]), os.path.join(T, "b_sfx.mp4")],
     os.path.join(T, "b_sfx.mp4"))
nh = json.load(open(R(M["nhac"]), encoding="utf-8-sig")) if os.path.exists(R(M["nhac"])) else {}
f = nh.get("file")
f = R(f) if f else None
mus = [] if nh.get("tat") or not f or not os.path.exists(f) else ["--music", f, "--music-db", str(nh.get("db", -24))]
step("nhạc + chuẩn âm", PY + [os.path.join(SK, r"video-am-thanh\scripts\audio.py"), "master", os.path.join(T, "b_sfx.mp4"), os.path.join(T, "c_cuoi.mp4"),
                            "--preset", "none"] + mus, os.path.join(T, "c_cuoi.mp4"))
os.makedirs(os.path.dirname(out), exist_ok=True)
if os.path.exists(out):
    h = os.path.join(D, "_lich-su"); os.makedirs(h, exist_ok=True)
    shutil.copy2(out, os.path.join(h, datetime.datetime.now().strftime("ban-truoc-%Y%m%d-%H%M%S.mp4")))
    for old in sorted(x for x in os.listdir(h) if x.startswith("ban-truoc-"))[:-3]:  # giữ 3 bản gần nhất
        os.remove(os.path.join(h, old))
shutil.copy2(os.path.join(T, "c_cuoi.mp4"), out)
print("ĐÃ XUẤT ->", out, "OK" if clean(out) else "(CẢNH BÁO: file lỗi, xem lại)")
shutil.rmtree(T, ignore_errors=True)  # dọn file tạm (vài trăm MB)
for x in M.get("chep_them", []):  # bản sao ngoài thư mục (vd VIDEO-XUAT\ten.mp4)
    try:
        shutil.copy2(out, x); print("Chép thêm ->", x)
    except Exception as e:
        print("Không chép được", x, e)
