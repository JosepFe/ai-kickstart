#!/usr/bin/env node
// Render and check an AI Kickstart prototype (methodology/08-design.md, step 4b).
//   node <plugin>/scripts/proto-check.mjs internal_docs/Design/prototype.html [--screens a,b] [--out dir] [--no-shots]
//     [--states] [--shell sel1,sel2 [--siblings a,b,c]] [--coverage file.md] [--sheet]
// For every #screen-{id}: a PNG at 390x844 and 1440x900, light and dark (?bare&theme=), then at 390 px:
// focus landing on hidden elements, targets under 44 px, text under 13 px, the screen not shown by its hash,
// and JS errors. Always: data-testid unique, kebab-case and prefixed by its screen id (shell elements are free).
//   --states    also run the checks per state of ST = { screenId: ['state', ...] } (window.ST or top-level const)
//               at 390 and 1440 light, opening #screen-{id}?state={s}; fails if the prototype has no ST.
//   --shell     selectors whose box (x, y, w, h) must be identical in the --siblings screens (default all), at 390 and 1440.
//   --coverage  markdown table: first column a screen id, other cells comma-separated data-testid or state:<name> items.
//   --sheet     one contact sheet per screen (sheet-<screen>.png: 4 variants labelled; with --states also
//               sheet-<screen>-states.png). With --no-shots only the sheets are written.
// Exit 1 if anything fails, 2 on usage. Needs Playwright in the project (npm i -D playwright and
// npx playwright install chromium). On Linux/WSL, fonts missing from the OS change the renders: point
// FONTCONFIG_FILE at a config that adds the target OS fonts.
import { createRequire } from 'node:module';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const args = process.argv.slice(2);
const opt = (name, def) => { const i = args.indexOf(name); return i < 0 ? def : args[i + 1]; };
const list = name => opt(name, '').split(',').filter(Boolean);
const file = args.find(a => a.endsWith('.html'));
if (!file) { console.error('usage: proto-check.mjs <prototype.html> [--screens a,b] [--out dir] [--no-shots] [--states] [--shell sel1,sel2 [--siblings a,b]] [--coverage file.md] [--sheet]'); process.exit(2); }
const out = opt('--out', path.join(path.dirname(file), 'shots'));
const shots = !args.includes('--no-shots');
const states = args.includes('--states');
const sheet = args.includes('--sheet');
const shell = list('--shell');
const coverage = opt('--coverage', '');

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
// Same document and theme: change only the hash (the contract routes on hashchange); otherwise reload.
const loaded = new WeakMap();
const frames = p => p.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
const open = async (p, screen, theme, state) => {
  const hash = `#screen-${screen}${state ? `?state=${state}` : ''}`;
  if (loaded.get(p) === theme) await p.evaluate(h => { location.hash = h; }, hash);
  else { await p.goto('about:blank'); await p.goto(`${base}?bare&theme=${theme}${hash}`); loaded.set(p, theme); }
  await frames(p);
  await p.evaluate(() => { document.activeElement?.blur(); scrollTo(0, 0); });
  await p.waitForTimeout(150);
};

await page.goto(`${base}?bare`);
const screens = list('--screens');
if (!screens.length) screens.push(...await page.$$eval('section[id^="screen-"]', s => s.map(e => e.id.slice(7))));
const ST = await page.evaluate(() => window.ST || (typeof ST !== 'undefined' ? ST : null));

let failed = 0;
const sections = [];
const table = (title, head, rows) => sections.push(`${title}\n${['| ' + head.join(' | ') + ' |', '|' + head.map(() => '---').join('|') + '|', ...rows].join('\n')}`);

// Contact sheets: labelled images side by side, rendered with setContent from base64.
const makeSheet = async (name, items, perRow) => {
  const p = await browser.newPage({ viewport: { width: 2600, height: 900 } });
  const cell = ([label, buf, w]) => `<figure style="margin:0"><figcaption>${label}</figcaption><img width="${w}" src="data:image/png;base64,${buf.toString('base64')}"></figure>`;
  const rows = []; for (let i = 0; i < items.length; i += perRow) rows.push(items.slice(i, i + perRow));
  await p.setContent(`<body style="margin:0;background:#888;font:14px sans-serif"><div id="w" style="display:inline-block;padding:8px">${rows.map(r => `<div style="display:flex;gap:12px;align-items:flex-start;margin-bottom:12px">${r.map(cell).join('')}</div>`).join('')}</div></body>`);
  await p.locator('#w').screenshot({ path: path.join(out, name) });
  await p.close();
};

if (shots || sheet) {
  mkdirSync(out, { recursive: true });
  const bufs = {};
  for (const [w, h, tag] of [[390, 844, 'mobile'], [1440, 900, 'desktop']]) {
    const p = await browser.newPage({ viewport: { width: w, height: h } });
    for (const theme of ['light', 'dark']) for (const s of screens) {
      await open(p, s, theme);
      const buf = await p.screenshot(shots ? { path: path.join(out, `${s}-${tag}-${theme}.png`) } : {});
      (bufs[s] ||= []).push([`${tag} ${theme}`, buf, tag === 'mobile' ? 390 : 720]);
    }
    await p.close();
  }
  if (sheet) for (const s of screens) await makeSheet(`sheet-${s}.png`, bufs[s], 4);
}

// Checks of one screen (optionally one state) on the current viewport of p.
const check = async (p, s, state) => {
  await open(p, s, 'light', state);
  const shown = await p.$eval(`#screen-${s}`, e => !!e.offsetParent || getComputedStyle(e).display !== 'none').catch(() => false);
  const hiddenFocus = [];
  for (let i = 0; i < 15; i++) {
    await p.keyboard.press('Tab');
    const r = await p.evaluate(() => {
      const e = document.activeElement;
      if (!e || e === document.body) return null;
      const b = e.getBoundingClientRect();
      const hidden = (!e.offsetParent && getComputedStyle(e).position !== 'fixed') || !b.width || b.right < 0 || b.left > innerWidth;
      return hidden ? (e.getAttribute('data-testid') || e.tagName) : null;
    });
    if (r) hiddenFocus.push(r);
  }
  const { small, tiny } = await p.evaluate(() => {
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
  if (!shown || hiddenFocus.length || small.length || tiny.length) failed++;
  return `| ${shown ? 'yes' : 'NO'} | ${hiddenFocus.length} ${hiddenFocus.slice(0, 3).join(', ')} | ${small.length} ${small.slice(0, 4).join(', ')} | ${tiny.length} ${tiny.slice(0, 4).join(', ')} |`;
};
const head = ['Shown by hash', 'Focus on hidden', 'Targets < 44 px', 'Text < 13 px'];

const rows = [];
for (const s of screens) rows.push(`| ${s} ${await check(page, s)}`);
table('', ['Screen', ...head], rows);

if (states) {
  if (!ST) { console.error('--states: no ST found (window.ST or top-level const ST)'); failed++; }
  else {
    const srows = [], sbufs = {};
    for (const s of screens) for (const st of ST[s] || []) for (const w of [390, 1440]) {
      await page.setViewportSize({ width: w, height: w === 390 ? 844 : 900 });
      srows.push(`| ${s}:${st}@${w} ${await check(page, s, st)}`);
      if (sheet && w === 390) {
        await page.evaluate(() => { document.activeElement?.blur(); scrollTo(0, 0); document.querySelectorAll('*').forEach(e => { if (e.scrollTop) e.scrollTop = 0; }); });
        (sbufs[s] ||= []).push([st, await page.screenshot(), 390]);
      }
    }
    await page.setViewportSize({ width: 390, height: 844 });
    table('States', ['Screen:state@px', ...head], srows);
    if (sheet) for (const s in sbufs) await makeSheet(`sheet-${s}-states.png`, sbufs[s], 8);
  }
}

// data-testid: unique, kebab-case, prefixed by its screen id; elements outside screens (shell) are free.
await open(page, screens[0], 'light');
const ids = await page.evaluate(() => [...document.querySelectorAll('[data-testid]')].map(e => [e.getAttribute('data-testid'), e.closest('section[id^="screen-"]')?.id.slice(7) || null]));
const count = {}; for (const [t] of ids) count[t] = (count[t] || 0) + 1;
const dups = Object.keys(count).filter(t => count[t] > 1);
const bad = ids.filter(([t, s]) => !/^[a-z0-9]+(-[a-z0-9]+)+$/.test(t) || (s && !t.startsWith(`${s}-`))).map(([t, s]) => `${t}${s ? ` (in ${s})` : ''}`);
if (dups.length) failed++;
sections.push(`data-testid: ${ids.length} found, ${dups.length} duplicated${dups.length ? ': ' + dups.slice(0, 20).join(', ') : ''}; ${bad.length} not matching${bad.length ? ': ' + bad.slice(0, 20).join(', ') : ''}`);

if (shell.length) {
  const sib = list('--siblings'); if (!sib.length) sib.push(...screens);
  const srows = [];
  for (const w of [390, 1440]) {
    await page.setViewportSize({ width: w, height: w === 390 ? 844 : 900 });
    const boxes = {};
    for (const s of sib) {
      await open(page, s, 'light');
      for (const sel of shell) {
        const v = await page.evaluate(([id, q]) => {
          const e = [...document.querySelectorAll(`#screen-${id} ${q}`)].find(e => { const b = e.getBoundingClientRect(); return b.width && b.height; });
          if (!e) return 'none';
          const b = e.getBoundingClientRect(); return [b.x, b.y, b.width].map(Math.round).join(',');
        }, [s, sel]);
        ((boxes[sel] ||= {})[v] ||= []).push(s);
      }
    }
    for (const sel of shell) if (Object.keys(boxes[sel]).length > 1) {
      failed++;
      srows.push(`| ${sel} | ${w} | ${Object.entries(boxes[sel]).map(([v, ss]) => `${v}: ${ss.join(' ')}`).join(' / ')} |`);
    }
  }
  if (srows.length) table('Shell boxes that differ (x,y,width; height follows content)', ['Selector', 'px', 'Values: screens'], srows);
  else sections.push(`Shell boxes: ${shell.join(', ')} identical across ${sib.join(', ')}`);
}

if (coverage) {
  const lines = readFileSync(coverage, 'utf8').split('\n').filter(l => l.trim().startsWith('|') && !/^\|\s*:?-/.test(l.trim())).slice(1);
  const missing = [];
  for (const l of lines) {
    const [id, ...cells] = l.split('|').slice(1, -1).map(c => c.trim().replace(/`/g, ''));
    const items = cells.join(',').split(',').map(i => i.trim()).filter(Boolean);
    const tids = items.filter(i => !i.startsWith('state:'));
    for (const i of items.filter(i => i.startsWith('state:'))) if (!(ST?.[id] || []).includes(i.slice(6))) missing.push(`${id}: ${i}`);
    if (!screens.includes(id)) { missing.push(`${id}: screen not found`); continue; }
    let left = tids;
    for (const st of [undefined, ...(ST?.[id] || [])]) {
      if (!left.length) break;
      await open(page, id, 'light', st);
      const found = await page.evaluate(([sid, ts]) => ts.filter(t => document.querySelector(`#screen-${sid} [data-testid="${t}"]`)), [id, left]);
      left = left.filter(t => !found.includes(t));
    }
    missing.push(...left.map(t => `${id}: ${t}`));
  }
  if (missing.length) failed++;
  sections.push(`Coverage (${lines.length} screens): ${missing.length} missing${missing.length ? ': ' + missing.slice(0, 20).join(', ') : ''}`);
}
await browser.close();

console.log(sections.join('\n\n'));
console.log(`\nJS errors: ${errors.length}${errors.length ? ' ' + errors.slice(0, 3).join(' | ') : ''}`);
if (shots && !sheet) console.log(`Shots: ${screens.length * 4} PNG in ${out} (open every one)`);
if (sheet) console.log(`Sheets: sheet-<screen>.png${states ? ' and sheet-<screen>-states.png' : ''} for ${screens.length} screens in ${out} (reviewers open the ones they are given)`);
process.exit(failed || errors.length ? 1 : 0);
