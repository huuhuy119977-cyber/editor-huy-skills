// Lệnh chung để dựng video giải thích: node "<thư mục skill>/engine/cli.mjs" <lệnh> <slug> [tham số]
// Video lưu ở <VIDEOS>/<slug>: biến môi trường TVGT_VIDEOS, mặc định ~/Videos/tao-video-giai-thich-noi-bat
//   where             in đường dẫn thư mục VIDEOS
//   new <slug>        tạo <VIDEOS>/<slug>/ với script.json + scenes.js mẫu
//   tts <slug>        giọng đọc + mốc từng từ → voice.mp3, scene-plan.json, captions.html, subtitles.srt
//   build <slug>      ghép <VIDEOS>/<slug>/dist/index.html
//   sfx <slug>        mở Chrome, xuất danh sách SFX (dist/sfx.json)
//   audio <slug>      tạo nhạc nền + SFX, trộn với giọng đọc → dist/audio-mix.mp3
//   render <slug>     xuất dist/video.mp4 (1080×1920, 30fps)
//   make <slug>       chạy lần lượt: tts → voicecheck → build → sfx → audio → render
//   preview <slug> [mốc giây,...|scenes]   chụp khung hình vào dist/prev/
//   shot <slug> <url> <tên> [selector]   chụp ảnh trang web thật → <VIDEOS>/<slug>/images/<tên>.jpg
//   check <slug>      kiểm tra chữ tràn/đè vùng phụ đề + chụp mỗi cảnh một ảnh
//   voicecheck <slug> [--nguong 0.85]   Whisper chép lại giọng đọc, đánh dấu cảnh nghe lệch kịch bản
//   script.json: "theme" (phong cách theo nội dung, xem engine/themes/README.md), "loudness" {"I":-14,"TP":-1.5}
import {execFileSync, spawnSync} from 'node:child_process';
import {copyFileSync, cpSync, existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync} from 'node:fs';
import {dirname, join, resolve} from 'node:path';
import {homedir} from 'node:os';
import {fileURLToPath} from 'node:url';
import {createRequire} from 'node:module';

// repo = thư mục skill (engine, assets, node_modules); video của người dùng nằm ngoài, ở VIDEOS
const here = dirname(fileURLToPath(import.meta.url)), repo = resolve(here, '..');
const VIDEOS = resolve(process.env.TVGT_VIDEOS || 'D:/EDIT VIDEO CLAUDE/VIDEO-XUAT/tao-video-giai-thich-noi-bat');
const require = createRequire(import.meta.url);
const [cmd, slug, ...rest] = process.argv.slice(2);
const proj = slug && join(VIDEOS, slug);
if (cmd && cmd !== 'where' && !existsSync(join(repo, 'node_modules/gsap'))) { console.error(`Chưa cài thư viện. Chạy setup của skill: ${join(repo, 'setup')}`); process.exit(1); }
const R = (...p) => readFileSync(join(...p), 'utf8');
const node = (script, ...a) => { const r = spawnSync(process.execPath, [script, ...a], {stdio: 'inherit', cwd: repo}); if (r.status) process.exit(r.status); };
const need = (f, hint) => { if (!existsSync(f)) { console.error(`Thiếu ${f}. ${hint}`); process.exit(1); } };

function build() {
  const script = JSON.parse(R(proj, 'script.json'));
  need(join(proj, 'assets/scene-plan.json'), `Chạy: npm run video -- tts ${slug}`);
  need(join(proj, 'scenes.js'), 'Viết hoạt cảnh B_[...] vào scenes.js');
  const dist = join(proj, 'dist'); mkdirSync(join(dist, 'images'), {recursive: true});
  copyFileSync(require.resolve('gsap/dist/gsap.min.js'), join(dist, 'gsap.min.js'));
  for (const f of ['assets/InterVariable.woff2', 'assets/tiktok-avatar.jpg', 'hyperframes.json']) copyFileSync(join(repo, f), join(dist, f.split('/').pop()));
  if (existsSync(join(proj, 'images'))) cpSync(join(proj, 'images'), join(dist, 'images'), {recursive: true});
  const plan = JSON.parse(R(proj, 'assets/scene-plan.json')).map(p => ({id: p.id, start: +p.start.toFixed(3), duration: +p.duration.toFixed(3)}));
  const last = plan.at(-1), total = +(last.start + last.duration).toFixed(2);
  const ticker = (script.ticker || (script.title || slug).toUpperCase() + ' + ').repeat(8);
  const meta = {bpm: script.music?.bpm || 126};
  // theme: phong cách hình ảnh chọn theo nội dung (script.json "theme"); không có = phong cách mặc định của engine
  const theme = script.theme && script.theme !== 'mac-dinh' ? script.theme : null, tdir = theme && join(here, 'themes', theme);
  if (theme && !existsSync(tdir)) { console.error(`Không có theme "${theme}" trong ${join(here, 'themes')}. Xem themes/README.md`); process.exit(1); }
  if (theme && existsSync(join(tdir, 'assets'))) cpSync(join(tdir, 'assets'), join(dist, 'theme'), {recursive: true});
  const css = R(here, 'style.css') + (theme && existsSync(join(tdir, 'theme.css')) ? '\n' + R(tdir, 'theme.css') : '');
  const tjs = theme && existsSync(join(tdir, 'theme.js')) ? R(tdir, 'theme.js') + '\n' : '';
  const js = R(here, 'lib-head.js') + '\n' + tjs + R(proj, 'scenes.js') + '\n' + R(here, 'lib-tail.js');
  const html = `<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920"><title>${(script.title || slug).replace(/</g, '&lt;')}</title>
<script src="gsap.min.js"></script><style>${css}</style></head><body>
<div id="stage" data-composition-id="main" data-width="1080" data-height="1920" data-start="0" data-duration="${total}">
<div id="bg"><div id="bgdots"></div><div id="bgdots2"></div></div>
<div id="brand"><img src="tiktok-avatar.jpg"><div><b>EDITOR HUY</b><span></span></div></div>
<div id="prog"><div id="progf"></div></div>
<div id="wipes"><div></div><div></div><div></div></div>
<div id="ticker"><span id="tk">${ticker}</span></div>
<div id="grain"></div>
${R(proj, 'captions.html')}
<audio id="voice" class="clip" data-start="0" data-duration="${total}" data-track-index="0" src="audio-mix.mp3"></audio>
</div>
<script>window.PLAN=${JSON.stringify(plan)};window.META=${JSON.stringify(meta)};</script>
<script>${js}</script></body></html>`;
  writeFileSync(join(dist, 'index.html'), html);
  console.log(`build xong: ${slug}/dist (${total}s, ${plan.length} cảnh, theme: ${theme || 'mac-dinh'})`);
}

function render() {
  const dist = join(proj, 'dist');
  need(join(dist, 'audio-mix.mp3'), `Chạy: npm run video -- audio ${slug}`);
  const bin = join(repo, 'node_modules/hyperframes/dist/cli.js');
  const r = spawnSync(process.execPath, [bin, 'render', dist, '--output', join(dist, 'video.mp4')], {stdio: 'inherit', cwd: repo});
  if (r.status) process.exit(r.status);
  const probe = execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate:format=duration', '-of', 'default=nw=1', join(dist, 'video.mp4')]).toString();
  console.log(probe.trim());
}

// kiểm giọng bằng Whisper (Python có faster-whisper: TVGT_PYTHON, mặc định "python" trong PATH); lỗi không chặn quy trình
function voicecheck(strict) {
  const py = process.env.TVGT_PYTHON || 'python';
  const r = spawnSync(py, ['-I', join(here, 'voicecheck.py'), proj, ...rest], {stdio: 'inherit'});
  if (r.status || r.error) { const m = 'Kiểm giọng không chạy được (cần Python có faster-whisper; đặt TVGT_PYTHON).'; if (strict) { console.error(m); process.exit(1); } else console.log(m + ' Bỏ qua.'); }
}

function scaffold() {
  if (!/^[a-z0-9-]+$/.test(slug || '')) { console.error('Slug chỉ gồm chữ thường, số, dấu gạch: ví dụ ten-chu-de'); process.exit(1); }
  if (existsSync(proj)) { console.error(`${proj} đã có. Chọn slug khác hoặc sửa trực tiếp.`); process.exit(1); }
  mkdirSync(join(proj, 'images'), {recursive: true});
  cpSync(join(here, 'template'), proj, {recursive: true});
  console.log(`Đã tạo ${proj} — sửa script.json (lời đọc) và scenes.js (hoạt cảnh), rồi chạy lệnh make ${slug}`);
}

switch (cmd) {
  case 'where': console.log(VIDEOS); break;
  case 'new': scaffold(); break;
  case 'shot': node(join(here, 'shot.mjs'), rest[0], join(proj, 'images', rest[1] + '.jpg'), ...rest.slice(2)); break;
  case 'tts': await (await import('./tts.mjs')).tts(proj); break;
  case 'build': build(); break;
  case 'sfx': node(join(here, 'preview.mjs'), proj); break;
  case 'audio': node(join(here, 'audio.cjs'), proj); break;
  case 'render': render(); break;
  case 'preview': node(join(here, 'preview.mjs'), proj, rest[0] || 'scenes'); break;
  case 'check': node(join(here, 'preview.mjs'), proj, 'scenes', '--check'); break;
  case 'voicecheck': voicecheck(true); break;
  case 'make':
    await (await import('./tts.mjs')).tts(proj); voicecheck(false); build();
    node(join(here, 'preview.mjs'), proj); node(join(here, 'audio.cjs'), proj); render(); break;
  default:
    console.log(readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').slice(0, 15).join('\n'));
}
