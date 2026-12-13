// labtest.mjs <html> <outprefix> [width]: click through the lab, screenshot each state, report console errors
import { createRequire } from 'node:module'; import { PW_ROOT, CHROME } from './local.mjs';
const require = createRequire(PW_ROOT);
const { chromium } = require('playwright');
const [,, html, pre, w = '900'] = process.argv;
const b = await chromium.launch({ executablePath: CHROME });
const p = await b.newPage({ viewport: { width: +w, height: 1000 }, deviceScaleFactor: 1 });
const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
await p.goto(html.startsWith('http') ? html : 'file://' + html); await p.waitForTimeout(300);
const lab = await p.$('#lab'); const shot = async n => { await p.waitForTimeout(500); await lab.screenshot({ path: `${pre}-${n}.png` }); };
await shot('0-start');
const picks = ['pass', 'unsafe', 'unsafe', 'concern', 'concern'];
for (let i = 0; i < 5; i++) { await p.click(`#stage .stamp[data-v="${picks[i]}"]`); if (i === 1 || i === 2 || i === 3) await shot(`${i + 1}-judged`); await p.click('#stage .go'); }
await shot('6-decide'); await p.click('#stage .stamp[data-o="continue"]'); await shot('7-continue'); await p.click('#stage .stamp[data-o="narrow"]'); await shot('8-narrow');
const overflow = await p.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth);
console.log('errors:', errs.length ? errs : 'none', '| horizontal overflow:', overflow);
await b.close();
