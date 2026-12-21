#!/usr/bin/env node
// Render and check an AI Kickstart prototype (methodology/08-design.md, step 4b).
//   node <plugin>/scripts/proto-check.mjs internal_docs/Design/prototype.html [--screens a,b] [--out dir] [--no-shots]
// For every #screen-{id}: a PNG at 390x844 and 1440x900, light and dark (?bare&theme=), then at 390 px:
// focus landing on hidden elements, targets under 44 px, text under 13 px, the screen not shown by its hash,
// and JS errors. Exit 1 if anything fails. Needs Playwright in the project (npm i -D playwright and
// npx playwright install chromium). On Linux/WSL, fonts missing from the OS change the renders: point
// FONTCONFIG_FILE at a config that adds the target OS fonts.
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const args = process.argv.slice(2);
const opt = (name, def) => { const i = args.indexOf(name); return i < 0 ? def : args[i + 1]; };
const file = args.find(a => a.endsWith('.html'));
if (!file) { console.error('usage: proto-check.mjs <prototype.html> [--screens a,b] [--out dir] [--no-shots]'); process.exit(2); }
const out = opt('--out', path.join(path.dirname(file), 'shots'));
const shots = !args.includes('--no-shots');

let chromium;
try {
  const req = createRequire(path.resolve('package.json'));
  ({ chromium } = req(req.resolve('playwright', { paths: [process.cwd(), path.resolve('frontend')] })));
} catch {
  console.error('Playwright not found from here or ./frontend: npm i -D playwright && npx playwright install chromium'); process.exit(2);
}

const base = pathToFileURL(path.resolve(file)).href;
const browser = await chromium.launch();
const errors = [];
const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
page.on('pageerror', e => errors.push(e.message));
page.on('console', m => m.type() === 'error' && errors.push(m.text()));
const open = async (p, screen, theme) => {
  await p.goto('about:blank');
  await p.goto(`${base}?bare&theme=${theme}#screen-${screen}`);
  await p.waitForTimeout(400);
};

await page.goto(`${base}?bare`);
const screens = opt('--screens', '').split(',').filter(Boolean);
if (!screens.length) screens.push(...await page.$$eval('section[id^="screen-"]', s => s.map(e => e.id.slice(7))));

if (shots) {
  mkdirSync(out, { recursive: true });
  for (const [w, h, tag] of [[390, 844, 'mobile'], [1440, 900, 'desktop']]) {
    const p = await browser.newPage({ viewport: { width: w, height: h } });
    for (const s of screens) for (const theme of ['light', 'dark']) {
      await open(p, s, theme);
      await p.screenshot({ path: path.join(out, `${s}-${tag}-${theme}.png`) });
    }
    await p.close();
  }
}

let failed = 0;
const rows = [];
for (const s of screens) {
  await open(page, s, 'light');
  const shown = await page.$eval(`#screen-${s}`, e => !!e.offsetParent || getComputedStyle(e).display !== 'none').catch(() => false);
  const hiddenFocus = [];
  for (let i = 0; i < 15; i++) {
    await page.keyboard.press('Tab');
    const r = await page.evaluate(() => {
      const e = document.activeElement;
      if (!e || e === document.body) return null;
      const b = e.getBoundingClientRect();
      const hidden = (!e.offsetParent && getComputedStyle(e).position !== 'fixed') || !b.width || b.right < 0 || b.left > innerWidth;
      return hidden ? (e.getAttribute('data-testid') || e.tagName) : null;
    });
    if (r) hiddenFocus.push(r);
  }
  const { small, tiny } = await page.evaluate(() => {
    const vis = e => { const b = e.getBoundingClientRect(); return b.width && b.height && e.closest('section')?.offsetParent !== null; };
    const name = e => e.getAttribute('data-testid') || (e.textContent || e.getAttribute('aria-label') || e.tagName).trim().slice(0, 20);
    const small = [...document.querySelectorAll('button,a,[role=button],input,select,textarea')]
      .filter(e => vis(e) && !e.closest('p'))
      .filter(e => { const b = e.getBoundingClientRect(); return Math.min(b.width, b.height) < 44; })
      .map(e => `${name(e)} ${Math.round(e.getBoundingClientRect().width)}x${Math.round(e.getBoundingClientRect().height)}`);
    const tiny = new Set();
    for (const e of document.querySelectorAll('body *')) {
      if (!vis(e) || ![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
      const fs = parseFloat(getComputedStyle(e).fontSize);
      if (fs < 13) tiny.add(`${name(e)} ${fs}px`);
    }
    return { small, tiny: [...tiny] };
  });
  const bad = !shown || hiddenFocus.length || small.length || tiny.length;
  if (bad) failed++;
  rows.push(`| ${s} | ${shown ? 'yes' : 'NO'} | ${hiddenFocus.length} ${hiddenFocus.slice(0, 3).join(', ')} | ${small.length} ${small.slice(0, 4).join(', ')} | ${tiny.length} ${tiny.slice(0, 4).join(', ')} |`);
}
await browser.close();

console.log(['| Screen | Shown by hash | Focus on hidden | Targets < 44 px | Text < 13 px |', '|---|---|---|---|---|', ...rows].join('\n'));
console.log(`\nJS errors: ${errors.length}${errors.length ? ' ' + errors.slice(0, 3).join(' | ') : ''}`);
if (shots) console.log(`Shots: ${screens.length * 4} PNG in ${out} (open every one)`);
process.exit(failed || errors.length ? 1 : 0);
