#!/usr/bin/env node
// Stage 1 tool: ripple-delete time ranges in a Camtasia .tscproj (JSON) and write a NEW project file.
// usage: node cut_tscproj.js <in.tscproj> <cuts.json> <out.tscproj> [protected.json]
//   protected.json (tùy chọn) = [[startSec,endSec,note],...] đoạn demo/video minh họa có sẵn → KHÔNG ĐƯỢC cắt (cắt chạm vào sẽ bị bỏ/thu nhỏ)
//   cuts.json = [[startSec,endSec,...], ...]  in PROJECT TIMELINE seconds (extra fields ignored)
// Only cuts. Never touches gain/cursor/effects. Original file is never modified.
const fs = require('fs');
const [, , inp, cutsPath, outp, protPath] = process.argv;
if (!inp || !cutsPath || !outp) { console.error('usage: node cut_tscproj.js in.tscproj cuts.json out.tscproj'); process.exit(1); }
if (require('path').resolve(inp) === require('path').resolve(outp)) { console.error('refusing to overwrite input'); process.exit(1); }

const proj = JSON.parse(fs.readFileSync(inp, 'utf8'));
const R = proj.editRate || 705600000;                 // ticks per second
const FPS = proj.videoFormatFrameRate || 30;
const FR = Math.round(R / FPS);                       // ticks per frame
const snap = t => Math.round(t / FR) * FR;

// ---- removal ranges (ticks), merged, frame-snapped
let cuts = JSON.parse(fs.readFileSync(cutsPath, 'utf8')).map(c => [snap(c[0] * R), snap(c[1] * R)]).filter(c => c[1] > c[0]);
if (protPath) { // giữ nguyên đoạn demo/minh họa có sẵn: trừ vùng bảo vệ khỏi mọi đoạn cắt
  const prot = JSON.parse(fs.readFileSync(protPath, 'utf8')).map(p => [snap(p[0] * R), snap(p[1] * R)]).filter(p => p[1] > p[0]);
  let skipped = 0;
  cuts = cuts.flatMap(c => { let parts = [c]; for (const [pa, pb] of prot) parts = parts.flatMap(([a, b]) => (b <= pa || a >= pb) ? [[a, b]] : [[a, Math.min(b, pa)], [Math.max(a, pb), b]].filter(x => x[1] > x[0])); if (parts.length !== 1 || parts[0][0] !== c[0] || parts[0][1] !== c[1]) skipped++; return parts; });
  console.error(`protected: ${prot.length} vùng; ${skipped} đoạn cắt bị thu nhỏ/bỏ để không chạm demo`);
}
cuts.sort((a, b) => a[0] - b[0]);
const merged = [];
for (const c of cuts) {
  if (merged.length && c[0] <= merged[merged.length - 1][1]) merged[merged.length - 1][1] = Math.max(merged[merged.length - 1][1], c[1]);
  else merged.push([...c]);
}
cuts = merged;
// newT(t): timeline position after ripple
function newT(t) { let rem = 0; for (const [a, b] of cuts) { if (t >= b) rem += b - a; else if (t > a) rem += t - a; else break; } return t - rem; }
// kept intervals of [s,e)
function kept(s, e) {
  const out = []; let cur = s;
  for (const [a, b] of cuts) { if (b <= cur) continue; if (a >= e) break; if (a > cur) out.push([cur, Math.min(a, e)]); cur = Math.max(cur, b); if (cur >= e) break; }
  if (cur < e) out.push([cur, e]);
  return out.filter(k => k[1] - k[0] >= FR);          // drop sub-frame crumbs
}

// ---- ids
let nextId = 0;
(function scan(o) { if (o && typeof o === 'object') { if (typeof o.id === 'number' && o.id > nextId) nextId = o.id; for (const k in o) scan(o[k]); } })(proj);
const newId = () => ++nextId;
function reId(o) { // give every nested object with numeric id a fresh id (deep clone first)
  if (o && typeof o === 'object') { if (typeof o.id === 'number') o.id = newId(); for (const k in o) reId(o[k]); }
  return o;
}

const MEDIA = new Set(['UnifiedMedia', 'VMFile', 'AMFile', 'ScreenVMFile', 'IMFile', 'LMFile', 'ScreenIMFile']);
const warn = [];
let stats = { pieces: 0, dropped: 0, opaque: 0 };

function setTiming(o, start, dur, mediaStart, scalar) {
  o.start = start; o.duration = dur;
  if (o.mediaStart !== undefined) o.mediaStart = mediaStart;
  if (o.mediaDuration !== undefined) o.mediaDuration = Math.round(dur * (scalar || 1));
}

function slice(m, s, e) {
  const scalar = m.scalar || 1;
  const outs = [];
  for (const [p0, p1] of kept(s, e)) {
    const c = reId(JSON.parse(JSON.stringify(m)));
    const ms = (m.mediaStart || 0) + Math.round((p0 - s) * scalar);
    setTiming(c, newT(p0), p1 - p0, ms, scalar);
    for (const ch of ['video', 'audio']) if (c[ch]) setTiming(c[ch], newT(p0), p1 - p0, ((m[ch] && m[ch].mediaStart) || m.mediaStart || 0) + Math.round((p0 - s) * scalar), (m[ch] && m[ch].scalar) || scalar);
    if (m.video && m.video.animationTracks && Object.keys(m.video.animationTracks).length) warn.push(`keyframed animationTracks on media ${m.id} were copied unsliced`);
    outs.push(c); stats.pieces++;
  }
  if (!outs.length) stats.dropped++;
  return outs;
}

const tracks = proj.timeline.sceneTrack.scenes[0].csml.tracks;
let before = 0, after = 0;
for (const tr of tracks) {
  const out = [];
  for (const m of tr.medias || []) {
    const s = m.start, e = m.start + m.duration;
    before = Math.max(before, e);
    if (MEDIA.has(m._type)) out.push(...slice(m, s, e));
    else { // groups / callouts / unknown: keep, shrink by removed overlap, shift
      const k = kept(s, e);
      if (!k.length) { stats.dropped++; continue; }
      const c = JSON.parse(JSON.stringify(m)); const total = k.reduce((a, x) => a + x[1] - x[0], 0);
      c.start = newT(k[0][0]); c.duration = total; stats.opaque++;
      if (total !== m.duration) warn.push(`opaque ${m._type} id ${m.id} was shortened (kept sub-ranges merged)`);
      out.push(c);
    }
  }
  out.sort((a, b) => a.start - b.start);
  tr.medias = out;
  if (tr.transitions && tr.transitions.length) { warn.push(`track ${tr.trackIndex}: transitions dropped`); tr.transitions = []; }
  for (const m of out) after = Math.max(after, m.start + m.duration);
}
fs.writeFileSync(outp, JSON.stringify(proj));
const removed = cuts.reduce((a, c) => a + c[1] - c[0], 0);
console.log(JSON.stringify({ out: outp, cuts: cuts.length, removedSec: +(removed / R).toFixed(2), beforeSec: +(before / R).toFixed(2), afterSec: +(after / R).toFixed(2), pieces: stats.pieces, dropped: stats.dropped, opaque: stats.opaque, warnings: [...new Set(warn)].slice(0, 10) }));
