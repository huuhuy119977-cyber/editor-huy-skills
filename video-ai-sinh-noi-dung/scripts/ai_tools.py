#!/usr/bin/env python
"""Công cụ cho nội dung AI: khung prompt nhất quán, giọng đọc AI (Edge TTS, miễn phí), kiểm lỗi hình AI.
  ai_tools.py prompts <scenes.json> --bible bible.json --out prompts.json [--need 1,3,5]   khung prompt ảnh/video theo từng cảnh
  ai_tools.py voice   "<văn bản>" out.mp3 [--voice vi-VN-NamMinhNeural] [--rate -4%] [--pitch -2Hz]
  ai_tools.py voices                                            liệt kê giọng tiếng Việt
  ai_tools.py qc      <ảnh|video> [--ref ảnh_nhân_vật]          kiểm lỗi: mờ, nháy/giật, mặt không ổn định, khung hình
bible.json: {"style":"...","character":"mô tả nhân vật cố định","palette":"...","negative":"...","aspect":"9:16","seed":123}
KHÔNG tự gọi dịch vụ tạo ảnh/video: dùng prompts.json rồi chạy qua dịch vụ đã kết nối SAU KHI người dùng đồng ý chi phí.
"""
import argparse, asyncio, json, os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SK = os.environ.get("SKILLS_AI") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def cmd_prompts(scenes_json, bible_json, out, need):
    sc = json.load(open(scenes_json, encoding="utf-8-sig"))["scenes"]; b = json.load(open(bible_json, encoding="utf-8-sig"))
    ids = {int(x) for x in need.split(",")} if need else {s["id"] for s in sc}
    char = b.get("character", ""); style = b.get("style", ""); neg = b.get("negative", "text, watermark, logo, extra fingers, deformed hands, blurry, low quality")
    items = []
    for s in sc:
        if s["id"] not in ids: continue
        items.append({"scene": s["id"], "duration": min(5, max(3, round(s["duration"]))), "voice_text": s["text"],
                      "subject_en": "<<VIẾT TIẾNG ANH: chủ thể + hành động + bối cảnh đúng ý câu nói>>",
                      "shot": "medium close-up", "camera_move": "slow push-in", "aspect": b.get("aspect", "9:16"),
                      "image_prompt": "", "video_prompt": ""})
    for it in items:  # prompt ghép: chủ thể riêng + khối nhân vật/phong cách GIỮ NGUYÊN mọi cảnh (nhất quán)
        it["_template_image"] = "{subject_en}, " + (f"{char}, " if char else "") + f"{style}, {b.get('palette', '')}, {{shot}}, aspect {it['aspect']}, high detail"
        it["_template_video"] = "{subject_en}, " + (f"{char}, " if char else "") + "{camera_move}, smooth natural motion, " + f"{style}, {it['duration']} seconds, aspect {it['aspect']}"
    json.dump({"bible": b, "negative": neg, "seed": b.get("seed"), "scenes": items}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(items)} cảnh -> {out}. Điền subject_en (tiếng Anh) rồi ghép template; giữ nguyên khối nhân vật/phong cách và seed để nhất quán.")

async def _voice(text, out, voice, rate, pitch):
    import edge_tts
    await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(out)

def venv_python():
    for p in (os.path.join(SK, "tao-video-giai-thich-noi-bat", ".venv", "Scripts", "python.exe"), os.path.join(SK, "tao-video-giai-thich-noi-bat", ".venv", "bin", "python")):
        if os.path.exists(p): return p
    return sys.executable

def cmd_voice(text, out, voice, rate, pitch):
    code = ("import asyncio,edge_tts,sys;t,o,v,r,p=sys.argv[1:6];asyncio.run(edge_tts.Communicate(t,v,rate=r,pitch=p).save(o))")
    for attempt in range(3):  # Edge TTS đôi khi từ chối ngẫu nhiên
        r = subprocess.run([venv_python(), "-I", "-c", code, text, out, voice, rate, pitch], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 0: print("Xong ->", out); return
    sys.exit("Edge TTS lỗi: " + r.stderr[-300:] + "\n(Cần internet và gói edge-tts; skill tao-video-giai-thich-noi-bat có sẵn .venv.)")

def cmd_voices():
    code = "import asyncio,edge_tts\nfor v in asyncio.run(edge_tts.list_voices()):\n    if v['Locale'].startswith('vi'): print(v['ShortName'],v['Gender'])"
    print(subprocess.run([venv_python(), "-I", "-c", code], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout)

def cmd_qc(path, ref):
    import cv2, numpy as np
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml"); flags = []
    cap = cv2.VideoCapture(path); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    w, h = int(cap.get(3)), int(cap.get(4)); frames = []
    idx = [0] if n <= 1 else sorted({int(n * k / 24) for k in range(24)})
    for i in idx:
        cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, fr = cap.read()
        if ok: frames.append(cv2.resize(fr, (480, int(480 * h / w))))
    cap.release()
    g = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]
    sharp = [cv2.Laplacian(x, cv2.CV_64F).var() for x in g]; luma = [x.mean() for x in g]
    faces = [len(cas.detectMultiScale(x, 1.1, 5, minSize=(40, 40))) for x in g]
    if np.median(sharp) < 60: flags.append("ảnh/video mờ (độ nét thấp)")
    if min(w, h) < 720: flags.append(f"độ phân giải thấp ({w}x{h})")
    if len(frames) > 3:
        d = [float(np.abs(g[i].astype(np.int16) - g[i - 1].astype(np.int16)).mean()) for i in range(1, len(g))]
        if max(d) > 3 * (np.median(d) + 1): flags.append("có bước nhảy đột ngột giữa các khung (giật/đổi cảnh bất thường/nhân vật biến dạng)")
        if np.std(luma) > 40: flags.append("độ sáng dao động mạnh (nháy)")
        fc = set(faces)
        if len(fc) > 1 and max(fc) - min(fc) >= 1: flags.append(f"số khuôn mặt thay đổi giữa các khung {sorted(fc)} (mặt biến mất/nhân đôi?)")
    if ref and os.path.exists(ref):
        a = cv2.calcHist([cv2.cvtColor(frames[0], cv2.COLOR_BGR2HSV)], [0, 1], None, [30, 32], [0, 180, 0, 256]); b_img = cv2.imread(ref)
        b = cv2.calcHist([cv2.cvtColor(cv2.resize(b_img, (480, 480)), cv2.COLOR_BGR2HSV)], [0, 1], None, [30, 32], [0, 180, 0, 256])
        cv2.normalize(a, a); cv2.normalize(b, b); sim = cv2.compareHist(a, b, cv2.HISTCMP_CORREL)
        print(f"Tương đồng tông màu với ảnh tham chiếu: {sim:.2f}");
        if sim < 0.3: flags.append("màu khác xa ảnh nhân vật/phong cách tham chiếu")
    print(f"{os.path.basename(path)}: {w}x{h}, {n} khung, nét~{np.median(sharp):.0f}, sáng~{np.mean(luma):.0f}, mặt~{int(np.median(faces))}")
    print("\n".join("⚠ " + f for f in flags) if flags else "Không thấy lỗi tự động rõ ràng.")
    print("Lưu ý: kiểm tay vẫn bắt buộc: bàn tay/ngón, chữ trong hình, vật thể biến dạng, logo lạ, mắt, độ nhất quán nhân vật giữa các cảnh (xem khung hình).")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="c", required=True)
    p = sp.add_parser("prompts"); p.add_argument("scenes"); p.add_argument("--bible", required=True); p.add_argument("--out", required=True); p.add_argument("--need")
    p = sp.add_parser("voice"); p.add_argument("text"); p.add_argument("out"); p.add_argument("--voice", default="vi-VN-NamMinhNeural")
    p.add_argument("--rate", default="-4%"); p.add_argument("--pitch", default="-2Hz")
    sp.add_parser("voices")
    p = sp.add_parser("qc"); p.add_argument("path"); p.add_argument("--ref")
    a = ap.parse_args()
    if a.c == "prompts": cmd_prompts(a.scenes, a.bible, a.out, a.need)
    elif a.c == "voice": cmd_voice(a.text, a.out, a.voice, a.rate, a.pitch)
    elif a.c == "voices": cmd_voices()
    else: cmd_qc(a.path, a.ref)

if __name__ == "__main__":
    main()
