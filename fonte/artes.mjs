// Fotografa cada .peca de fonte/artes.html em assets/pecas/arte-<id>.png (fundo transparente no selo).
import { chromium } from '/Volumes/hd caique becker/Mac Caique/Projetos/ariuno-videos/node_modules/playwright/index.mjs';
import { fileURLToPath } from 'node:url';
const raiz = fileURLToPath(new URL('..', import.meta.url));
const nav = await chromium.launch({ channel: 'chrome' });
const pg = await nav.newPage({ viewport: { width: 2000, height: 1400 } });
await pg.goto('file://' + raiz + 'fonte/artes.html', { waitUntil: 'networkidle' });
await pg.evaluate(() => document.fonts.ready); await pg.waitForTimeout(400);
const ids = await pg.$$eval('.peca', ps => ps.map(p => p.id));
for (const id of ids) { if (id === 'selo') await pg.evaluate(() => { document.body.style.background = 'transparent'; document.documentElement.style.background = 'transparent'; }); const el = await pg.$('#' + id); await el.screenshot({ path: raiz + 'assets/pecas/arte-' + id + '.png', omitBackground: id === 'selo' }); console.log('arte', id); }
await nav.close();
