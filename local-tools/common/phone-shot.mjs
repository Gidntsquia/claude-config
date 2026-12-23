// Phone picture of a page: full-page PNG at 390 css px wide, device scale 2 (780 px wide), as tall as the content, split
// into numbered parts when the page is taller than one phone screen (844 css px = 1688 px tall); no part is ever over
// 780x1688, and a part ends between text lines, table rows and pictures, not through one. <out-base>.cuts.json holds
// the page's height, the places a picture of it may end, and the parts (css px; phone-cuts.js measures them).
// PHONE_WINDOW=1680x640 (phone-shot.sh --desktop): only the top of the page in that window, 1x, one PNG and no cuts.
//   node phone-shot.mjs <out-base> <url>        -> <out-base>.png, or <out-base>-p1.png, -p2.png ... ; prints "png <path> WxH" per part
// Playwright: PLAYWRIGHT_DIR, ./node_modules, any project in the projects folder chosen at install, then npm's global folder.
import { createRequire } from 'node:module';
import { spawnSync } from 'node:child_process';
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

const [base, url] = process.argv.slice(2);
if (!base || !url) {
  console.error('usage: node phone-shot.mjs <out-base> <url>');
  process.exit(2);
}

function projectsFolder() {
  const config = `${process.env.CLAUDE_CONFIG_DIR || `${process.env.HOME}/.claude`}/claude-config.json`;
  return existsSync(config) ? JSON.parse(readFileSync(config, 'utf8')).projects : null;
}

function globalFolder() {
  const npm = spawnSync('npm', ['root', '-g'], { encoding: 'utf8' });
  return npm.status === 0 ? npm.stdout.trim() : null;
}

function* playwrights() {
  const projects = projectsFolder();
  const inProjects = projects && existsSync(projects) ? readdirSync(projects).map((name) => `${projects}/${name}/node_modules`) : [];
  yield process.env.PLAYWRIGHT_DIR;
  for (const folder of [resolve('node_modules'), ...inProjects]) yield `${folder}/playwright`;
  yield `${globalFolder()}/playwright`; // last: asking npm takes half a second
}

// The browser of the first playwright that has one: an install whose Chromium was never downloaded cannot start it.
async function launch() {
  const failures = [];
  for (const dir of playwrights()) {
    if (!dir || !existsSync(dir)) continue;
    try {
      return await createRequire(import.meta.url)(dir).chromium.launch();
    } catch (e) {
      failures.push(`${dir}: ${e.message.split('\n')[0]}`);
    }
  }
  const why = failures.length ? `no playwright could start Chromium (${failures.join('; ')})` : 'playwright not found; set PLAYWRIGHT_DIR';
  console.error(`phone-shot.mjs: ${why}`);
  process.exit(1);
}

const [WIDTH, SCREEN] = (process.env.PHONE_WINDOW || '390x844').split('x').map(Number);
const DESKTOP = WIDTH > 390;
const SCALE = DESKTOP ? 1 : 2;

async function openPage(browser) {
  const page = await browser.newPage({ viewport: { width: WIDTH, height: SCREEN }, deviceScaleFactor: SCALE });
  await page.goto(url, { waitUntil: 'load', timeout: 60000 });
  await page.waitForTimeout(+(process.env.PHONE_SETTLE_MS ?? 500));
  return page;
}

async function takePicture(page, path, clip, fullPage = true) {
  await page.screenshot({ path, fullPage, clip });
  const png = readFileSync(path);
  console.log(`png ${path} ${png.readUInt32BE(16)}x${png.readUInt32BE(20)}`);
}

const browser = await launch();
const page = await openPage(browser);
if (DESKTOP) {
  await takePicture(page, `${base}.png`, undefined, false);
  await browser.close();
  process.exit(0);
}
const measured = JSON.parse(await page.evaluate(readFileSync(new URL('./phone-cuts.js', import.meta.url), 'utf8')));
writeFileSync(`${base}.cuts.json`, `${JSON.stringify(measured)}\n`);
const { height, parts } = measured;
if (parts.length === 1 && height <= SCREEN) {
  await page.setViewportSize({ width: WIDTH, height: Math.max(120, height) }); // short content: no blank tail
  await takePicture(page, `${base}.png`);
} else {
  for (const [i, [top, bottom]] of parts.entries()) {
    await takePicture(page, `${base}-p${i + 1}.png`, { x: 0, y: top, width: WIDTH, height: bottom - top });
  }
}
await browser.close();
