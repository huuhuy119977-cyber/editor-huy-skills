// Bước 1 khi người dùng gửi file Camtasia ĐÃ CẮT MỘT PHẦN: ghép mic của các clip track-1 (cam+mic) theo thứ tự timeline.
// usage: node make_audio_from_cut_project.js <dự-án.tscproj> <thư-mục-media> <thư-mục-làm-việc>
// Ra: master_16k.wav + segments.json (masterStart <-> projStart). Không cần file thô gốc.
const fs = require('fs'), cp = require('child_process');
const [, , projPath, mediaDir, W] = process.argv;
const proj = JSON.parse(fs.readFileSync(projPath, 'utf8'));
const R = proj.editRate, bin = {};
proj.sourceBin.forEach(b => bin[b.id] = b.src);
const t1 = proj.timeline.sceneTrack.scenes[0].csml.tracks[1].medias;
fs.mkdirSync(W + '/audio_parts', { recursive: true });
let t = 0; const segs = [], list = [];
t1.forEach((c, i) => {
  const src = c.video ? c.video.src : c.src;
  const ms = c.mediaStart / R, dur = c.duration / R;
  const out = `${W}/audio_parts/p${String(i).padStart(3, '0')}.wav`;
  const r = cp.spawnSync('ffmpeg', ['-v', 'error', '-y', '-ss', String(ms), '-t', String(dur), '-i', `${mediaDir}/${bin[src]}`, '-map', '0:a:0', '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', out]);
  if (r.status !== 0) { console.log('fail', i, String(r.stderr)); process.exit(1); }
  segs.push({ i, src, srcName: bin[src], ms, dur, projStart: c.start / R, masterStart: +t.toFixed(3) });
  list.push(`file '${out}'`); t += dur;
});
fs.writeFileSync(W + '/audio_parts/list.txt', list.join('\n'));
fs.writeFileSync(W + '/segments.json', JSON.stringify(segs, null, 1));
const r = cp.spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', W + '/audio_parts/list.txt', '-c', 'copy', W + '/master_16k.wav']);
console.log('master s', t.toFixed(1), r.status, String(r.stderr));
