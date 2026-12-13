// shot.mjs <html> <png> [width] [fullpage=1]: screenshot with the Chromium playwright has
import { createRequire } from 'node:module'; import { PW_ROOT, CHROME } from './local.mjs';
const require = createRequire(PW_ROOT);
const { chromium } = require('playwright');
const [,, html, png, w = '860', clip] = process.argv;
const b = await chromium.launch({ executablePath: CHROME }); const p = await b.newPage({ viewport: { width: +w, height: 900 }, deviceScaleFactor: 1.5 });
await p.goto(html.startsWith('http') ? html : 'file://' + html); await p.waitForTimeout(300);
if (clip) { const [y, h] = clip.split(',').map(Number); await p.screenshot({ path: png, clip: { x: 0, y, width: +w, height: h }, fullPage: true }); }
else await p.screenshot({ path: png, fullPage: true });
await b.close();
