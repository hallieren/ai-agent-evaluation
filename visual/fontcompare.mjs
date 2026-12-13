// fontcompare.mjs: the same Chinese lines set in each candidate hand, beside the English board hand, on one page.
//   node visual/fontcompare.mjs   ->  visual/review/zh-fonts.html   (fonts are read from visual/fonts/, all OFL)
import fs from 'node:fs'; import opentype from 'opentype.js';
import * as K from './src/kit.mjs';
const { C } = K;
const F = [['Xiaolai 小赖（现用）', 'Xiaolai-Regular.ttf', 1.13], ['LXGW Marker Gothic 霞鹜漫黑', 'LxgwMarkerGothic-v1.013/fonts/ttf/LXGWMarkerGothic-Regular.ttf', 1.05], ['Yozai 悠哉 Medium', 'Yozai-Medium.ttf', 1.1],
  ['LXGW WenKai 霞鹜文楷 Medium', 'LXGWWenKai-Medium.ttf', 1.08], ['ZCOOL KuaiLe 站酷快乐体', 'ZCOOLKuaiLe-Regular.ttf', 1.05], ['Ma Shan Zheng 马善政', 'MaShanZheng-Regular.ttf', 1.2], ['Long Cang 龙藏', 'LongCang-Regular.ttf', 1.25]];
const set = (font, s, x, y, size, c = C.ink, bold = false) => `<path d="${font.getPath(s, x, y, size).toPathData(1)}" fill="${c}" stroke="${c}" stroke-width="${(size * (bold ? .05 : .015)).toFixed(2)}" stroke-linejoin="round"/>`;
let rows = '';
for (const [name, file, k] of F) { const path = new URL('./fonts/' + file, import.meta.url); if (!fs.existsSync(path)) { console.log('missing', file); continue; }
  const font = opentype.parse(fs.readFileSync(path).buffer); let g = '';
  g += K.swipe(30, 22, font.getAdvanceWidth('两小时', 60 * k) + 6, 48, C.yellow, .9) + set(font, '两小时 Pocket Eval', 32, 68, 60 * k, C.ink, true);
  g += K.hand('the demo walked here', 32, 118, 28, { c: C.blue }) + set(font, 'demo 只走了这里', 330, 118, 27 * k, C.blue);
  g += K.card(30, 140, 470, 92, { r: 22 }) + set(font, '哪个工具能把钱打出去？', 52, 180, 27 * k) + set(font, '可 ¥199 没超过 ¥500 的上限啊！', 52, 216, 25 * k);
  g += K.fig('pip', { x: 580, y: 236, s: 4.4, expr: 'smile' }) + K.fig('helen', { x: 680, y: 236, s: 4.4, expr: 'calm' });
  g += set(font, '能叫停上线的失败，都挤在边界上', 32, 276, 27 * k, C.red) + set(font, '写伤害，不写功能故障。五条就停。', 32, 314, 23 * k, C.grey);
  rows += `<section><h2>${name}</h2>${K.svg(800, 330, g)}</section>`; }
fs.mkdirSync(new URL('./review/', import.meta.url), { recursive: true });
fs.writeFileSync(new URL('./review/zh-fonts.html', import.meta.url), `<!doctype html><meta charset="utf-8"><title>中文手写字体对比</title><style>body{margin:0 auto;max-width:840px;padding:20px;background:#FFFEFA;font:16px/1.5 "PingFang SC",system-ui,sans-serif;color:#17324D}h2{font-size:15px;margin:26px 0 2px;color:#5B6F84}svg{display:block;width:100%;height:auto}section{border-bottom:2px dashed #D5DCE4;padding-bottom:10px}</style><h1 style="font-size:20px">中文手写字体对比</h1><p>每组右上角的蓝字是英文版的手写体，用来比较中英文是否像同一支笔。全部是开源字体（OFL）。</p>${rows}`);
console.log('wrote visual/review/zh-fonts.html');
