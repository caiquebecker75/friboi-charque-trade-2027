#!/usr/bin/env python3
# Monta index.html, assets/deck.css e assets/deck.js a partir de src/. Rodar da raiz: python3 fonte/build.py
# Atalho nas telas: {{marcas claro|(03)|Objetivo}} ou {{marcas escuro|(03)|Objetivo}} vira o cabeçalho com as duas marcas.
import pathlib, time, re
R = pathlib.Path(__file__).resolve().parent.parent
S = R / 'src'
v = time.strftime('%Y%m%d%H%M%S')
(R / 'versao.txt').write_text(v + '\n')


def marcas(m):
    tema, num, rot = m.group(1), m.group(2).strip(), m.group(3).strip()
    fb = 'assets/kv/friboi-br.webp' if tema == 'escuro' else 'assets/kv/friboi-vm.webp'
    lab = 'assets/logos/logo-branco.svg' if tema == 'escuro' else 'assets/logos/logo-preto.png'
    eb = f'<span class="eyebrow"><b>{num}</b> {rot}</span>' if rot else ''
    return (f'<div class="marcas"><div class="par"><img class="bd" src="{fb}" alt="Logo Friboi"><span class="x">×</span>'
            f'<img class="lab" src="{lab}" alt="Logo 75 LAB"><span class="vt">+ Vouchtrade</span></div>{eb}</div>')


telas = ''.join((S / f).read_text() for f in sorted(p.name for p in S.glob('s[0-9]*.html')))
telas = re.sub(r'\{\{marcas (claro|escuro)\|([^|]*)\|([^}]*)\}\}', marcas, telas)
shell = (S / 'shell.html').read_text()
html = shell.replace('__TELAS__', telas).replace('__VERSAO__', v)
(R / 'index.html').write_text(html)
css_lista = ['base.css', 'quem.css', 'telas.css'] + sorted(p.name for p in S.glob('v[0-9]*.css')) + ['celular.css']
css = ''.join((S / f).read_text() for f in css_lista if (S / f).exists())
(R / 'assets/deck.css').write_text(css)
(R / 'assets/deck.js').write_text((S / 'deck.js').read_text())
tudo = html + css + (R / 'assets/deck.js').read_text()
bad = [x for x in ('—', '–') if x in tudo]
n = html.count('<section class="tela')
rot = html.count('<aside class="roteiro"')
print('telas', n, '· roteiros', rot, '· versão', v, '· TRAVESSÃO!' if bad else '· sem travessão')
for m in re.finditer(r'(?:a definir|lorem|TBD|XXX|\[__|\{\{)', html, re.I):
    print('TEXTO PROVISÓRIO:', html[max(0, m.start() - 40):m.end() + 40].replace('\n', ' '))
# imagens que não existem
for m in set(re.findall(r'(?:src|data-amplia|data-src)="(assets/[^"?]+)[^"]*"', html)):
    if not (R / m).exists():
        print('IMAGEM FALTANDO:', m)
