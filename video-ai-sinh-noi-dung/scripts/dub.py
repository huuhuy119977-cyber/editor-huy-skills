#!/usr/bin/env python
"""Lồng tiếng cho video KHÔNG có tiếng (hoặc muốn thay lời): kịch bản chữ -> giọng AI (Edge TTS, miễn phí) -> ghép vào video + words.json cho phụ đề.
  dub.py video.mp4 kichban.txt out.mp4 [--voice vi-VN-NamMinhNeural] [--rate -4%] [--pitch -2Hz] [--words words.json]
- Giọng đọc dài hơn video: giữ khung cuối đứng yên cho đủ lời (báo rõ, nên cắt lời hoặc thêm cảnh). Ngắn hơn: giữ nguyên độ dài video, phần cuối im.
- words.json (từng từ + mốc) lấy bằng faster-whisper trên chính giọng đọc -> dùng cho `short.py --captions` / `anim.py caption`.
Số, ngày, viết tắt nên viết bằng chữ trong kịch bản để đọc đúng (xem tao-video-giai-thich-noi-bat/references/narration-guide.md). Chưa nghe bằng tai: người dùng nghe lại.
"""
import argparse, json, os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SK = os.environ.get("SKILLS_AI") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
def dur(p): return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).stdout)

def venv_python():
    for p in (os.path.join(SK, "tao-video-giai-thich-noi-bat", ".venv", "Scripts", "python.exe"), os.path.join(SK, "tao-video-giai-thich-noi-bat", ".venv", "bin", "python")):
        if os.path.exists(p): return p
    return sys.executable

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("video"); ap.add_argument("script"); ap.add_argument("out")
    ap.add_argument("--voice", default="vi-VN-NamMinhNeural"); ap.add_argument("--rate", default="-4%"); ap.add_argument("--pitch", default="-2Hz"); ap.add_argument("--words")
    a = ap.parse_args(); text = open(a.script, encoding="utf-8-sig").read().strip(); text = " ".join(text.split())
    wt = os.environ.get("SKILLS_TMP", r"D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\_tmp"); os.makedirs(wt, exist_ok=True); mp3 = os.path.join(wt, "dub_voice.mp3")
    code = "import asyncio,edge_tts,sys;t,o,v,r,p=sys.argv[1:6];asyncio.run(edge_tts.Communicate(t,v,rate=r,pitch=p).save(o))"
    import re, time  # đọc từng CÂU (Edge TTS hay từ chối đoạn dài) rồi nối; mỗi câu thử lại vài lần
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]; parts = []
    for k, s in enumerate(sents):
        pp = os.path.join(wt, f"dub_s{k:02d}.mp3")
        for att in range(5):
            r = run([venv_python(), "-I", "-c", code, s, pp, a.voice, a.rate, a.pitch])
            if r.returncode == 0 and os.path.exists(pp) and os.path.getsize(pp) > 0: break
            time.sleep(1.5 * (att + 1))
        else: sys.exit(f"Edge TTS từ chối câu {k + 1}: '{s[:50]}' — viết lại câu đó rồi chạy lại. " + r.stderr[-200:])
        parts.append(pp)
    lst = os.path.join(wt, "dub_list.txt"); open(lst, "w", encoding="utf-8").write("\n".join("file '" + p.replace("\\", "/") + "'" for p in parts))
    r = run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:a", "libmp3lame", "-b:a", "192k", mp3])
    if r.returncode: sys.exit(r.stderr[-300:])
    for p in parts + [lst]: os.remove(p)
    vd, ad = dur(a.video), dur(mp3); print(f"Video {vd:.1f}s · lời {ad:.1f}s")
    if a.words:
        from faster_whisper import WhisperModel
        m = WhisperModel("small", device="cpu", compute_type="int8"); segs, _ = m.transcribe(mp3, language="vi", word_timestamps=True); words = []
        for s in segs:
            for w in (s.words or []): words.append({"text": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2), "prob": round(float(w.probability), 2)})
        sw = text.split()  # chữ hiển thị = đúng kịch bản (whisper nghe sai dấu/từ trên giọng máy), thời gian = từ whisper theo thứ tự
        if words and sw and abs(len(words) - len(sw)) / len(sw) < 0.25:
            idx = lambda i: min(len(words) - 1, int(i * len(words) / len(sw))); aligned = []
            for i, w in enumerate(sw):
                st = words[idx(i)]["start"]; en = words[idx(i + 1)]["start"] if i + 1 < len(sw) and idx(i + 1) != idx(i) else words[idx(i)]["end"]
                aligned.append({"text": w, "start": st, "end": max(en, st + 0.12)})
            words = aligned; print("Chữ phụ đề lấy theo kịch bản, mốc thời gian theo giọng đọc")
        else: print("⚠ số từ nghe được lệch kịch bản >25%: giữ chữ whisper (sửa bằng music.py srtfix)")
        json.dump(words, open(a.words, "w", encoding="utf-8"), ensure_ascii=False); print(f"{len(words)} từ -> {a.words}")
    if ad > vd + 0.1:
        print(f"⚠ lời dài hơn video {ad - vd:.1f}s: giữ khung cuối đứng yên cho đủ lời; nên rút lời hoặc thêm cảnh")
        vf = ["-vf", f"tpad=stop_mode=clone:stop_duration={ad - vd + 0.2:.2f}"]
    else: vf = []
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.video, "-i", mp3, "-map", "0:v", "-map", "1:a"] + vf + ["-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k",
          "-af", "apad,loudnorm=I=-14:TP=-1.5:LRA=11", "-t", f"{max(vd, ad + 0.2):.2f}", a.out]
    r = run(cmd)
    if r.returncode: sys.exit("ffmpeg lỗi:\n" + r.stderr[-800:])
    os.remove(mp3); print("Xong ->", a.out, f"({max(vd, ad):.1f}s, -14 LUFS)")

if __name__ == "__main__":
    main()
