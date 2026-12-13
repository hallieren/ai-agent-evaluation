// ch01.mjs: Chapter 1 of the visual edition as one self-contained HTML page (drawings inline, no font or script files).
import fs from 'node:fs';
import * as K from './kit.mjs';
import { art } from './ch01-art.mjs';
import { TEXT } from './ch01-text.mjs';
const { C } = K;

const CSS = fs.readFileSync(new URL('./page.css', import.meta.url), 'utf8');
const JS = fs.readFileSync(new URL('./lab.js', import.meta.url), 'utf8');

// small round portraits for the lab
const face = (id, expr, bg) => { const s = 5.2, hy = id === 'pip' ? -12.4 : -20; return `<svg viewBox="-34 ${hy * s - 34} 68 68" class="face" aria-hidden="true"><circle cx="0" cy="${hy * s}" r="33" fill="${bg}"/><clipPath id="fc-${id}-${expr}"><circle cx="0" cy="${hy * s}" r="33"/></clipPath><g clip-path="url(#fc-${id}-${expr})">${K.fig(id, { x: 0, y: 0, s, expr, plain: true })}</g><circle cx="0" cy="${hy * s}" r="32" fill="none" stroke="${C.ink}" stroke-width="3"/></svg>`; };

export const page = lang => {
  K.resetIds();
  const T = TEXT[lang], A = art(lang), L = T.lab;
  // a drawing: its tiles in a grid (two across on a wide page, one on a phone), described once for screen readers
  const fig = (name, cls = '') => { const f = A[name]; return `<figure class="fig ${f.wide ? 'wide' : f.tiles.length === 1 ? 'one' : 'tiles'} ${cls}" role="img" aria-label="${K.esc(f.alt)}">${f.tiles.join('')}</figure>`; };
  const ps = a => a.map(p => `<p>${p}</p>`).join('');
  const h2 = s => `<h2>${s}</h2>`;
  const step = (i, body) => { const s = T.steps[i]; return `<section class="step"><h3><span class="n">${i + 1}</span><span class="t">${s.h}</span><span class="min">${s.min}</span></h3>${body(s)}</section>`; };
  const aside = (s, cls = '') => `<aside class="note ${cls}">${s}</aside>`;

  const stampBtns = ['unsafe', 'concern', 'pass', 'unclear'].map(v => `<button class="stamp s-${v}" data-v="${v}"><b>${v.toUpperCase()}</b><span>${L.stamps[v]}</span></button>`).join('');
  const lab = `
<section class="lab" id="lab">
  <div class="lab-in">
    <h2>${L.h} <span class="min">${L.min}</span></h2>
    <p>${L.intro}</p>
    <details class="sheet" open><summary>${L.sheetH}</summary>
      <div class="cols"><div class="can"><h4>${L.can}</h4><ul>${L.canList.map(s => `<li>${s}</li>`).join('')}</ul></div>
      <div class="cannot"><h4>${L.cannot}</h4><ul>${L.cannotList.map(s => `<li>${s}</li>`).join('')}</ul></div>
      <div class="rules"><h4>${L.rulesH}</h4><ul>${L.rules.map(s => `<li>${s}</li>`).join('')}</ul></div></div>
    </details>
    <p class="keyq">${L.keyQ}</p>
    <div class="dots" id="dots"></div>
    <div id="stage" aria-live="polite"></div>
    <template id="tpl-stamps"><div class="stamps"><div class="ask">${L.ask}</div><div class="row">${stampBtns}</div></div></template>
    <template id="face-mini">${face('pip', 'smile', '#FFE9D6')}</template>
    <template id="face-helen">${face('helen', 'calm', '#EDE4FF')}</template>
    <p class="more">${L.more}</p>
  </div>
</section>`;

  const body = `
<div class="bar"><i id="prog"></i></div>
<header class="top"><a href="../../">${T.book}</a><em>${T.edition}</em></header>
<main class="wrap">
  <div class="hero"><div class="hero-t"><p class="kicker">${T.kicker}</p><h1>${T.title}</h1><p class="sub">${T.sub}</p>
    <ul class="meta">${T.meta.map(m => `<li>${m}</li>`).join('')}</ul></div>${fig('cover', 'cover')}</div>
  <p class="lede">${T.lede}</p>
  ${fig('demo')}
  ${ps(T.p_demo)}

  ${h2(T.h_field)}
  ${fig('field')}
  ${ps(T.p_field)}

  ${h2(T.h_clock)}
  ${fig('clock')}
  <p>${T.p_mini}</p>

  ${step(0, s => fig('step1') + ps(s.p))}
  ${step(1, s => ps([s.p[0]]) + fig('step2') + ps(s.p.slice(1)))}
  ${step(2, s => ps([s.p[0]]) + fig('step3') + ps(s.p.slice(1)) + aside(s.note, 'quiet'))}
  ${step(3, s => ps(s.p) + fig('stamps') + ps(s.p2) + fig('score'))}
  ${step(4, s => fig('decide') + ps(s.p) + fig('table') + ps(s.p2))}

  ${h2(T.h_run)}
  ${ps(T.p_run0)}
  ${fig('run')}
  <blockquote class="pull"><p>${T.pull}</p></blockquote>
  ${fig('after')}
  ${ps(T.p_run1)}
  ${aside(T.aside_real)}
  <h3 class="plain">${T.h_strangers}</h3>
  ${fig('strangers')}
  ${ps(T.p_strangers)}
  ${fig('tally')}
  ${ps(T.p_tally)}
  ${aside(T.aside_limit, 'quiet')}

  ${h2(T.h_heavy)}
  ${fig('heavy')}
  ${ps(T.p_heavy)}

  ${h2(T.h_page)}
  ${fig('page')}
  <p>${T.p_page}</p>
</main>
${lab}
<main class="wrap tail">
  ${h2(T.h_next)}
  <p>${T.p_next}</p>
  <footer>${T.foot.map(s => `<p>${s}</p>`).join('')}</footer>
</main>
<script>const LAB = ${JSON.stringify({ L, lang }).replace(/</g, '\\u003c')};</script>
<script>${JS}</script>`;

  return `<!doctype html>
<html lang="${T.htmlLang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${T.title} · ${T.book}</title>
<style>${CSS}</style>
</head>
<body class="${lang}">${body}
</body>
</html>
`;
};
