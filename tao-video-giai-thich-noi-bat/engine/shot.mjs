// Chụp ảnh trang web thật để làm cảnh minh họa: node engine/shot.mjs <url> <file.jpg> [selector] [--full] [--width=1280] [--height=900] [--scroll=px]
import {chromium} from 'playwright-core';
import {existsSync, mkdirSync} from 'node:fs';
import {dirname, resolve} from 'node:path';

const args = process.argv.slice(2), flags = Object.fromEntries(args.filter(a => a.startsWith('--')).map(a => a.slice(2).split('=')));
const [url, out, selector] = args.filter(a => !a.startsWith('--'));
if (!url || !out) { console.error('Dùng: node engine/shot.mjs <url> <file.jpg> [selector] [--full] [--width=1280] [--height=900] [--scroll=px]'); process.exit(1); }
const chrome = [process.env.CHROME_PATH, 'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', process.env.LOCALAPPDATA && process.env.LOCALAPPDATA + '/Google/Chrome/Application/chrome.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find(p => p && existsSync(p));
if (!chrome) throw new Error('Không tìm thấy Chrome. Chạy setup của skill hoặc đặt biến môi trường CHROME_PATH tới Chrome.');
mkdirSync(dirname(resolve(out)), {recursive: true});
const b = await chromium.launch({executablePath: chrome});
const p = await b.newPage({viewport: {width: +(flags.width || 1280), height: +(flags.height || 900)}, deviceScaleFactor: 1});
const resp = await p.goto(url, {waitUntil: 'domcontentloaded', timeout: 45000});
if (!resp || resp.status() >= 400) { await b.close(); console.error(`Trang trả về mã ${resp ? resp.status() : 'không có'} (repo riêng tư/cần đăng nhập/sai link?). Không lưu ảnh.`); process.exit(2); }
await p.waitForTimeout(2500);
if (flags.scroll) { await p.evaluate(y => window.scrollTo(0, +y), flags.scroll); await p.waitForTimeout(500); }
if (selector) await p.locator(selector).first().screenshot({path: out, type: 'jpeg', quality: 88});
else await p.screenshot({path: out, type: 'jpeg', quality: 88, fullPage: 'full' in flags});
await b.close();
console.log('đã chụp', out);
