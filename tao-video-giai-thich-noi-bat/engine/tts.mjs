// Giọng đọc Edge TTS (miễn phí) + mốc thời gian từng từ → voice.mp3, scene-plan.json, captions.html, subtitles.srt
// Dùng qua: npm run video -- tts <slug>
import {EdgeTTS} from 'edge-tts-universal';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {existsSync, mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';

const SR = 44100, SENT_GAP = 0.06, SCENE_TAIL = 0.04;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ff = (...a) => execFileSync('ffmpeg', ['-v', 'error', '-y', ...a]);
const dur = f => +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString().trim();
const norm = s => s.toLowerCase().normalize('NFC').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

// edge-tts-universal có lúc treo không trả lời; khi đó chuyển hẳn sang gói Python edge-tts (pip install edge-tts).
let usePy = false;
const withTimeout = (p, ms) => Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error('Edge TTS (JS) không phản hồi')), ms))]);
function synthPy(text, voice, mp3) {
  const js = mp3.replace(/\.mp3$/, '.py.json');
  const args = ['-I', join(import.meta.dirname, 'edge_tts_words.py'), voice.name, voice.rate, voice.pitch, mp3, js];
  let err;
  const venv = join(import.meta.dirname, '..', '.venv');   // setup tạo môi trường Python riêng cho skill
  for (const py of [process.env.PYTHON, join(venv, 'Scripts', 'python.exe'), join(venv, 'bin', 'python')].filter(p => p && existsSync(p)).concat(['python', 'python3', 'py'])) {
    try { execFileSync(py, args, {input: text, timeout: 60000, stdio: ['pipe', 'ignore', 'pipe']}); err = null; break; }
    catch (e) { err = e; if (e.code !== 'ENOENT') break; }   // chỉ thử tên khác khi không tìm thấy lệnh
  }
  if (err) throw new Error('Gói Python edge-tts lỗi hoặc chưa cài (chạy setup của skill): ' + (err.stderr?.toString().trim().split('\n').at(-1) || err.message));
  return {buf: readFileSync(mp3), cues: JSON.parse(readFileSync(js, 'utf8'))};
}
async function synthJs(text, voice) {
  const r = await withTimeout(new EdgeTTS(text, voice.name, {rate: voice.rate, pitch: voice.pitch, volume: '+0%'}).synthesize(), 20000);
  return {buf: Buffer.from(await r.audio.arrayBuffer()), cues: r.subtitle || []};
}

async function synth(text, voice, mp3) {
  const delays = [1000, 2000, 4000];
  for (let attempt = 0; ; attempt++) {
    try {
      let res;
      if (!usePy) { try { res = await synthJs(text, voice); } catch (e) { if (!/không phản hồi/.test(e.message)) throw e; usePy = true; console.log('Edge TTS (JS) treo → dùng gói Python edge-tts'); } }
      if (usePy) res = synthPy(text, voice, mp3);
      const {buf, cues} = res;
      if (!buf.length) throw new Error('Edge TTS trả về âm thanh rỗng');
      const tail = norm(text).split(' ').slice(-3).join(' ');
      if (cues.length && !norm(cues.map(c => c.text).join(' ')).endsWith(tail)) throw new Error('Edge TTS đọc thiếu cuối câu');
      writeFileSync(mp3, buf);
      return cues.map(c => ({text: c.text, start: c.offset / 1e7, end: (c.offset + c.duration) / 1e7}));
    } catch (e) {
      if (attempt >= delays.length) throw new Error(`TTS lỗi với câu: "${text}" — ${e.message}`);
      await sleep(delays[attempt]);
    }
  }
}

function applyCaptionMap(words, map) {
  const entries = Object.entries(map || {}).map(([from, to]) => [norm(from).split(' '), to]).sort((a, b) => b[0].length - a[0].length);
  const out = [];
  for (let i = 0; i < words.length; i++) {
    let hit = null;
    for (const [seq, to] of entries) {
      if (seq.every((w, k) => words[i + k] && norm(words[i + k].text) === w)) { hit = [seq, to]; break; }
    }
    if (hit) {
      const last = words[i + hit[0].length - 1];
      out.push({text: hit[1] + (last.text.match(/[.,!?;:]+$/)?.[0] || ''), start: words[i].start, end: last.end});
      i += hit[0].length - 1;
    } else out.push({...words[i]});
  }
  return out;
}

// Cụm phụ đề ngắn: ngắt ở dấu câu, nghỉ >0,45s, 6 từ hoặc 38 ký tự.
function groups(words) {
  const res = []; let g = [];
  for (const w of words) {
    if (g.length && (g.length >= 6 || [...g, w].map(x => x.text).join(' ').length > 38 || w.start - g.at(-1).end > .45)) { res.push(g); g = []; }
    g.push(w);
    if (/[.!?,;:]$/.test(w.text)) { res.push(g); g = []; }
  }
  if (g.length) res.push(g);
  return res;
}

const srtTime = t => { const ms = Math.round(t * 1000); const p = (n, l = 2) => String(n).padStart(l, '0'); return `${p(Math.floor(ms / 3600000))}:${p(Math.floor(ms / 60000) % 60)}:${p(Math.floor(ms / 1000) % 60)},${p(ms % 1000, 3)}`; };

export async function tts(proj) {
  const script = JSON.parse(readFileSync(join(proj, 'script.json'), 'utf8'));
  const voice = {name: 'vi-VN-NamMinhNeural', rate: '+0%', pitch: '+0Hz', ...script.voice};
  const cache = join(proj, 'voice'), assets = join(proj, 'assets');
  mkdirSync(cache, {recursive: true}); mkdirSync(assets, {recursive: true});

  const silence = len => { const f = join(cache, `sil-${Math.round(len * 1000)}.wav`); if (!existsSync(f)) ff('-f', 'lavfi', '-i', `anullsrc=r=${SR}:cl=mono`, '-t', String(len), f); return f; };
  const toWav = (mp3, wav) => ff('-i', mp3, '-ar', String(SR), '-ac', '1', wav);

  const plan = [], allWords = [], pieces = [];
  let cursor = 0;
  for (const [idx, sc] of script.scenes.entries()) {
    if (!sc.id || !sc.voiceText) throw new Error(`Cảnh #${idx + 1} thiếu id hoặc voiceText`);
    const sentences = sc.voiceText.trim().split(/(?<=[.!?])\s+/u).filter(Boolean);
    const scenePieces = []; let local = 0; const words = [];
    for (const [k, s] of sentences.entries()) {
      const key = createHash('sha1').update(JSON.stringify([voice, s])).digest('hex').slice(0, 12);
      const mp3 = join(cache, key + '.mp3'), wav = join(cache, key + '.wav'), js = join(cache, key + '.json');
      let cues;
      if (existsSync(mp3) && existsSync(js)) cues = JSON.parse(readFileSync(js, 'utf8'));
      else { cues = await synth(s, voice, mp3); writeFileSync(js, JSON.stringify(cues)); }
      if (!existsSync(wav)) toWav(mp3, wav);
      const d = dur(wav);
      cues.forEach(c => words.push({text: c.text, start: local + c.start, end: Math.min(local + d, local + c.end)}));
      scenePieces.push(wav); local += d;
      if (k < sentences.length - 1) { scenePieces.push(silence(SENT_GAP)); local += SENT_GAP; }
    }
    local += SCENE_TAIL; scenePieces.push(silence(SCENE_TAIL));
    const minD = sc.minDuration ?? 3.2;
    if (local < minD) { const pad = +(minD - local).toFixed(3); scenePieces.push(silence(pad)); local += pad; }
    if (idx === script.scenes.length - 1) { const hold = script.outroHold ?? 2; scenePieces.push(silence(hold)); local += hold; }
    plan.push({id: sc.id, start: +cursor.toFixed(3), duration: +local.toFixed(3), voiceText: sc.voiceText});
    words.forEach(w => allWords.push({scene: sc.id, text: w.text, start: cursor + w.start, end: cursor + w.end}));
    pieces.push(...scenePieces); cursor += local;
  }

  const list = join(cache, 'concat.txt');
  writeFileSync(list, pieces.map(p => `file '${p.replace(/\\/g, '/')}'`).join('\n'));
  ff('-f', 'concat', '-safe', '0', '-i', list, '-c:a', 'libmp3lame', '-b:a', '192k', '-ar', String(SR), join(assets, 'voice.mp3'));
  writeFileSync(join(assets, 'scene-plan.json'), JSON.stringify(plan, null, 1));

  // phụ đề: thứ tự từ giữ nguyên, chỉ đổi cách viết (captionMap) và ghép mốc thời gian
  let html = '', srt = '', n = 0;
  for (const sc of plan) {
    const ws = applyCaptionMap(allWords.filter(w => w.scene === sc.id), script.captionMap);
    groups(ws).forEach((g, k, all) => {
      const s = g[0].start, e = k < all.length - 1 ? all[k + 1][0].start : g.at(-1).end;
      html += `<div id="caption-${sc.id}-${k}" class="caption clip" data-start="${s.toFixed(3)}" data-duration="${(e - s).toFixed(3)}" data-track-index="10"><div class="caption-copy">` +
        g.map(w => `<span class="caption-word" data-word-start="${w.start.toFixed(3)}" data-word-end="${w.end.toFixed(3)}">${esc(w.text)}</span>`).join(' ') + '</div></div>\n';
      srt += `${++n}\n${srtTime(s)} --> ${srtTime(g.at(-1).end)}\n${g.map(w => w.text).join(' ')}\n\n`;
    });
  }
  writeFileSync(join(proj, 'captions.html'), html);
  writeFileSync(join(proj, 'subtitles.srt'), srt);
  writeFileSync(join(proj, 'narration.txt'), plan.map((p, i) => `${i + 1}. [${p.id}] ${p.voiceText}`).join('\n') + '\n');
  const total = plan.at(-1).start + plan.at(-1).duration;
  console.log(`TTS xong: ${plan.length} cảnh, ${total.toFixed(1)}s`);
  plan.forEach(p => console.log(`  ${p.id.padEnd(18)} ${p.start.toFixed(2).padStart(6)}s  +${p.duration.toFixed(2)}s${p.duration > 9 ? '  ⚠ dài, nên cắt lời' : ''}`));
  return plan;
}
