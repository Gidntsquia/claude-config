// Phone picture of a page: full-page PNG at 390 css px wide, device scale 2 (780 px wide), as tall as the content, split
// into numbered parts when the page is taller than one phone screen (844 css px = 1688 px tall); no part is ever over
// 780x1688, and a part ends between text lines, table rows and pictures, not through one. <out-base>.cuts.json holds
// the page's height, the places a picture of it may end, and the parts (css px; phone-cuts.js measures them).
//   node phone-shot.mjs <out-base> <url>        -> <out-base>.png, or <out-base>-p1.png, -p2.png ... ; prints "png <path> WxH" per part
// Playwright is found like report-writer/cards.mjs: PLAYWRIGHT_DIR, ./node_modules/playwright, then the two known installs.
import { createRequire } from 'node:module';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

const [base, url] = process.argv.slice(2);
if (!base || !url) { console.error('usage: node phone-shot.mjs <out-base> <url>'); process.exit(2); }
const candidates = [process.env.PLAYWRIGHT_DIR, resolve(process.cwd(), 'node_modules/playwright'),
  `${process.env.HOME}/files/workout-visualizer/node_modules/playwright`, `${process.env.HOME}/files/pogo-gbl-team-generator/node_modules/playwright`].filter(Boolean);
const pwDir = candidates.find((d) => existsSync(d));
if (!pwDir) { console.error(`phone-shot.mjs: playwright not found (tried ${candidates.join(', ')}); set PLAYWRIGHT_DIR`); process.exit(1); }
const { chromium } = createRequire(import.meta.url)(pwDir);
const W = 390, SCREEN = 844, SCALE = +(process.env.PHONE_SCALE ?? 2);

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: W, height: SCREEN }, deviceScaleFactor: SCALE });
await page.goto(url, { waitUntil: 'load', timeout: 60000 });
await page.waitForTimeout(+(process.env.PHONE_SETTLE_MS ?? 500));
// what the page holds: its height, where a picture may end without slicing a line, and the parts (phone-cuts.js)
const m = JSON.parse(await page.evaluate(readFileSync(new URL('./phone-cuts.js', import.meta.url), 'utf8')));
const size = (p) => { const b = readFileSync(p); return `${b.readUInt32BE(16)}x${b.readUInt32BE(20)}`; };
writeFileSync(`${base}.cuts.json`, JSON.stringify(m) + '\n');
if (m.parts.length === 1 && m.height <= SCREEN) {
  const out = `${base}.png`;
  await page.setViewportSize({ width: W, height: Math.max(120, m.height) });  // short content: no blank tail
  await page.screenshot({ path: out, fullPage: true });
  console.log(`png ${out} ${size(out)}`);
} else {
  let n = 0;
  for (const [y, end] of m.parts) {
    const out = `${base}-p${++n}.png`;
    await page.screenshot({ path: out, fullPage: true, clip: { x: 0, y, width: W, height: end - y } });
    console.log(`png ${out} ${size(out)}`);
  }
}
await browser.close();
