# Hướng dẫn viết kịch bản và lời đọc

## Cấu trúc (45–100 giây, 12–20 cảnh)

1. **Hook** (1 cảnh): lợi ích/kết quả lớn nhất, hoặc con số đã xác minh. Nói thẳng, không chào hỏi dài.
2. **Dành cho ai** (1 cảnh): người xem nhận ra mình trong đó (ví dụ "Anh em dùng Claude Code, Codex...").
3. **Nó là gì / giúp làm gì** (1–2 cảnh): một câu định vị, một câu phạm vi.
4. **Bằng chứng** (0–1 cảnh): stars/forks/người dùng/benchmark **chỉ khi đã xác minh** từ nguồn chính; ghi ngày trong `SOURCES.md`. Không có thì bỏ.
5. **Cơ chế & ví dụ** (6–12 cảnh): mỗi cảnh một ý, một hoạt cảnh riêng. Đi từ vấn đề → cách giải → ví dụ cụ thể.
6. **Cách dùng/cài đặt** (1–2 cảnh): lệnh đúng nguyên văn từ nguồn.
7. **Câu hỏi + CTA** (2 cảnh): một câu hỏi gợi bình luận, rồi cảnh `outro` ("Theo dõi Editor Huy để xem thêm video mới").

## Độ dài lời

- Giọng NamMinh đọc ≈ 2,7 từ/giây. Mục tiêu 10–22 từ mỗi cảnh (4–8 giây). Cảnh > 9 giây thì tách hoặc cắt.
- Cảnh ngắn nhất 3,2 giây (engine tự đệm); cảnh `outro` được cộng thêm `outroHold` (mặc định 2 giây) cuối video.
- Câu ngắn, chủ động, mỗi câu một ý. Mỗi `voiceText` có thể gồm nhiều câu; engine đọc từng câu riêng (tránh bị đọc thiếu cuối câu).
- Cắt lời để vừa thời lượng, **không** tăng tốc giọng.

## Viết để TTS đọc đúng (`voiceText`)

`voiceText` là chữ **để đọc**; phụ đề hiển thị chữ đúng chính tả kỹ thuật nhờ `captionMap` (thay theo cụm từ, ghép mốc thời gian của cả cụm).

| Muốn hiện | Viết trong `voiceText` | `captionMap` |
|---|---|---|
| AI | ây ai | `"ây ai": "AI"` |
| MCP | em xi pi | `"em xi pi": "MCP"` |
| API | ây pi ai | `"ây pi ai": "API"` |
| 286K stars | hai trăm tám mươi sáu nghìn stars | (không cần) |
| 24.000 | hai mươi bốn nghìn | |
| 12/10/2026 | ngày mười hai tháng mười năm hai nghìn không trăm hai mươi sáu | |
| 50% | năm mươi phần trăm | |
| v2 / 2.0 | vê hai / hai chấm không | |

Quy tắc:
- **Số, ngày, phần trăm, phiên bản luôn viết bằng chữ.** Hình trên màn hình vẫn dùng ký hiệu kỹ thuật (286K, 12/10/2026).
- Tên riêng tiếng Anh dễ đọc (Claude Code, Codex, GitHub, skills, stars, code, review) giữ nguyên. Từ viết tắt đọc theo chữ cái (AI, MCP, API, SQL, CLI...) thì viết phiên âm vào `voiceText` và thêm vào `captionMap`.
- Không đưa URL, đường dẫn, dòng lệnh vào lời đọc; nói bằng lời ("lệnh cài đặt nằm trong README") và để hình hiển thị lệnh.
- Mỗi lần thêm cụm phiên âm mới, thêm đúng cụm đó vào `captionMap`; nếu không phụ đề sẽ hiện chữ phiên âm.
- Dấu chấm/chấm than/chấm hỏi là chỗ ngắt nhịp và chỗ phụ đề đổi cụm; dùng có chủ ý.
- Nghi ngờ cách đọc một từ: tách nhỏ chữ cái hoặc đổi cách diễn đạt; **không khẳng định đã nghe** nếu chưa nghe thật. Có thể nhờ người dùng nghe `assets/voice.mp3`.

## Tính chính xác

- Mọi số liệu, tên tính năng, lệnh, phiên bản lấy từ nguồn chính (README, tài liệu, API), ghi vào `SOURCES.md`.
- Không có bằng chứng thì không viết "hot nhất", "nhiều người dùng nhất", "vừa ra mắt".
- Nếu nguồn mâu thuẫn, ưu tiên nguồn chính thức; nếu vẫn không chắc, bỏ chi tiết đó.

## `script.json` mẫu (rút gọn)

```json
{
  "title": "Matt Pocock Skills",
  "ticker": "AGENT SKILLS + TDD + CLAUDE CODE + ",
  "voice": {"name": "vi-VN-NamMinhNeural", "rate": "+0%", "pitch": "+0Hz"},
  "music": {"bpm": 126, "progression": "am-f-c-g"},
  "captionMap": {"ây ai": "AI"},
  "outroHold": 2,
  "scenes": [
    {"id": "intro-stars", "voiceText": "Bộ skills hơn hai trăm tám mươi sáu nghìn stars. Dùng ây ai code như kỹ sư thực thụ!"},
    {"id": "intro-audience", "voiceText": "Anh em dùng Claude Code, Codex hay GitHub Copilot để lập trình, nên nghía qua repo này."},
    {"id": "outro", "voiceText": "Theo dõi Editor Huy để xem thêm video mới."}
  ]
}
```
Trường tùy chọn mỗi cảnh: `minDuration` (giây, mặc định 3.2).
