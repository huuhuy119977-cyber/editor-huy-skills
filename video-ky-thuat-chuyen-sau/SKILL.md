---
name: video-ky-thuat-chuyen-sau
description: Kỹ thuật dựng chuyên sâu - gắn chữ/icon/mũi tên BÁM THEO vật thể hoặc khuôn mặt chuyển động (tracking), đồng bộ và tự chuyển góc máy cho video nhiều camera (multi-camera, đồng bộ bằng âm thanh), nhịp nhạc (BPM, beat) và dời mốc zoom/chuyển cảnh vào đúng beat (beat sync), chữ động theo từng cụm lời nói (kinetic typography), gợi ý cặp cảnh nối match cut. Dùng khi người dùng nói "chữ bám theo mặt/vật", "gắn mũi tên theo đối tượng", "nhiều camera", "đồng bộ 2 máy quay", "chuyển góc theo người nói", "cắt theo nhịp nhạc", "beat sync", "chữ chạy theo lời nói", "match cut".
---

# Kỹ thuật chuyên sâu

Script `scripts/pro.py` (Python 3.12, OpenCV, numpy, Pillow, ffmpeg). Làm việc và file tạm trên ổ D (`$env:TMP`/`TEMP` = `D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\_tmp`).

```bash
P="D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-ky-thuat-chuyen-sau/scripts/pro.py"
python -I $P track    in.mp4 out.mp4 --bbox x,y,w,h --t0 3 --t1 9 (--text "…"|--emoji 🔥|--arrow down) [--dx 0 --dy -280]
python -I $P sync     camA.mp4 camB.mp4
python -I $P multicam camA.mp4 camB.mp4 out.mp4 [--offset s] [--min-shot 2.5] [--audio a|b|mix]
python -I $P beats    nhac.mp3|video [--out beats.json]
python -I $P snap     plan_fx.json beats.json plan_snap.json [--tol 0.3]
python -I $P kinetic  words.json items.json [--group 3] [--style bold]
python -I $P matchcut video.mp4 scenes.json [--top 6]
```

## Từng kỹ thuật
- **Tracking (`track`)**: chọn `--bbox` quanh vật/mặt ở khung `--t0` (lấy toạ độ mặt bằng dò mặt Haar hoặc xem khung bằng mắt), chương trình bám điểm đặc trưng (optical flow) rồi vẽ đồ hoạ theo vị trí đã làm mượt; `--dx/--dy` lệch đồ hoạ so với vật (dy âm = phía trên). Đã thử: nhãn bám đầu người nói 6 giây. **Giới hạn:** vật bị che/quay mạnh/ra khỏi khung làm đồ hoạ trôi; vật có ít chi tiết bám kém; không bám xoay/phóng to. Luôn xem ≥4 khung.
- **Multi-camera (`sync` + `multicam`)**: đồng bộ hai clip bằng tương quan âm thanh (cần có tiếng chung: vỗ tay, nói chung). Quy ước `B(t) = A(t) + offset`. `multicam` chọn góc theo micro nào to hơn (hysteresis, shot tối thiểu `--min-shot`), cắt ghép hai hình về cùng khung của A. Đã thử trên clip tự dựng: offset −2,5 s đúng, phủ đúng vùng chồng. **Giới hạn:** chọn góc theo âm lượng, không biết ai đang được nhìn: xem lại; chỉ hai camera; không tự cân màu giữa hai máy (dùng `video-mau-chat-luong` chạy cùng preset trên cả hai trước).
- **Beat sync (`beats` + `snap`)**: ước lượng BPM và mốc beat từ nhạc nền; `snap` dời `zooms/transitions/cuts` của `video-zoom-chuyen-canh` vào beat gần nhất (≤0.3s). Chỉ hiệu quả với nhạc có nhịp rõ; với giọng nói sẽ báo beat giả (đã thử: ra "107 BPM" trên tiếng nói: đừng tin) — chạy trên file nhạc.
- **Kinetic typography (`kinetic`)**: biến `words.json` (phiên âm) thành `items.json` chữ theo từng cụm 2–3 từ đúng lúc nói, dùng với `video-minh-hoa-bo-cuc render`. Mỗi cụm là một đầu vào ffmpeg nên video >60 s nên chia đoạn; muốn sub cả video dùng `edit-video-sub-va-hieu-ung` (karaoke) hoặc `edit-video-cao-cap`.
- **Match cut (`matchcut`)**: chấm điểm cặp cuối-cảnh→đầu-cảnh theo màu + đường nét. Chỉ **gợi ý** để người dùng duyệt (match cut hay cần hành động/hình dạng/ý nghĩa tiếp nối); video một người nói một bối cảnh sẽ điểm cao do cùng nền.

## Quy tắc
- Làm sau khi cắt ghép xong, trước khi phủ chữ cuối; tracking/multicam đổi hình nên làm trước zoom/chữ tĩnh.
- Chữ bám vật phải đọc được và không che mặt; dùng ngắn (2–5 s), không bám nhiều vật cùng lúc.
- Em không có parallax 2.5D, motion blur theo vật, motion tracking 3D, hay tracking theo mặt qua nhiều người: nói rõ nếu được yêu cầu.
- Báo kết quả kèm khung hình đã xem; **chưa nghe bằng tai** (multicam: chỗ chuyển góc).

## Match on action (match.py)
```bash
python -I "D:/EDIT VIDEO CLAUDE/SKILLS-AI/video-ky-thuat-chuyen-sau/scripts/match.py" action video.mp4 scenes.json [--top 6]
```
So hướng + tốc độ chuyển động (luồng quang học) giữa cuối cảnh A và đầu cảnh B; điểm cao = chuyển động tiếp nối. Cảnh người nói đứng yên sẽ ít cặp đủ chuyển động. **Chỉ gợi ý**: người dùng duyệt bằng mắt (hành động có thật tiếp nối không). Chữ động từng từ không cần sinh items: dùng `video-vfx-nang-cao anim.py kinetic`.
