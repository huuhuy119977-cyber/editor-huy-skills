# Dự phòng cho tts.mjs khi edge-tts-universal (JS) bị treo: dùng gói Python edge-tts.
# python -I engine/edge_tts_words.py <voice> <rate> <pitch> <out.mp3> <out.json>  (văn bản đọc từ stdin)
import asyncio, json, sys
import edge_tts

async def main():
    voice, rate, pitch, mp3, js = sys.argv[1:6]
    text = sys.stdin.buffer.read().decode('utf-8')
    # Dịch vụ Edge hiện không còn gửi WordBoundary (NoAudioReceived) → lấy SentenceBoundary rồi chia từ theo độ dài chữ.
    com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    cues = []
    with open(mp3, 'wb') as f:
        async for ch in com.stream():
            if ch['type'] == 'audio':
                f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                cues.append({'text': ch['text'], 'offset': ch['offset'], 'duration': ch['duration']})
            elif ch['type'] == 'SentenceBoundary':
                words = ch['text'].split()
                weights = [len(w) + 2 for w in words]
                total, acc = sum(weights) or 1, 0
                for w, wt in zip(words, weights):
                    cues.append({'text': w, 'offset': ch['offset'] + int(ch['duration'] * acc / total),
                                 'duration': int(ch['duration'] * wt / total)})
                    acc += wt
    # WordBoundary không kèm dấu câu; gắn lại dấu từ văn bản gốc để phụ đề ngắt cụm đúng chỗ
    low, pos = text.lower(), 0
    for c in cues:
        k = low.find(c['text'].lower(), pos)
        if k < 0:
            continue
        end = k + len(c['text'])
        while end < len(text) and text[end] in '.,!?;:':
            end += 1
        c['text'] = text[k:end]
        pos = end
    with open(js, 'w', encoding='utf-8') as f:
        json.dump(cues, f, ensure_ascii=False)

asyncio.run(main())
