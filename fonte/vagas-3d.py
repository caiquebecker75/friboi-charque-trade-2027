#!/usr/bin/env python3
# Renders 3D das vagas das telas de ativação, gôndola e loja (pdv3d/renders/deck) -> assets/3d/*.webp, com fundo transparente.
# Na loja, reposiciona os pinos A a D (pdv3d/renders/deck/loja-pinos.json) no recorte e reescreve os pinos de src/s20-mapa.html.
# Rodar da raiz: python3 fonte/vagas-3d.py && python3 fonte/build.py
import json, pathlib, re
from PIL import Image

R = pathlib.Path(__file__).resolve().parent.parent
DK = R / 'pdv3d' / 'renders' / 'deck'
OUT = R / 'assets' / '3d'


def recorta(im, folga=.02):
    a = im.getchannel('A').point(lambda v: 255 if v > 6 else 0)
    x0, y0, x1, y1 = a.getbbox()
    p = round(max(x1 - x0, y1 - y0) * folga)
    return (max(0, x0 - p), max(0, y0 - p), min(im.width, x1 + p), min(im.height, y1 + p))


def encaixa(im, W, H, caixa=None):
    """recorta pelo conteúdo e centraliza num quadro transparente W x H; devolve a imagem e a transformação"""
    caixa = caixa or recorta(im)
    c = im.crop(caixa)
    s = min(W / c.width, H / c.height)
    c = c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS)
    t = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ox, oy = (W - c.width) // 2, (H - c.height) // 2
    t.paste(c, (ox, oy), c)
    return t, (caixa, s, ox, oy)


def salva(im, nome):
    im.save(OUT / nome, 'WEBP', quality=86, method=6)
    print('ok', nome, im.size)


if (DK / 'H1-ativacao.png').exists():
    salva(encaixa(Image.open(DK / 'H1-ativacao.png').convert('RGBA'), 1200, 1416)[0], 'h1-ativacao.webp')
for rec in ('cuscuz', 'feijoada', 'carreteiro', 'recheios'):
    f = DK / f'M3-cross-{rec}.png'
    if f.exists():
        im = Image.open(f).convert('RGBA')
        lado = round(.54 * im.width)                  # quadrado no cesto e na placa da receita (a prateleira fica de contexto)
        cx, cy = round(.57 * im.width), round(.48 * im.height)
        c = im.crop((cx - lado // 2, cy - lado // 2, cx + lado // 2, cy + lado // 2)).resize((760, 760), Image.LANCZOS)
        import numpy as np                            # bordas em degradê: o recorte some no papel, sem corte seco
        n = c.width
        r = np.minimum(np.arange(n), np.arange(n)[::-1]) / (n * .12)
        m = np.clip(np.minimum(r[None, :], r[:, None]), 0, 1)
        al = (np.asarray(c.getchannel('A'), np.float32) * m).astype('uint8')
        c.putalpha(Image.fromarray(al))
        salva(c, f'cross-{rec}.webp')
if (DK / 'loja-gondola.png').exists():
    im = Image.open(DK / 'loja-gondola.png').convert('RGBA')
    im.thumbnail((1280, 1800), Image.LANCZOS)
    salva(im, 'gondola-kit.webp')
if (DK / 'loja.png').exists():
    im = Image.open(DK / 'loja.png').convert('RGBA')
    W, H = 1400, 1384                                   # 700 x 692 da tela, em 2x
    t, (cx, s, ox, oy) = encaixa(im, W, H, recorta(im, .01))
    salva(t, 'loja.webp')
    pin = json.load(open(DK / 'loja-pinos.json'))
    pos = {k: (round((u / 100 * im.width - cx[0]) * s + ox) / W * 100, round((v / 100 * im.height - cx[1]) * s + oy) / H * 100)
           for k, (u, v) in pin.items()}
    ROT = {'A': ('vm', 'A'), 'B': ('am', 'B'), 'C': ('nv', 'C'), 'D': ('br', 'D')}
    TAG = {'entrada': 'Entrada', 'caixas': 'Caixas'}
    html = ''.join(f'<span class="pino3 {c}" style="left:{pos[k][0]:.1f}%;top:{pos[k][1]:.1f}%;--d:{i}">{t}</span>' for i, (k, (c, t)) in enumerate(ROT.items()))
    html += ''.join(f'<span class="tag3" style="left:{pos[k][0]:.1f}%;top:{pos[k][1]:.1f}%">{t}</span>' for k, t in TAG.items())
    p = R / 'src' / 's20-mapa.html'
    s_ = p.read_text()
    s2 = re.sub(r'<!--pinos-->.*?<!--/pinos-->', '<!--pinos-->' + html + '<!--/pinos-->', s_, flags=re.S)
    if s2 != s_:
        p.write_text(s2)
    print('pinos', {k: tuple(round(x, 1) for x in v) for k, v in pos.items()})
