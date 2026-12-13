// live.mjs <page-url> <outdir> [from-url]: check a deployed visual page in a real browser at 1280 and 390 wide.
//   direct load, reload, and (with from-url) a click from a site page; every request listed by origin;
//   console errors; sideways scroll; drawings that came out empty; the lab clicked through to the end.
import fs from 'node:fs'; import { createRequire } from 'node:module'; import { PW_ROOT, CHROME } from './local.mjs';
const require = createRequire(PW_ROOT);
const { chromium } = require('playwright');
const [,, url, out, from] = process.argv;
fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch({ executablePath: CHROME });
let bad = 0; const say = (ok, what, detail = '') => { if (!ok) bad++; console.log(ok ? 'ok  ' : 'FAIL', what, detail); };

const inspect = async (p, tag) => {
  const r = await p.evaluate(() => {
    const d = document.documentElement, svgs = [...document.querySelectorAll('.fig svg')];
    return { overflow: d.scrollWidth > d.clientWidth, svgs: svgs.length, empty: svgs.filter(s => { const r = s.getBoundingClientRect(); return r.width < 50 || r.height < 30 || !s.querySelector('path'); }).length,
      svgText: document.querySelectorAll('.fig svg text').length, font: getComputedStyle(document.body).fontFamily, size: getComputedStyle(document.body).fontSize,
      stamps: document.querySelectorAll('#stage .stamp').length, material: !!document.querySelector('.md-header') };
  });
  say(!r.overflow, `${tag}: no sideways scroll`); say(r.svgs > 10 && r.empty === 0, `${tag}: drawings`, `${r.svgs} svg, ${r.empty} empty, ${r.svgText} live text nodes`);
  say(r.stamps === 4, `${tag}: lab is live`, `${r.stamps} stamps`); say(!r.material, `${tag}: page is its own document`);
  return r;
};
const lab = async (p, tag, shots) => {
  const picks = ['pass', 'unsafe', 'unsafe', 'concern', 'concern'];
  for (let i = 0; i < 5; i++) { await p.click(`#stage .stamp[data-v="${picks[i]}"]`); await p.waitForSelector('#stage .verdict');
    if (shots && i === 1) { await p.waitForTimeout(500); await (await p.$('#lab')).screenshot({ path: `${out}/${tag}-lab-feedback.png` }); }
    await p.click('#stage .go'); }
  await p.click('#stage .stamp[data-o="narrow"]'); await p.waitForSelector('#stage .wrapup');
  const done = await p.evaluate(() => ({ verdicts: document.querySelectorAll('#stage .verdict').length, wrap: !!document.querySelector('#stage .wrapup .copy') }));
  say(done.wrap, `${tag}: lab runs to the decision and its feedback`);
  if (shots) { await p.waitForTimeout(500); await (await p.$('#lab')).screenshot({ path: `${out}/${tag}-lab-end.png` }); }
};

for (const [w, h, mobile] of [[1280, 900, false], [390, 844, true]]) {
  const tag = `w${w}`;
  const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: mobile ? 3 : 1, isMobile: mobile, hasTouch: mobile });
  const p = await ctx.newPage(); const errs = [], reqs = [];
  p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  p.on('request', r => reqs.push(r.url())); p.on('requestfailed', r => errs.push('request failed ' + r.url()));
  const res = await p.goto(url, { waitUntil: 'networkidle' });
  say(res.status() === 200, `${tag}: direct visit`, `${res.status()} ${p.url()}`);
  const origin = new URL(url).origin, away = reqs.filter(u => !u.startsWith(origin) && !u.startsWith('data:'));
  say(reqs.length === 1 && away.length === 0, `${tag}: one request, none to another host`, `${reqs.length} requests${away.length ? ' ' + away.join(' ') : ''}`);
  const r = await inspect(p, tag); console.log('    body font:', r.size, r.font);
  await p.screenshot({ path: `${out}/${tag}-top.png` });
  await p.screenshot({ path: `${out}/${tag}-full.png`, fullPage: true });
  await lab(p, tag, true);
  await p.reload({ waitUntil: 'networkidle' }); await inspect(p, `${tag} after refresh`); await lab(p, `${tag} after refresh`, false);
  if (from) {
    await p.goto(from, { waitUntil: 'networkidle' });
    const path = new URL(url).pathname;
    if (mobile) await p.click('label.md-header__button[for="__drawer"]').catch(() => {});
    const link = p.locator(`a[href$="${path.split('/').slice(-3).join('/')}"]:visible, a[href="${url}"]:visible`).first();
    say(await link.count() > 0, `${tag}: a link to the page on ${from}`);
    if (await link.count()) { await link.click(); await p.waitForLoadState('networkidle'); await p.waitForTimeout(800);
      say(new URL(p.url()).pathname === path, `${tag}: click from the site lands on the page`, p.url());
      await inspect(p, `${tag} from the site`); await lab(p, `${tag} from the site`, false);
      await p.click('header.top a'); await p.waitForLoadState('networkidle');
      say(await p.locator('.md-header').count() > 0, `${tag}: the page's home link returns to the site`, p.url()); }
  }
  say(errs.length === 0, `${tag}: no console or network errors`, errs.join(' | '));
  await ctx.close();
}
await b.close();
console.log(bad ? `${bad} FAILED` : 'all checks passed');
process.exit(bad ? 1 : 0);
