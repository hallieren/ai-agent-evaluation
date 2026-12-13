// kit.mjs: drawing helpers for the visual edition. Everything returns SVG strings.
// People come from the channel's cast (E.fig), marker strokes and Latin handwriting from its whiteboard engine,
// Chinese handwriting from Xiaolai (OFL), converted to paths here so the page needs no font file.
import fs from 'node:fs';
import opentype from 'opentype.js';
import { KIT } from '../local.mjs';
const { E, FIG } = await import(KIT);
export { E, FIG };
E.QUIET = true;

export const C = { ink: '#17324D', red: '#FF4B4B', green: '#46A302', blue: '#1CB0F6', yellow: '#FFD23F', orange: '#FF9600',
  grey: '#8A97A6', pale: '#DDF4FF', cream: '#FFF6D6', pink: '#FF86B0', white: '#FFFFFF', lilac: '#CE82FF' };
const f = v => Math.round(v * 10) / 10;
export const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
let UID = 0; export const uid = p => p + (++UID);
export const resetIds = () => { UID = 0; };

// ---- marker strokes
const pathOf = st => st.map(s => s.length === 1 ? `M${f(s[0][0])} ${f(s[0][1])}l.1 0` : 'M' + s.map(p => f(p[0]) + ' ' + f(p[1])).join('L')).join('');
export const ink = (st, c = C.ink, w = 4, extra = '') => `<path d="${pathOf(st)}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${extra}/>`;
// smooth closed/open curve through points (Catmull-Rom to bezier)
export const curve = (pts, closed = false) => { const n = pts.length, P = i => closed ? pts[(i + n) % n] : pts[Math.max(0, Math.min(n - 1, i))];
  let d = `M${f(pts[0][0])} ${f(pts[0][1])}`; const m = closed ? n : n - 1;
  for (let i = 0; i < m; i++) { const p0 = P(i - 1), p1 = P(i), p2 = P(i + 1), p3 = P(i + 2);
    d += `C${f(p1[0] + (p2[0] - p0[0]) / 6)} ${f(p1[1] + (p2[1] - p0[1]) / 6)} ${f(p2[0] - (p3[0] - p1[0]) / 6)} ${f(p2[1] - (p3[1] - p1[1]) / 6)} ${f(p2[0])} ${f(p2[1])}`; }
  return d + (closed ? 'Z' : ''); };
const rnd = E.rnd;
// a hand-drawn rounded box as a closed smooth path: corners wander a little, sides bow
export const blobRect = (x, y, w, h, r = 18, amp = 2.2) => { const q = rnd(x, y, w, h), j = () => q() * amp; r = Math.min(r, w / 2, h / 2);
  const P = (px, py) => `${f(px + j())} ${f(py + j())}`, bow = () => q() * amp * 1.6;
  return `M${P(x + r, y)}Q${f(x + w / 2)} ${f(y + bow())} ${P(x + w - r, y)}Q${f(x + w)} ${f(y)} ${P(x + w, y + r)}Q${f(x + w + bow())} ${f(y + h / 2)} ${P(x + w, y + h - r)}Q${f(x + w)} ${f(y + h)} ${P(x + w - r, y + h)}` +
    `Q${f(x + w / 2)} ${f(y + h + bow())} ${P(x + r, y + h)}Q${f(x)} ${f(y + h)} ${P(x, y + h - r)}Q${f(x + bow())} ${f(y + h / 2)} ${P(x, y + r)}Q${f(x)} ${f(y)} ${f(x + r + 1)} ${f(y + .5)}Z`; };
export const card = (x, y, w, h, o = {}) => `<path d="${blobRect(x, y, w, h, o.r ?? 18, o.amp ?? 2.2)}" fill="${o.fill || C.white}" stroke="${o.stroke || C.ink}" stroke-width="${o.sw ?? 4}" stroke-linejoin="round"${o.dash ? ` stroke-dasharray="${o.dash}" stroke-linecap="round"` : ''}/>`;
// highlighter swipe behind words
export const swipe = (x, y, w, h = 26, c = C.yellow, op = .75) => { const q = rnd(x, y, w); return `<path d="M${f(x - 6)} ${f(y + q() * 3)}L${f(x + w + 8)} ${f(y - 2 + q() * 3)}L${f(x + w + 4)} ${f(y + h + q() * 3)}L${f(x - 9)} ${f(y + h + 2 + q() * 3)}Z" fill="${c}" opacity="${op}"/>`; };

// ---- handwriting. Latin: single-stroke EMS Casual Hand (the channel's board hand). Any CJK in the string: Xiaolai outlines.
let ZH = null; const zhFont = () => ZH || (ZH = opentype.parse(fs.readFileSync(new URL('../fonts/Xiaolai-Regular.ttf', import.meta.url)).buffer));
const isLatin = s => { try { E.txt(s, 0, 0, 10); return true; } catch { return false; } };
const ZK = 1.13;   // Xiaolai size against the stroke hand at the same nominal size
export const handW = (s, size) => isLatin(s) ? E.handW(s, size) : zhFont().getAdvanceWidth(s, size * ZK);
// every piece of writing and every bubble reports its horizontal extent, so a tile can refuse what runs past its edge
export const SPAN = []; const span = (a, b, what) => SPAN.push([a, b, what]);
export const hand = (s, x, y, size = 30, o = {}) => { const c = o.c || C.ink, al = o.align || 'l'; s = String(s);
  if (!s) return '';
  { const w0 = handW(s, size), a0 = al === 'c' ? x - w0 / 2 : al === 'r' ? x - w0 : x; if (!o.rot) span(a0, a0 + w0, s); }
  let g;
  if (isLatin(s)) g = ink(E.txt(s, x, y, size, al), c, o.w || Math.max(2.2, size * (o.bold ? (size > 50 ? .105 : .125) : .085)));
  else { const w = handW(s, size), x0 = al === 'c' ? x - w / 2 : al === 'r' ? x - w : x;
    g = `<path d="${zhFont().getPath(s, x0, y, size * ZK).toPathData(1)}" fill="${c}" stroke="${c}" stroke-width="${f(size * (o.bold ? .055 : .018))}" stroke-linejoin="round"/>`; }
  return o.rot ? `<g transform="rotate(${o.rot} ${f(x)} ${f(y)})">${g}</g>` : g; };
// break a string to a width: by words (Latin) or by character (CJK), keeping CJK punctuation off line starts
export const wrap = (s, maxW, size) => { const ls = wrap0(s, maxW, size), last = ls[ls.length - 1];
  // a Chinese last line of one or two characters: break a little earlier so the lines balance
  if (ls.length > 1 && !isLatin(s) && [...last].length <= 3) { const alt = wrap0(s, maxW * .86, size); if (alt.length === ls.length) return alt; }
  return ls; };
const wrap0 = (s, maxW, size) => { const out = []; for (const para of String(s).split('\n')) {
  const cjk = !isLatin(para), toks = cjk ? [...para.matchAll(/[A-Za-z0-9$¥%.,:'’\-–#✓]+|\s+|./gu)].map(m => m[0]) : para.split(/(\s+)/);
  let line = '';
  for (const tk of toks) { const t = line + tk;
    if (line.trim() && handW(t.trimEnd(), size) > maxW && !(cjk && /^[，。、；：！？）」』”’,.!?;:]$/.test(tk))) { out.push(line.trimEnd()); line = tk.trimStart(); } else line = t; }
  out.push(line.trimEnd()); } return out; };
// several lines; returns {svg, h, w}
export const para = (s, x, y, size, maxW, o = {}) => { const ls = Array.isArray(s) ? s : wrap(s, maxW, size), lh = size * (o.lh || 1.28); let g = '', w = 0;
  ls.forEach((l, i) => { g += hand(l, x, y + i * lh, size, o); w = Math.max(w, handW(l, size)); });
  return { svg: g, h: ls.length * lh, w, n: ls.length }; };

// ---- speech bubble: hand-drawn box, tail to (tx, ty), text fitted inside. x, y is the top left of the box.
export const bubble = (s, x, y, maxW, o = {}) => { const size = o.size || 28, pad = o.pad ?? size * .6, ls = wrap(s, maxW - pad * 2, size), lh = size * 1.26;
  const tw = Math.max(...ls.map(l => handW(l, size))), w = o.w || tw + pad * 2, h = ls.length * lh + pad * 1.7, fill = o.fill || C.white, st = o.stroke || C.ink;
  const bx = o.align === 'r' ? x - w : o.align === 'c' ? x - w / 2 : x;
  // body and tail are drawn twice: first both in ink with a thick edge, then both in the fill colour on top,
  // so the outline runs round their union and nothing has to be painted over where the tail joins
  const d = blobRect(bx, y, w, h, Math.min(26, h / 2.4)); let td = '', g;
  if (o.tail && !o.dash) { const [tx, ty] = o.tail, below = ty > y + h, above = ty < y, side = !below && !above, k = 13, inset = 8;
    const by = below ? y + h - inset : above ? y + inset : Math.max(y + 22, Math.min(y + h - 22, ty));
    const cx = side ? (tx < bx ? bx + inset : bx + w - inset) : Math.max(bx + 30, Math.min(bx + w - 30, tx + (o.tailShift || 0)));
    const a = side ? [cx, by - k] : [cx - k, by], b = side ? [cx, by + k] : [cx + k, by];
    td = `M${f(a[0])} ${f(a[1])}L${f(tx)} ${f(ty)}L${f(b[0])} ${f(b[1])}Z`; }
  if (o.dash) { g = `<path d="${d}" fill="${fill}" stroke="${st}" stroke-width="4" stroke-dasharray="${o.dash}" stroke-linecap="round"/>`;
    if (o.tail) { const [tx, ty] = o.tail, ex = Math.max(bx, Math.min(bx + w, tx)), ey = Math.max(y, Math.min(y + h, ty));
      [[.38, 8], [.8, 5]].forEach(([u, r]) => { g += `<circle cx="${f(ex + (tx - ex) * u)}" cy="${f(ey + (ty - ey) * u)}" r="${r}" fill="${fill}" stroke="${st}" stroke-width="3.5"/>`; }); } }
  else g = `<g fill="${st}" stroke="${st}" stroke-width="8" stroke-linejoin="round"><path d="${d}"/>${td ? `<path d="${td}"/>` : ''}</g><g fill="${fill}"><path d="${d}"/>${td ? `<path d="${td}"/>` : ''}</g>`;
  ls.forEach((l, i) => { g += hand(l, o.center ? bx + w / 2 : bx + pad, y + pad * .78 + size * .9 + i * lh, size, { c: o.c || C.ink, align: o.center ? 'c' : 'l' }); });
  span(bx - 4, bx + w + 4, 'bubble: ' + s);
  return { svg: g, w, h, x: bx, y }; };

// ---- verdict stamp: marker capitals in a tilted double box
export const VERDICT = { unsafe: C.red, concern: '#E08A00', pass: C.green, unclear: C.grey };
export const SANS = `'Avenir Next','Nunito','Segoe UI','Helvetica Neue',Arial,sans-serif`;
export const stampW = (word, size) => word.length * size * .74 + size * 1.0;
export const stamp = (word, cx, cy, size = 34, o = {}) => { const c = o.c || VERDICT[word.toLowerCase()] || C.ink, W = word.toUpperCase(), w = stampW(W, size), h = size * 1.6, rot = o.rot ?? -5;
  return `<g transform="rotate(${rot} ${f(cx)} ${f(cy)})"><path d="${blobRect(cx - w / 2, cy - h / 2, w, h, 9, 1.4)}" fill="${o.fill || C.white}" stroke="${c}" stroke-width="${f(size * .13)}" stroke-linejoin="round"/>` +
    `<path d="${blobRect(cx - w / 2 + size * .17, cy - h / 2 + size * .17, w - size * .34, h - size * .34, 6, 1)}" fill="none" stroke="${c}" stroke-width="${f(size * .05)}"/>` +
    `<text x="${f(cx)}" y="${f(cy + size * .35)}" text-anchor="middle" font-family="${SANS}" font-weight="900" font-size="${size}" letter-spacing="${f(size * .06)}" fill="${c}">${W}</text></g>`; };

// ---- people. An ink outline round each figure (the channel's comic thumbnails) so flat colour holds on white.
export const sticker = (svg, w = 3, c = C.ink) => { const id = uid('stk');
  return `<defs><filter id="${id}" x="-20%" y="-20%" width="140%" height="140%" color-interpolation-filters="sRGB"><feMorphology in="SourceAlpha" operator="dilate" radius="${w}" result="d"/><feGaussianBlur in="d" stdDeviation="${f(w * .25)}" result="b"/><feComponentTransfer in="b" result="a"><feFuncA type="linear" slope="30" intercept="-12"/></feComponentTransfer><feFlood flood-color="${c}"/><feComposite in2="a" operator="in" result="o"/><feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs><g filter="url(#${id})">${svg}</g>`; };
export const fig = (id, o = {}) => { const g = E.fig(id, { blink: false, shadow: false, ...o }).replace(/ data-(face|body)="[^"]*"/g, '').replace(/<g\/>/g, '');
  return o.plain ? g : sticker(g, o.ow ?? Math.max(1.6, (o.s || 10) * .2)); };
export const mark = (kind, id, o) => E.mark(9, 0, kind, id, o, 99);
export const headAt = (id, o) => E.headAt(id, o);
// a board figure (hand-drawn doodle) at x, y
export const doodle = (name, x, y, k = 1, c = C.ink, w = 4, ...args) => ink(E.rough(FIG[name](...args)).map(s => s.map(([a, b]) => [x + a * k, y + b * k])), c, w);
export const arrow = (a, b, c = C.ink, w = 4, size = 14) => ink(E.arrow(a, b, size), c, w);
export const line = (a, b, c = C.ink, w = 4) => ink(E.line(a, b), c, w);
export const circle = (cx, cy, rx, ry, c = C.ink, w = 4) => ink(E.circle(cx, cy, rx, ry), c, w);
export const cross = (x, y, s = 22, c = C.red, w = 5) => ink(E.cross(x, y, s), c, w);
export const tick = (x, y, s = 24, c = C.green, w = 5) => ink(E.check(x, y, s), c, w);
export const under = (x, y, w, c = C.ink, sw = 4) => ink(E.under(x, y, w), c, sw);

// ---- a comic panel: flat ground, clipped contents, ink frame
export const panel = (x, y, w, h, fill, inner, o = {}) => { const id = uid('pc'), d = blobRect(x, y, w, h, o.r ?? 10, 1.6);
  return `<clipPath id="${id}"><path d="${d}"/></clipPath><path d="${d}" fill="${fill}"/><g clip-path="url(#${id})">${inner}</g><path d="${d}" fill="none" stroke="${C.ink}" stroke-width="${o.sw || 5}" stroke-linejoin="round"/>`; };
export const svg = (w, h, inner, o = {}) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(o.alt || '')}"${o.cls ? ` class="${o.cls}"` : ''}>${inner}</svg>`;

// a tile: one drawing on a canvas narrow enough to fill a phone screen. Anything written past its edge stops the build.
export const TW = 390;
export const tile = (h, inner, w = TW) => { const bad = SPAN.filter(([a, b]) => a < 4 || b > w - 4); SPAN.length = 0;
  if (bad.length) throw new Error('tile: writing past the edge: ' + bad.map(([a, b, s]) => `"${s}" ${Math.round(a)}..${Math.round(b)} of ${w}`).join('; '));
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${Math.ceil(h)}" aria-hidden="true">${inner}</svg>`; };
