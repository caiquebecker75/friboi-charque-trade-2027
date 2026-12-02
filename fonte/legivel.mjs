// Confere legibilidade em todas as telas (estado final, ?pdf=1): texto abaixo de 13 px (12 px na linha de fonte)
// e contraste abaixo de 4,5:1 (3:1 para texto de 24 px ou mais) contra o fundo sólido mais próximo.
//   node fonte/legivel.mjs "file://$PWD/index.html"
import { chromium } from '/Volumes/hd caique becker/Mac Caique/Projetos/ariuno-videos/node_modules/playwright/index.mjs';
const URL = process.argv[2];
const nav = await chromium.launch({ channel: 'chrome' });
const pg = await nav.newPage({ viewport: { width: 1600, height: 900 } });
await pg.goto(URL + '?pdf=1#1', { waitUntil: 'networkidle' });
await pg.evaluate(() => document.fonts.ready);
const total = await pg.evaluate(() => document.querySelectorAll('.tela').length);
let ruins = 0;
for (let n = 1; n <= total; n++) {
  await pg.evaluate((n) => { location.hash = '#' + n; }, n);
  await pg.waitForTimeout(250);
  const r = await pg.evaluate((n) => {
    const t = document.querySelectorAll('.tela')[n - 1];
    const rgb = (s) => { const m = s.match(/[\d.]+/g); return m ? m.map(Number) : [0, 0, 0, 0]; };
    const lum = ([r, g, b]) => { const f = (c) => { c /= 255; return c <= .03928 ? c / 12.92 : Math.pow((c + .055) / 1.055, 2.4); }; return .2126 * f(r) + .7152 * f(g) + .0722 * f(b); };
    const mistura = (c, fundo) => { const a = c[3] ?? 1; return [0, 1, 2].map((i) => c[i] * a + fundo[i] * (1 - a)); };
    // fundo: sobe pelos ancestrais acumulando camadas semitransparentes até achar uma opaca
    const fundoDe = (el) => {
      const camadas = []; let e = el;
      while (e && e !== document.documentElement) {
        const cs = getComputedStyle(e);
        if (cs.backgroundImage && cs.backgroundImage.includes('url(') && e !== t) return null; // texto sobre imagem: não dá para medir
        const c = rgb(cs.backgroundColor); const a = c.length > 3 ? c[3] : 1;
        if (a > 0) { camadas.push(c.length > 3 ? c : [...c, 1]); if (a >= .99) break; }
        e = e.parentElement;
      }
      let base = [255, 255, 255];
      for (let i = camadas.length - 1; i >= 0; i--) base = mistura(camadas[i], base);
      return base;
    };
    const sobreImagem = (el) => { const r = el.getBoundingClientRect(); const cx = r.left + r.width / 2, cy = r.top + r.height / 2; const pilha = document.elementsFromPoint(cx, cy); for (const p of pilha) { if (p === el || el.contains(p) || p.contains(el)) continue; if (p.tagName === 'IMG' || p.tagName === 'VIDEO') return true; } return false; };
    const out = [];
    const els = [...t.querySelectorAll('*')].filter((e) => {
      if (!e.offsetParent && getComputedStyle(e).position !== 'fixed') return false;
      if (e.closest('aside,.v-fundo,svg,[aria-hidden="true"]')) return false;
      return [...e.childNodes].some((c) => c.nodeType === 3 && c.textContent.trim().length > 1);
    });
    for (const e of els) {
      const cs = getComputedStyle(e); const fs = parseFloat(cs.fontSize);
      const txt = [...e.childNodes].filter((c) => c.nodeType === 3).map((c) => c.textContent.trim()).join(' ').slice(0, 38);
      const minimo = e.closest('.fonte') ? 12 : 13;
      if (fs < minimo - .01) out.push(`PEQUENO ${fs}px "${txt}"`);
      let op = 1; for (let p = e; p && p !== t; p = p.parentElement) op *= +getComputedStyle(p).opacity;
      const fundo = fundoDe(e);
      if (!fundo) continue;
      if (sobreImagem(e)) continue;
      const cor = mistura([...rgb(cs.color).slice(0, 3), (rgb(cs.color)[3] ?? 1) * op], fundo);
      const L1 = lum(cor), L2 = lum(fundo); const k = (Math.max(L1, L2) + .05) / (Math.min(L1, L2) + .05);
      const grande = fs >= 24 || (fs >= 18.5 && +cs.fontWeight >= 700);
      if (k < (grande ? 3 : 4.5) && !e.closest('.fonte')) out.push(`CONTRASTE ${k.toFixed(2)} ${fs}px "${txt}"`);
      if (e.closest('.fonte') && k < 3) out.push(`FONTE APAGADA ${k.toFixed(2)} "${txt}"`);
    }
    return [t.dataset.titulo, [...new Set(out)]];
  }, n);
  if (r[1].length) { ruins++; console.log(`tela ${n} · ${r[0]}\n  ` + r[1].slice(0, 12).join('\n  ')); }
}
console.log(`${ruins} telas com problema de ${total}`);
await nav.close();
