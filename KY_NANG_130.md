# Bản đồ 130 kỹ năng -> skill / công cụ (cập nhật 2026-11-04)
Chú giải: ✅ có công cụ chạy được, đã thử trên clip ngắn · 🟡 công cụ đơn giản/heuristic hoặc cần người duyệt · ❌ chưa có. Đây là đánh giá của em, chưa thử trên video thật dài, chưa nghe âm thanh bằng tai.

## I. Thu thập, footage, phân cảnh (✅10 · 🟡5)
1 ✅ thu thập video thô: video-thu-thap-phan-canh/ingest.py · 2 ✅ quản lý footage: video-footage-tu-tim index · 3 ✅ tự tìm footage: footage.py search/fetch (Wikimedia; Pexels/Pixabay nếu có khoá)
4 ✅ phân tích kịch bản: video-ke-hoach/plan2.py script · 5 ✅ phân cảnh: ingest.py · 6 ✅ shot list: plan.py breakdown · 7 🟡 storyboard (từ video thật; phác AI ❌) · 8 🟡 video tham khảo: plan.py reference
9 ✅ chấm footage: plan.py footage · 10 ✅ footage còn thiếu: plan2.py gaps · 11 ✅ timecode/EDL: plan.py breakdown · 12 🟡 sắp xếp trình tự (Claude + beatsheet) · 13 🟡 nội dung trọng tâm (từ khoá heuristic) · 14 ✅ kế hoạch B-roll: plan2.py broll · 15 🟡 bản quyền: plan2.py rights (không thay tư vấn pháp lý)

## II. Cắt ghép, dựng (✅15 · 🟡5)
16 🟡 timeline (pipeline + EDL, không có timeline đồ hoạ) · 17–19 ✅ cắt/ripple/jump cut: edit-video-toan-dien, bo-youtube-dai silence-cut · 20 ✅ J/L-cut: video-hieu-ung-nang-cao jlcut · 21 ✅ B-roll: footage.py insert · 22 🟡 đồng bộ hình-tiếng: pro.py sync
23 ✅ zoom: video-zoom-chuyen-canh · 24 ✅ crop/resize: export.py fmt · 25 ✅ bố cục: video-minh-hoa-bo-cuc · 26 ✅ chuyển cảnh: fx.py · 27 🟡 match on action: pro.py/match.py (gợi ý) · 28 🟡 match cut: pro.py matchcut (gợi ý)
29 ✅ lặp đoạn · 30 ✅ freeze · 31 ✅ ngược · 32 ✅ tốc độ · 33 ✅ speed ramp: adv.py · 34 🟡 multi-camera (2 máy): pro.py multicam · 35 ✅ reframe: edit-video-cao-cap/reframe.py

## III. Chữ, icon, bố cục (✅14 · 🟡1)
36–38 ✅ chữ/icon/ảnh: overlay.py · 39 🟡 ảnh minh hoạ (ảnh miễn phí; AI ❌) · 40 ✅ typography: lint.py · 41 ✅ phụ đề: edit-video-sub-va-hieu-ung/cao-cap · 42 ✅ lower third · 43 ✅ nhấn từ khoá · 44 ✅ callout · 45 ✅ mũi tên · 46 ✅ before/after · 47 ✅ split · 48 ✅ overlay · 49 ✅ PiP · 50 ✅ nhận diện thương hiệu: video-bo-nhan-dien

## IV. Motion, VFX (✅13 · 🟡7)
51 ✅ keyframe: anim.py keyframe · 52 🟡 motion graphics (explainer engine + anim.py) · 53 ✅ chữ động · 54 ✅ kinetic · 55 ✅ biểu đồ cột (đơn giản) · 56 ✅ thanh tiến trình · 57 ✅ số đếm
58 ✅ giả lập camera: cam.py · 59 🟡 parallax (còn quầng nhoè) · 60 ✅ pan/tilt · 61 ✅ motion blur · 62 🟡 tracking 2D: pro.py track · 63 ✅ mặt nạ: anim.py mask · 64 ✅ chroma key · 65 ✅ tách nền người (RVM) · 66 🟡 tách đối tượng (người) · 67 🟡 compositing (lớp ghép bằng overlay/PiP) · 68 🟡 bóng đổ · 69 ✅ logo animation · 70 🟡 VFX cơ bản (glitch, rung, tia sáng, grain, vignette)

## V. Âm thanh (✅14 · 🟡1)
71–77 ✅ khử ồn, EQ, nén, de-ess, tăng rõ giọng, cân âm lượng, ducking: video-am-thanh/audio.py · 78 ✅ nhạc nền (tự tạo + file của người dùng) · 79 ✅ beat sync: pro.py beats/snap · 80 ✅ SFX tự đặt: music.py sfx-auto · 81 🟡 foley (tổng hợp) · 82 ✅ voice-over: vo-clean · 83 ✅ crossfade · 84 ✅ phụ đề tự động · 85 ✅ sửa phụ đề: music.py srtfix

## VI. Màu, chất lượng (✅8 · 🟡2)
86 ✅ phơi sáng · 87 🟡 cân bằng trắng (auto, thế giới xám) · 88 ✅ HSL · 89 ✅ màu da + làm mịn chọn lọc · 90 ✅ color grading · 91 🟡 khớp màu (trung bình RGB) · 92–95 ✅ ổn định, làm nét, khử nhiễu, chống nhấp nháy: grade.py

## VII. AI (✅3 · 🟡4 · ❌5)
96–97 ✅ prompt ảnh/video: ai_tools.py prompts · 98 ❌ tạo ảnh AI · 99 ❌ tạo video AI (cần credit; anh chọn không nạp) · 100 ✅ giọng AI (Edge TTS) · 101 ❌ lip sync · 102 🟡 nhân vật nhất quán (khung prompt) · 103 ❌ bối cảnh AI · 104 ❌ xoá vật thể AI · 105 🟡 mở rộng khung (ảnh qua Adobe; video cần credit) · 106 🟡 storyboard (khung prompt) · 107 🟡 kiểm hình AI: ai_tools.py qc

## VIII. Marketing (✅8 · 🟡5)
108 ✅ hook · 109 🟡 kể chuyện bằng hình (hướng dẫn + beat sheet) · 110 ✅ nhịp · 111 ✅ giữ chân: retention.py · 112 🟡 dựng cảm xúc · 113 ✅ vấn đề-giải pháp: bo-quang-cao · 114 🟡 demo sản phẩm · 115 🟡 UGC · 116 🟡 social proof (chỉ dữ liệu thật) · 117 ✅ CTA · 118 ✅ A/B · 119 ✅ cutdown/cắt short · 120 ✅ theo số liệu: retention.py perf + beatsheet.py abtest

## IX. Xuất bản (✅4)
121 ✅ đa khung · 122 ✅ vùng an toàn · 123 ✅ SRT/mô tả/bàn giao · 124 ✅ tối ưu xuất theo nền tảng: platform.py

## X. Kiểm soát, quản lý (✅6)
125 ✅ QC: qc.py · 126 ✅ phiên bản: video-mau-template ver · 127 ✅ mẫu dựng: tpl.py · 128 ✅ tối ưu quy trình: short.py in thời gian từng bước · 129 ✅ phản hồi/sửa: tpl.py fb · 130 ✅ bàn giao: export.py handover / gt.py finish

**Tổng: ✅ 95 · 🟡 30 · ❌ 5.** ❌ = 98, 99, 101, 103, 104 (cần dịch vụ AI trả phí; anh chọn không nạp).