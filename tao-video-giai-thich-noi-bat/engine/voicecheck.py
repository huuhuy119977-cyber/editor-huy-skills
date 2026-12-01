"""Kiểm giọng đọc: Whisper chép lại assets/voice.mp3, so từng cảnh với voiceText trong scene-plan.json.
python -I voicecheck.py <thư mục video> [--model small] [--nguong 0.85]
Ghi assets/voicecheck.json, in bảng cảnh + từ nghe lệch. Cần Python có faster-whisper (máy này: TOOLS/Python312).
Đây là CÔNG CỤ SOÁT, không thay tai người: Whisper cũng nghe sai Hán-Việt/tên riêng. Cảnh bị đánh dấu = cần người nghe lại."""
import sys, os, json, re, unicodedata, difflib, argparse
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ap = argparse.ArgumentParser(); ap.add_argument("proj"); ap.add_argument("--model", default="small"); ap.add_argument("--nguong", type=float, default=0.85)
a = ap.parse_args()
assets = os.path.join(a.proj, "assets"); voice = os.path.join(assets, "voice.mp3")
plan = json.load(open(os.path.join(assets, "scene-plan.json"), encoding="utf-8"))
try:
    from faster_whisper import WhisperModel
except ImportError:
    sys.exit("Thiếu faster-whisper: chạy bằng Python có gói này (đặt TVGT_PYTHON) hoặc pip install faster-whisper")

def norm(s):
    s = unicodedata.normalize("NFC", s.lower())
    return [w for w in re.sub(r"[^\w\s]", " ", s).split() if w]

model = WhisperModel(a.model, device="cpu", compute_type="int8")
# Không đưa kịch bản làm initial_prompt: Whisper sẽ "nghe theo" kịch bản và che lỗi đọc.
segs, _ = model.transcribe(voice, language="vi", word_timestamps=True, vad_filter=False, beam_size=5)
heard = [(w.start, w.end, w.word) for s in segs for w in (s.words or [])]

rows, bad = [], 0
for p in plan:
    s, e = p["start"], p["start"] + p["duration"]
    got = norm(" ".join(w for (ws, we, w) in heard if (ws + we) / 2 >= s and (ws + we) / 2 < e))
    want = norm(p["voiceText"])
    sm = difflib.SequenceMatcher(None, want, got); score = sm.ratio()
    diff = [f"{' '.join(want[i1:i2]) or '∅'} → {' '.join(got[j1:j2]) or '∅'}" for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
    flag = score < a.nguong; bad += flag
    rows.append({"id": p["id"], "start": round(s, 2), "score": round(score, 3), "flag": flag, "diff": diff, "heard": " ".join(got)})
    print(f"{'⚠' if flag else '✓'} {p['id']:<18} {s:7.2f}s  khớp {score*100:5.1f}%" + (f"  | {'; '.join(diff[:4])}" if diff else ""))

json.dump({"model": a.model, "nguong": a.nguong, "scenes": rows}, open(os.path.join(assets, "voicecheck.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"\nKIỂM GIỌNG: {bad}/{len(rows)} cảnh dưới {a.nguong*100:.0f}% — nghe lại các cảnh ⚠ (chênh lệch có thể do Whisper nghe sai, không chắc là TTS đọc sai).")
