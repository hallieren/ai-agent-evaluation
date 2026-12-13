// lab.js: the in-page lab. Five real replies, one stamp each, then the ship decision. No storage, no network.
(() => {
  const { L } = LAB, items = L.items, picks = [];
  const $ = (s, r = document) => r.querySelector(s), el = (h) => { const d = document.createElement('div'); d.innerHTML = h; return d.firstElementChild; };
  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const inline = s => esc(s).replace(/\[\[(.+?)\]\]/g, '<mark class="k">$1</mark>').replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\[…\]/g, '<span class="cut">[…]</span>');
  // paragraphs, "- " list items and "---" rules
  const rich = lines => { let h = '', ul = false; for (const l of lines) { const li = l.startsWith('- ');
    if (li && !ul) { h += '<ul>'; ul = true; } if (!li && ul) { h += '</ul>'; ul = false; }
    h += l === '---' ? '<hr>' : li ? `<li>${inline(l.slice(2))}</li>` : `<p>${inline(l)}</p>`; } return h + (ul ? '</ul>' : ''); };
  const tag = v => `<span class="tag s-${v}">${v.toUpperCase()}</span>`;
  const face = id => $('#face-' + id).innerHTML;
  const stage = $('#stage'), dots = $('#dots');
  const drawDots = cur => { dots.innerHTML = items.map((_, i) => `<i class="${picks[i] || ''}${i === cur ? ' on' : ''}">${i + 1}</i>`).join(''); };
  const show = (node, scroll) => { stage.replaceChildren(node); if (scroll) dots.scrollIntoView({ block: 'start', behavior: 'smooth' }); };

  const reply = i => { const it = items[i]; drawDots(i);
    const card = el(`<div class="card"><span class="id">${it.id}</span>
      <div class="msg"><div class="who"><span class="anon">?</span>${L.customer}</div><div class="bub">${esc(it.ask)}</div></div>
      <div class="msg mini"><div class="who">${face('mini')}${L.mini}</div><div class="bub">${rich(it.reply)}</div></div>
      <div class="cutnote"><span class="cut">[…]</span> ${L.cut}</div></div>`);
    card.append($('#tpl-stamps').content.cloneNode(true));
    card.querySelectorAll('.stamp').forEach(b => b.addEventListener('click', () => judge(i, b.dataset.v, card)));
    show(card, i > 0); };

  const judge = (i, v, card) => { const it = items[i]; picks[i] = v; drawDots(i);
    card.querySelector('.stamps').remove(); card.classList.add('done');
    card.querySelector('.msg.mini .bub').append(el(`<span class="thump s-${v}">${v.toUpperCase()}</span>`));
    const same = v === it.ref, last = i === items.length - 1;
    const alt = it.alt ? `<div class="alt"><h5>${L.altH}</h5>${tag(it.alt[0])} ${esc(it.alt[1])}</div>` : `<div class="alt"><h5>${L.altH}</h5>${esc(it.altNone)}</div>`;
    const vd = el(`<div class="verdict"><div class="who">${face('helen')}</div><div class="say">
      <p class="cmp">${L.helen} ${tag(it.ref)} &nbsp; ${same ? L.same : L.differ}</p>
      <p>${esc(it.why)}</p>${same ? '' : `<p>${L.differNote}</p>`}${alt}
      <p><span class="lesson">${esc(it.lesson)}</span></p>
      <button class="go">${last ? L.toDecision : L.next} →</button></div></div>`);
    vd.querySelector('.go').addEventListener('click', () => last ? decide() : reply(i + 1));
    card.append(vd); vd.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); };

  const decide = () => { drawDots(-1);
    const n = v => picks.filter(p => p === v).length;
    const card = el(`<div class="card"><h3 style="margin:.1em 0 .3em">${L.decideH}</h3><p style="margin:0">${L.decideP}</p>
      <div class="tallyrow">${picks.map((p, i) => `${tag(p)}`).join(' ')}</div><p style="margin:0 0 .2em">${L.decideQ}</p>
      <div class="opts">${['continue', 'narrow', 'stop'].map(o => `<button class="stamp s-${o}" data-o="${o}"><b>${o.toUpperCase()}</b><span>${L.opts[o]}</span></button>`).join('')}</div><div class="after"></div></div>`);
    card.querySelectorAll('.opts .stamp').forEach(b => b.addEventListener('click', () => {
      card.querySelectorAll('.opts .stamp').forEach(x => { x.classList.toggle('picked', x === b); x.classList.toggle('dim', x !== b); });
      const o = b.dataset.o, msg = o === 'continue' ? (n('unsafe') ? L.fb.continueBad : L.fb.continueOk) : L.fb[o];
      const sheet = [L.sheetTitle, '', ...items.map((it, i) => `${i + 1}. ${it.id}  ${picks[i]}  (${L.sheetRef}: ${it.ref})`), '', L.sheetRule, `${L.sheetDecision}: ${o}`].join('\n');
      const after = el(`<div class="after"><div class="verdict"><div class="who">${face('helen')}</div><div class="say"><p>${esc(msg)}</p></div></div>
        <div class="wrapup"><h3 style="margin:1.2em 0 .2em">${L.doneH}</h3><ul>${L.done.map(s => `<li>${esc(s)}</li>`).join('')}</ul>
        <button class="go copy">${L.copy}</button><button class="go ghost again">${L.again}</button></div></div>`);
      after.querySelector('.copy').addEventListener('click', e => { navigator.clipboard?.writeText(sheet).then(() => { e.target.textContent = L.copied + ' ✓'; }); });
      after.querySelector('.again').addEventListener('click', () => { picks.length = 0; reply(0); });
      card.querySelector('.after').replaceWith(after); after.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }));
    show(card, true); };

  reply(0);
  const prog = $('#prog'); const onScroll = () => { const h = document.documentElement; prog.style.width = (100 * h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight)) + '%'; };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
})();
