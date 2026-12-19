// Measures a report-writer page at 390 css px and, in phone mode, shoots one PNG per <section class="card">.
//
//   node cards.mjs <outdir> desktop|phone      (called by build.py; PLAYWRIGHT_DIR overrides the playwright install)
//
// Writes <outdir>/cards/measure.json: per card {index, slug, css_height_px, scroll_width_px, png, png_width_px, png_height_px, scale},
// per block (::bars/::table/::split/::pair) {card, kind, css_height_px, scroll_width_px, right_px}, per paragraph
// {card, text, lines}, ellipsis count, page_scroll_width_px, horizontal_scroll. Phone PNGs: <outdir>/cards/NN-<slug>.png at
// SCALE x device pixels (2x by default: 780 px wide for 390 css px, sharp on a phone). Exit 1 if playwright is missing.
import { createRequire } from 'node:module';
import { existsSync, mkdirSync, readdirSync, readFileSync, unlinkSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { execSync } from 'node:child_process';

const [outdir, mode = 'desktop', page_name = 'report.html'] = process.argv.slice(2);
const FIND = outdir === '--find';  // preflight.py: print the playwright this run would use, or one line saying what to install
if (!outdir) { console.error('usage: node cards.mjs <outdir> desktop|phone'); process.exit(2); }
const SCALE = +(process.env.CARD_SCALE ?? 2);
// Where playwright may be: $PLAYWRIGHT_DIR, ./node_modules, any project in the projects folder chosen at install
// ("projects" in ~/.claude/claude-config.json), then the global npm root.
const projectsDir = (() => {
  try { return JSON.parse(readFileSync(`${process.env.CLAUDE_CONFIG_DIR || `${process.env.HOME}/.claude`}/claude-config.json`, 'utf8')).projects; }
  catch { return null; }
})();
// On Windows a value in the form Git Bash writes (/c/...) is no folder to node: cygpath -m gives the C:/ form.
const native = (p) => {
  if (process.platform !== 'win32' || typeof p !== 'string' || !p.startsWith('/') || existsSync(p)) return p;
  try { return execSync(`cygpath -m "${p}"`, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim() || p; } catch { return p; }
};
const projectsRoot = native(projectsDir);
const inProjects = projectsRoot && existsSync(projectsRoot)
  ? readdirSync(projectsRoot).map((d) => `${projectsRoot}/${d}/node_modules/playwright`) : [];
const npmRoot = (() => { try { return execSync('npm root -g', { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim(); } catch { return null; } })();
const candidates = [process.env.PLAYWRIGHT_DIR, resolve(process.cwd(), 'node_modules/playwright'), ...inProjects,
  npmRoot && `${npmRoot}/playwright`].filter(Boolean);
// A playwright whose headless Chromium build is not downloaded fails at launch ("Executable doesn't exist"), so the first
// candidate whose chromium-headless-shell revision (playwright-core/browsers.json) is in the browser cache wins.
const browsersDir = process.env.PLAYWRIGHT_BROWSERS_PATH || `${process.env.HOME}/.cache/ms-playwright`;
const hasBrowser = (d) => {
  for (const b of [`${d}/../playwright-core/browsers.json`, `${d}/node_modules/playwright-core/browsers.json`]) {
    try {
      const shell = JSON.parse(readFileSync(b, 'utf8')).browsers.find((x) => x.name === 'chromium-headless-shell');
      if (shell) return existsSync(`${browsersDir}/chromium_headless_shell-${shell.revision}`);
    } catch { /* no browsers.json here */ }
  }
  return false;
};
// older playwrights have no chromium-headless-shell entry and launch the full chromium build
const hasAnyBrowser = (d) => hasBrowser(d) || [`${d}/../playwright-core/browsers.json`, `${d}/node_modules/playwright-core/browsers.json`].some((b) => {
  try {
    const c = JSON.parse(readFileSync(b, 'utf8')).browsers;
    return !c.some((x) => x.name === 'chromium-headless-shell') && existsSync(`${browsersDir}/chromium-${c.find((x) => x.name === 'chromium').revision}`);
  } catch { return false; }
});
const present = candidates.filter((d) => existsSync(d));
const pwDir = (process.env.PLAYWRIGHT_DIR && existsSync(process.env.PLAYWRIGHT_DIR)) ? process.env.PLAYWRIGHT_DIR : (present.find(hasBrowser) || present[0]);
if (!pwDir) { console.error(`cards.mjs: playwright not found (looked in $PLAYWRIGHT_DIR, ./node_modules, ${projectsDir || 'the projects folder'}/*/node_modules, npm root -g); install it: npm i -g playwright && npx playwright install chromium`); process.exit(1); }
if (FIND) {
  if (!hasAnyBrowser(pwDir)) { console.error(`cards.mjs: the Chromium build that ${pwDir} launches is not downloaded; install it: node "${pwDir}/cli.js" install chromium`); process.exit(1); }
  console.log(pwDir); process.exit(0);
}
const { chromium } = createRequire(import.meta.url)(pwDir);

const dir = resolve(outdir, 'cards');
mkdirSync(dir, { recursive: true });
for (const f of readdirSync(dir)) if (/\.png$/.test(f)) unlinkSync(`${dir}/${f}`);
const page_path = resolve(outdir, page_name);
const html = readFileSync(page_path, 'utf8').replace(/<body data-mode="[^"]*"/, '<body data-mode="phone"');
const tmp = resolve(dir, 'phone-view.html');
writeFileSync(tmp, html);

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: SCALE });
await page.goto(`file://${tmp}`);
await page.waitForLoadState('load');
await page.evaluate(() => { for (const d of document.querySelectorAll('details')) d.open = true; });
const info = await page.evaluate(() => {
  const cards = [...document.querySelectorAll('section.card')].map((c, i) => ({ index: i + 1, slug: c.id, css_height_px: Math.ceil(c.getBoundingClientRect().height),
    scroll_width_px: Math.max(c.scrollWidth, ...[...c.querySelectorAll('*')].map((e) => Math.ceil(e.getBoundingClientRect().right - document.documentElement.getBoundingClientRect().left))) }));
  // every ::bars/::table/::split/::pair block: its card, kind, height and widest extent (css px)
  const blocks = [...document.querySelectorAll('section.card [data-block]')].map((b) => ({ card: b.closest('section.card').id, kind: b.dataset.block,
    css_height_px: Math.ceil(b.getBoundingClientRect().height), scroll_width_px: Math.ceil(Math.max(b.scrollWidth, ...[...b.querySelectorAll('*')].map((e) => e.scrollWidth))) ,
    right_px: Math.ceil(Math.max(b.getBoundingClientRect().right, ...[...b.querySelectorAll('*')].map((e) => e.getBoundingClientRect().right))) }));
  const lineHeight = (el) => { const lh = parseFloat(getComputedStyle(el).lineHeight); return isNaN(lh) ? parseFloat(getComputedStyle(el).fontSize) * 1.4 : lh; };
  const paragraphs = [...document.querySelectorAll('section.card p:not(.question), section.card li')].map((p) => {
    const card = p.closest('section.card');
    // a quoted ask is the user's own words: only the "why" line after it is the writer's prose; an Evidence item is a
    // claim plus reference rows: only the claim is prose
    const m = (p.matches('.problem.quoted') && p.querySelector('.why')) || (p.closest('#evidence') && p.querySelector('.claim')) || p;
    const r = m.getBoundingClientRect();
    const box = p.closest('#wrong-or-missing') ? 'wrong-or-missing' : (p.id || '');
    return { card: card ? card.id : '', box, text: m.textContent.trim().slice(0, 80), lines: Math.round(r.height / lineHeight(m)) };
  });
  const text = document.body.innerText;
  const ellipsis = (text.match(/…/g) ?? []).length + (text.match(/\.\.\./g) ?? []).length;
  const page_scroll_width_px = document.documentElement.scrollWidth;
  const horizontal_scroll = page_scroll_width_px > document.documentElement.clientWidth + 1;
  // text past its box: any element whose scrollWidth exceeds its clientWidth and that is not a scroll container
  const overflow = [...document.querySelectorAll('p, li, td, th, h1, h2, figcaption')].filter((e) => e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflowX !== 'auto').map((e) => e.textContent.trim().slice(0, 60));
  return { cards, blocks, paragraphs, ellipsis, page_scroll_width_px, horizontal_scroll, overflow };
});
const out = { mode, scale: SCALE, css_width_px: 390, phone_viewport_px: 844, ...info };
if (mode === 'phone') {
  const sections = await page.$$('section.card');
  for (let i = 0; i < sections.length; i++) {
    const slug = info.cards[i].slug;
    const name = `${String(i + 1).padStart(2, '0')}-${slug}.png`;
    await sections[i].screenshot({ path: `${dir}/${name}` });
    const buf = readFileSync(`${dir}/${name}`);
    out.cards[i].png = `cards/${name}`;
    out.cards[i].png_width_px = buf.readUInt32BE(16);
    out.cards[i].png_height_px = buf.readUInt32BE(20);
  }
}
await browser.close();
unlinkSync(tmp);
writeFileSync(resolve(dir, 'measure.json'), JSON.stringify(out, null, 1));
const tall = out.cards.filter((c) => c.css_height_px > 1500).length;
const long = out.paragraphs.filter((p) => p.lines > 3).length;
console.log(`cards.mjs: ${out.cards.length} cards at 390 css px (${SCALE}x), ${tall} over 1500 css px tall, ${long} paragraphs over 3 lines, ${out.ellipsis} ellipses, horizontal scroll ${out.horizontal_scroll ? 'YES' : 'no'}, ${out.overflow.length} overflowing boxes${mode === 'phone' ? `, PNGs in ${dir}` : ''}`);
