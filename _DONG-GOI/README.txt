SKILLS-AI - 51 skill edit video AI (thuong hieu: Editor Huy)
Noi luu skill THAT (1 noi duy nhat): D:\EDIT VIDEO CLAUDE\SKILLS-AI. O C chi co lien ket (junction) vi Claude Code chi doc ~\.claude\skills.
zip\<ten>.zip: moi skill 1 file nen (DANH_SACH.txt: so tep, dung luong, SHA256). Nen lai: pack.ps1. Kiem tra: kiem_tra_skill.py.
CHUYEN SANG MAY KHAC: dung GOI DAY DU - dong-goi.ps1 (may cu, ~4 GB ra o ngoai) + cai-may-moi.ps1 (may moi). Xem HUONG-DAN-CHUYEN-MAY.txt.
(install.ps1 + zip\ cu chi gom phan chu cua skill, KHONG du de chay; giu lai de sao luu/so sanh.)
Dung: /video-dieu-phoi <video> - chu de, khung hinh, phong cach  (hoac goi thang bo-short-doc / bo-quang-cao / bo-cat-short / bo-youtube-dai / bo-giai-thich).
Quy tac: lam viec o D:\EDIT VIDEO CLAUDE\VIEC-DANG-LAM\<du-an>, file tam o ...\_tmp, xuat o ...\VIDEO-XUAT.
Font: D:\EDIT VIDEO CLAUDE\TU-LIEU\FONT\<ho-font>\ (chep vao roi chay video-minh-hoa-bo-cuc\scripts\font.py scan; ten ngan them o FONTS trong video-minh-hoa-bo-cuc\scripts\overlay.py: sf-black, sf-bold, ..., whispers, sunday). SF Pro la font Apple: kiem tra giay phep neu video thuong mai.
Bien moi truong nguoi dung: HF_HOME=D:\EDIT VIDEO CLAUDE\CACHE\huggingface (model Whisper o D, khong tai ve C). PATH nguoi dung co ffmpeg, node, Python312 (TOOLS\).
Ghi chu: dong_goi.py bo .venv (tao lai: skill noi bat can .venv + edge-tts==7.3.1). Zip nen lai ngay 2026-11-05, du 51 skill (reverse-engineer-anything chuyen sang SKILLS-KHAC; them effects + 21 skill cong dong).
Skill effects (51+8 hieu ung, claude-video-effects MIT + motion-studio-15): chay .venv\Scripts\python.exe custom\fx_vi.py (chu tieng Viet du dau). .venv khong nam trong zip: tao lai bang Python312 -m venv .venv + pip install -r requirements.txt (~350 MB).
Dot 7 - 21 skill cong dong (MIT/Apache, nguon trong NGUON.txt moi skill): explainer-studio, lemo-opuscar, animate, painted-animation, kinetic-reel, vocaloid-style-mv, animated-chart, milestone-reveal, title-sequence-3d, launch-video, motion-effects, vox-explainer, motionmaxxing, motion-broll, reference-to-motion, motion2code, motion-prompt, review-loop, sound-design, web-sims, brand-intake.
Engine dung chung da kem trong goi: D:\EDIT VIDEO CLAUDE\TOOLS\skill-repos (explainer-studio, claude-motion, lemo-opuscar).
Bien moi truong: PLAYWRIGHT_BROWSERS_PATH=D:\EDIT VIDEO CLAUDE\CACHE\ms-playwright; npm cache = D:\EDIT VIDEO CLAUDE\CACHE\npm.
Remotion (claude-motion): mien phi ca nhan/cong ty <=3 nguoi; lon hon can giay phep cong ty.
