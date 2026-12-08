#!/usr/bin/env python3
# Tela "Sete pontos de contato" com a loja 3D: recorta o render (fundo transparente), grava assets/3d/loja-contato.webp
# e monta src/s08-contato.html com os 7 pinos na foto e as setas saindo de cada rótulo até a área.
# Rodar da raiz: python3 fonte/contato-3d.py [render.png]   (padrão: pdv3d/renders/deck/loja-contato.png)
import json, pathlib, sys
from PIL import Image

R = pathlib.Path(__file__).resolve().parent.parent
png = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else R / 'pdv3d/renders/deck/loja-contato.png'
pinos = json.loads(png.with_name(png.stem + '-pinos.json').read_text())

im = Image.open(png).convert('RGBA')
W0, H0 = im.size
# a sombra rala do piso deixa um retângulo claro em volta da loja: corta o alfa baixo
a = im.split()[3].point(lambda v: 0 if v < 60 else v)
im.putalpha(a)
bx0, by0, bx1, by1 = a.getbbox()
pad = 6
bx0, by0, bx1, by1 = max(0, bx0 - pad), max(0, by0 - pad), min(W0, bx1 + pad), min(H0, by1 + pad)
im.crop((bx0, by0, bx1, by1)).save(R / 'assets/3d/loja-contato.webp', quality=86, method=6)
cw, ch = bx1 - bx0, by1 - by0

# palco dentro do .v-corpo: 1408 x ALT px
LARG, ALT = 1408, 590
ih = 576
iw = round(ih * cw / ch)
il, it = round((LARG - iw) / 2), round((ALT - ih) / 2)


AJUSTE = {'2': (-46, -6), '3': (16, 16), '5': (-34, 26)}   # 2 e 3 ficam lado a lado; o 5 sai de cima da placa MERCEARIA


def pino(k):
    x, y = pinos[k]
    dx, dy = AJUSTE.get(k, (0, 0))
    return il + (x / 100 * W0 - bx0) / cw * iw + dx, it + (y / 100 * H0 - by0) / ch * ih + dy


TXT = {
    '1': ('Entrada e corredor', '', 'O lembrete aparece toda semana, antes da lista.'),
    '2': ('Ponto natural', 'gôndola de carnes salgadas', 'Onde o shopper já procura e decide o corte.'),
    '3': ('Degustação', 'ao lado do setor', 'Provar e ver a dessalga tira o medo do preparo.'),
    '4': ('Açougue', '', 'No balcão de carnes ele já pensa no almoço.'),
    '5': ('Mercearia', 'feijão, arroz e flocão', 'Quem leva o complemento já decidiu a refeição.'),
    '6': ('Ponto extra', 'ponta de gôndola e ilha', 'Alcança quem não passa no setor e dá volume nas ondas.'),
    '7': ('Caixa', '', 'Última decisão da visita: lembrete e impulso.'),
}
ROT_W, ROT_H = 262, 128
# rótulos: os 3 pinos mais à esquerda ficam com rótulo à esquerda, os outros 4 à direita
por_x = sorted('1234567', key=lambda k: pino(k)[0])
lados = {'e': por_x[:3], 'd': por_x[3:]}
pos = {}
for lado, ks in lados.items():
    ks = sorted(ks, key=lambda k: pino(k)[1])
    if lado == 'd':                      # 4 rótulos: distribui na altura toda, na ordem dos pinos
        ys = [i * (ALT - ROT_H) / (len(ks) - 1) for i in range(len(ks))]
    else:                                # 3 rótulos: na altura do pino, sem encostar
        ys, ult = [], -999
        for k in ks:
            y = min(max(pino(k)[1] - ROT_H / 2, ult + ROT_H + 14, 0), ALT - ROT_H)
            ys.append(y)
            ult = y
    for k, y in zip(ks, ys):
        pos[k] = (0 if lado == 'e' else LARG - ROT_W, y, lado)

ordem_d = {k: i for i, k in enumerate('1234567')}
rot_html, setas, pins_html = [], [], []
for k in '1234567':
    x, y, lado = pos[k]
    t, sub, p = TXT[k]
    d = 4 + ordem_d[k] * 1.6
    rot_html.append(
        f'<div class="ct9-r {lado}" style="left:{x:.0f}px;top:{y:.0f}px;--d:{d:.1f}" data-a="{"esq" if lado == "e" else "dir"}">'
        f'<b class="n">{k}</b><h3>{t}</h3>' + (f'<small>{sub}</small>' if sub else '') + f'<p>{p}</p></div>')
    px, py = pino(k)
    ax = x + ROT_W + 8 if lado == 'e' else x - 8
    ay = y + 30
    # curva: sai na horizontal do rótulo e chega no pino
    c1x = ax + (90 if lado == 'e' else -90)
    dx, dy = px - ax, py - ay
    dist = (dx * dx + dy * dy) ** .5
    fx, fy = px - dx / dist * 22, py - dy / dist * 22      # para antes do pino
    comp = round(dist * 1.25)
    setas.append(f'<path class="v-desenha" style="--len:{comp};--d:{d + .8:.1f}" d="M{ax:.0f} {ay:.0f} C{c1x:.0f} {ay:.0f} {fx - dx * .25:.0f} {fy - dy * .25:.0f} {fx:.0f} {fy:.0f}" marker-end="url(#ct9-ponta)"/>')
    pins_html.append(f'<span class="ct9-p{" forte" if k == "2" else ""}" style="left:{px:.0f}px;top:{py:.0f}px;--d:{d + .4:.1f}" data-a="zoom"><i>{k}</i></span>')

palco = (
    f'      <div class="ct9" style="height:{ALT}px">\n'
    f'        <img class="ct9-loja" src="assets/3d/loja-contato.webp" alt="Loja em 3D com o percurso do shopper e as sete áreas de contato" '
    f'style="left:{il}px;top:{it}px;width:{iw}px;height:{ih}px;--d:1" data-a="zoom">\n'
    f'        <svg class="ct9-setas" viewBox="0 0 {LARG} {ALT}" aria-hidden="true"><defs><marker id="ct9-ponta" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z"/></marker></defs>'
    + ''.join(setas) + '</svg>\n        ' + '\n        '.join(pins_html) + '\n        ' + '\n        '.join(rot_html) + '\n      </div>\n')

s = (R / 'src/s08-contato.html').read_text()
ini = s.index('      <div class="ct8-planta"') if '      <div class="ct8-planta"' in s else s.index('      <div class="ct9"')
fim = s.index('    </div>\n    <p class="fonte">')
s = s[:ini] + palco + s[fim:]
s = s.replace('<!-- 08 · pontos de contato da loja com o consumidor e o porquê (sem peças) -->',
              '<!-- 08 · pontos de contato na loja 3D (render de pdv3d/blender/loja-real.py; gerado por fonte/contato-3d.py) -->')
import re
s = re.sub(r'<p class="fonte">.*?</p>', '<p class="fonte">Fonte: planejamento 75 LAB sobre a jornada de compra (8 dúvidas do shopper) e o briefing Friboi. Loja 3D: modelo “Supermarket 2” de Pasha (Sketchfab, licença CC BY 4.0), aberto e sem a marca da rede; açougue, carnes salgadas, placas e peças da campanha modelados pela 75 LAB. A numeração segue o caminho do shopper.</p>', s, flags=re.S)
(R / 'src/s08-contato.html').write_text(s)
print('imagem', iw, 'x', ih, '· pinos', {k: tuple(round(v) for v in pino(k)) for k in '1234567'})
