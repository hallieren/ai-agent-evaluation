// sheet.mjs <outdir> [names...]: EN and ZH drawings side by side, one png per drawing, for review
import fs from 'node:fs'; import { createRequire } from 'node:module'; import { PW_ROOT, CHROME } from './local.mjs'; import { art } from './src/ch01-art.mjs';
const require = createRequire(PW_ROOT);
const { chromium } = require('playwright');
const [,, out, ...names] = process.argv;
const en = art('en'), zh = art('zh');
const keys = names.length ? names : Object.keys(en);
const grid = f => `<div style="width:620px;display:grid;grid-template-columns:${f.wide || f.tiles.length === 1 ? '1fr' : '1fr 1fr'};gap:12px;align-items:start">${f.tiles.join('')}</div>`;
fs.writeFileSync(`${out}/sheet.html`, `<style>svg{display:block;width:100%;height:auto;outline:1px dotted #ccd}</style><body style="margin:0;background:#fff;width:1270px">` + keys.map(k => `<div id="${k}" style="display:flex;gap:26px;padding:8px 0;border-bottom:2px dashed #bbb">${grid(en[k])}${grid(zh[k])}</div>`).join('') + '</body>');
const b = await chromium.launch({ executablePath: CHROME });
const p = await b.newPage({ viewport: { width: 1270, height: 900 }, deviceScaleFactor: 1 });
await p.goto('file://' + `${out}/sheet.html`); await p.waitForTimeout(300);
for (const k of keys) await (await p.$('#' + k)).screenshot({ path: `${out}/s-${k}.png` });
await b.close();
