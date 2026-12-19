// Measures a report-writer page at 390 css px and, in phone mode, shoots one PNG per <section class="card">.
//
//   node cards.mjs <outdir> desktop|phone [<page>]   called by build.py
//   node cards.mjs --find                            called by preflight.py: prints the playwright a run would use, or one
//                                                    line saying what to install
//
// Writes <outdir>/cards/measure.json: per card {index, slug, css_height_px, scroll_width_px, png, png_width_px, png_height_px},
// per block (::bars/::table/::split/::pair) {card, kind, css_height_px, scroll_width_px, right_px}, per paragraph
// {card, box, text, lines}, ellipsis count, page_scroll_width_px, horizontal_scroll, overflow. Phone PNGs:
// <outdir>/cards/NN-<slug>.png at CARD_SCALE device pixels per css pixel (2 by default: 780 px wide, sharp on a phone).
// PLAYWRIGHT_DIR names the playwright to use. Exit 1 when there is none.
import { execSync } from 'node:child_process';
import { existsSync, mkdirSync, readdirSync, readFileSync, unlinkSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const SCALE = Number(process.env.CARD_SCALE ?? 2);
const PHONE = { width: 390, height: 844 };
const TALL_CARD = 1500; // css px
const LONG_PARAGRAPH = 3; // lines

function fail(message, code = 1) {
  console.error(message);
  process.exit(code);
}

// ---------- which playwright ----------

function readJson(path) {
  return JSON.parse(readFileSync(path, 'utf8'));
}

// The command's output, null when it fails or prints nothing.
function outputOf(command) {
  try {
    return execSync(command, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim() || null;
  } catch {
    return null;
  }
}

// The projects folder chosen at install, null when the install wrote none.
function projectsFolder() {
  const config = `${process.env.CLAUDE_CONFIG_DIR || `${process.env.HOME}/.claude`}/claude-config.json`;
  return existsSync(config) ? readJson(config).projects : null;
}

// On Windows a path in the form Git Bash writes (/c/...) is no folder to node: cygpath -m gives the C:/ form.
function native(path) {
  if (process.platform !== 'win32' || !path?.startsWith('/') || existsSync(path)) return path;
  return outputOf(`cygpath -m "${path}"`) ?? path;
}

function installedPlaywrights(projects) {
  const root = native(projects);
  const inProjects = root && existsSync(root) ? readdirSync(root).map((name) => `${root}/${name}/node_modules`) : [];
  const folders = [resolve('node_modules'), ...inProjects, outputOf('npm root -g')].filter(Boolean);
  return folders.map((folder) => `${folder}/playwright`).filter((dir) => existsSync(dir));
}

// Where playwright downloads its browsers.
function browsersFolder() {
  const { HOME, LOCALAPPDATA, PLAYWRIGHT_BROWSERS_PATH } = process.env;
  if (PLAYWRIGHT_BROWSERS_PATH) return PLAYWRIGHT_BROWSERS_PATH;
  if (process.platform === 'win32') return `${LOCALAPPDATA}/ms-playwright`;
  return process.platform === 'darwin' ? `${HOME}/Library/Caches/ms-playwright` : `${HOME}/.cache/ms-playwright`;
}

// True when the Chromium build that this playwright launches is downloaded. Without it a launch fails.
function hasBrowser(dir) {
  const lists = [`${dir}/../playwright-core/browsers.json`, `${dir}/node_modules/playwright-core/browsers.json`];
  const list = lists.find((path) => existsSync(path));
  if (!list) return false;
  const revisions = Object.fromEntries(readJson(list).browsers.map(({ name, revision }) => [name, revision]));
  const shell = revisions['chromium-headless-shell'];
  // older playwrights have no chromium-headless-shell entry and launch the full chromium build
  const build = shell ? `chromium_headless_shell-${shell}` : `chromium-${revisions.chromium}`;
  return existsSync(`${browsersFolder()}/${build}`);
}

function findPlaywright() {
  const chosen = process.env.PLAYWRIGHT_DIR;
  if (chosen && !existsSync(chosen)) {
    fail(`cards.mjs: PLAYWRIGHT_DIR names no folder; install it: put playwright in ${chosen}, or unset PLAYWRIGHT_DIR`);
  }
  if (chosen) return chosen;
  const projects = projectsFolder();
  const installed = installedPlaywrights(projects);
  if (!installed.length) {
    const looked = `$PLAYWRIGHT_DIR, ./node_modules, ${projects || 'the projects folder'}/*/node_modules, npm root -g`;
    const install = 'npm i -g playwright && npx playwright install chromium';
    fail(`cards.mjs: playwright not found (looked in ${looked}); install it: ${install}`);
  }
  return installed.find(hasBrowser) ?? installed[0];
}

function printPlaywright() {
  const dir = findPlaywright();
  if (!hasBrowser(dir)) {
    const install = `node "${dir}/cli.js" install chromium`;
    fail(`cards.mjs: the Chromium build that ${dir} launches is not downloaded; install it: ${install}`);
  }
  console.log(dir);
}

// ---------- the page ----------

// Runs inside the page.
function measurePage() {
  const all = (selector, root = document) => [...root.querySelectorAll(selector)];
  const box = (el) => el.getBoundingClientRect();
  const left = box(document.documentElement).left;

  function cardSize(card, i) {
    const extents = all('*', card).map((el) => Math.ceil(box(el).right - left));
    return {
      index: i + 1,
      slug: card.id,
      css_height_px: Math.ceil(box(card).height),
      scroll_width_px: Math.max(card.scrollWidth, ...extents),
    };
  }

  function blockSize(block) {
    const parts = [block, ...all('*', block)];
    return {
      card: block.closest('section.card').id,
      kind: block.dataset.block,
      css_height_px: Math.ceil(box(block).height),
      scroll_width_px: Math.ceil(Math.max(...parts.map((el) => el.scrollWidth))),
      right_px: Math.ceil(Math.max(...parts.map((el) => box(el).right))),
    };
  }

  function lineHeight(el) {
    const style = getComputedStyle(el);
    return parseFloat(style.lineHeight) || parseFloat(style.fontSize) * 1.4;
  }

  function paragraphLines(p) {
    return {
      card: p.closest('section.card').id,
      box: p.id,
      text: p.textContent.trim().slice(0, 80),
      lines: Math.round(box(p).height / lineHeight(p)),
    };
  }

  function runsPastItsBox(el) {
    return el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflowX !== 'auto';
  }

  const pageWidth = document.documentElement.scrollWidth;
  return {
    cards: all('section.card').map(cardSize),
    blocks: all('section.card [data-block]').map(blockSize),
    paragraphs: all('section.card p:not(.question), section.card li').map(paragraphLines),
    ellipsis: (document.body.innerText.match(/…|\.\.\./g) ?? []).length,
    page_scroll_width_px: pageWidth,
    horizontal_scroll: pageWidth > document.documentElement.clientWidth + 1,
    overflow: all('p, li, td, th, h1, h2, figcaption').filter(runsPastItsBox).map((el) => el.textContent.trim().slice(0, 60)),
  };
}

// Adds each card's picture to its entry.
async function shootCards(page, cards, dir) {
  const sections = await page.$$('section.card');
  for (const [i, card] of cards.entries()) {
    const name = `${String(card.index).padStart(2, '0')}-${card.slug}.png`;
    const png = await sections[i].screenshot({ path: `${dir}/${name}` });
    card.png = `cards/${name}`;
    card.png_width_px = png.readUInt32BE(16);
    card.png_height_px = png.readUInt32BE(20);
  }
}

function summary({ cards, paragraphs, ellipsis, horizontal_scroll, overflow }) {
  const tall = cards.filter((card) => card.css_height_px > TALL_CARD).length;
  const long = paragraphs.filter((p) => p.lines > LONG_PARAGRAPH).length;
  return [
    `cards.mjs: ${cards.length} cards at ${PHONE.width} css px (${SCALE}x)`,
    `${tall} over ${TALL_CARD} css px tall`,
    `${long} paragraphs over ${LONG_PARAGRAPH} lines`,
    `${ellipsis} ellipses`,
    `horizontal scroll ${horizontal_scroll ? 'YES' : 'no'}`,
    `${overflow.length} overflowing boxes`,
  ].join(', ');
}

async function measure(outdir, mode, pageName) {
  const { chromium } = createRequire(import.meta.url)(findPlaywright());
  const dir = resolve(outdir, 'cards');
  mkdirSync(dir, { recursive: true });
  for (const name of readdirSync(dir)) {
    if (name.endsWith('.png')) unlinkSync(`${dir}/${name}`);
  }

  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: PHONE, deviceScaleFactor: SCALE });
  await page.goto(pathToFileURL(resolve(outdir, pageName)).href);
  const sizes = await page.evaluate(measurePage);
  if (mode === 'phone') await shootCards(page, sizes.cards, dir);
  await browser.close();

  const result = { mode, scale: SCALE, css_width_px: PHONE.width, phone_viewport_px: PHONE.height, ...sizes };
  writeFileSync(`${dir}/measure.json`, JSON.stringify(result, null, 1));
  console.log(summary(sizes) + (mode === 'phone' ? `, PNGs in ${dir}` : ''));
}

const [outdir, mode = 'desktop', pageName = 'report.html'] = process.argv.slice(2);
if (!outdir) fail('usage: node cards.mjs <outdir> desktop|phone', 2);
if (outdir === '--find') printPlaywright();
else await measure(outdir, mode, pageName);
