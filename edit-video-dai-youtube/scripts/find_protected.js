#!/usr/bin/env node
// Tìm ỨNG VIÊN "đoạn người dùng đã có sẵn" (demo / video minh họa / ảnh / slide chèn sẵn) trong .tscproj để GIỮ NGUYÊN.
// usage: node find_protected.js <dự-án.tscproj> [protected.json]
// In danh sách ứng viên (track, mốc timeline giây, nguồn, loại). Claude PHẢI xem lại (ảnh khung hình tại các mốc) rồi lưu
// protected.json = [[startSec, endSec, "ghi chú"], ...] (giây TRÊN TIMELINE file đang cắt). Nếu truyền đường dẫn thứ 2 thì ghi file đó.
// Heuristic: media KHÔNG phải bản ghi .trec (mp4/mov/png/jpg/gif/...) hoặc nằm trên track >= 2 (callout/slide người dùng chèn).
const fs = require('fs'), path = require('path');
const [, , inp, outp] = process.argv;
if (!inp) { console.error('usage: node find_protected.js in.tscproj [protected.json]'); process.exit(1); }
const proj = JSON.parse(fs.readFileSync(inp, 'utf8'));
const R = proj.editRate || 705600000, bin = {};
(proj.sourceBin || []).forEach(b => bin[b.id] = b.src);
const tracks = proj.timeline.sceneTrack.scenes[0].csml.tracks;
const cand = [];
tracks.forEach((tr, ti) => (tr.medias || []).forEach(m => {
  const v = m.video || m, srcId = v.src !== undefined ? v.src : m.src;
  const name = bin[srcId] || '';
  const isTrec = /\.trec$/i.test(name) || m._type === 'ScreenVMFile' || (m.video && m.video._type === 'ScreenVMFile');
  const kind = m._type + (m.video ? '/' + m.video._type : '');
  const onTop = ti >= 2;
  if (!isTrec || onTop) cand.push({ track: ti, start: +(m.start / R).toFixed(2), end: +((m.start + m.duration) / R).toFixed(2), src: name || '(không rõ)', kind, why: !isTrec ? 'không phải bản ghi .trec' : 'track >= 2 (chèn sẵn)' });
}));
cand.sort((a, b) => a.start - b.start);
console.log(JSON.stringify(cand, null, 1));
if (outp) fs.writeFileSync(outp, JSON.stringify(cand.map(c => [c.start, c.end, `${c.src} (track ${c.track})`]), null, 1));
console.error(`${cand.length} ứng viên. Xem ảnh khung hình để xác nhận; sửa/xóa dòng không phải demo trước khi dùng cho cut_tscproj.js`);
