#!/usr/bin/env python3
# Telas das 15 peças de PDV em 3D para o deck: abertura e uma tela por peça só com render e nome (desde 03/12/2026).
# Explodida, vistas cotadas e folhas vão para o capítulo Engenharia (fonte/engenharia-telas.py).
# Lê pdv3d/ (renders, explodidas, folhas e engenharia/dados.py), grava as imagens em assets/pdv/ e as telas em
# src/s21c-pdv-*.html, e renumera os cabeçalhos (NN) de todas as telas na ordem dos arquivos.
# Rodar da raiz: python3 fonte/pdv-telas.py && python3 fonte/build.py
import json, pathlib, re, sys
from PIL import Image, ImageFilter, ImageChops

R = pathlib.Path(__file__).resolve().parent.parent
PD = R / 'pdv3d'
OUT = R / 'assets' / 'pdv'
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(PD / 'engenharia'))
import dados as D

RES = json.load(open(PD / 'engenharia' / 'resultados.json'))
GRUPO = {'L': 'Leves', 'M': 'Médias', 'H': 'Pesadas'}
# título curto (parte em vermelho) e o número que resume a peça; tudo tirado de dados.py
TXT = {
    'L1': ('Relógio', 'Dessalga rápida', 'Ø 25 cm', 'de relógio de lado, na ponta do bloco: nenhuma frente ou preço tapado'),
    'L2': ('Régua, divisor', 'e porta-bloco A5', '40', 'pacotes no módulo de 1 m, sem perder frente (antes 9)'),
    'L3': ('Colarinho', 'com sanfona A6', '50 mm', 'de faixa no pacote: nada obrigatório fica coberto'),
    'L4': ('Amarelinha', 'do Almoço', '7', 'casas no piso, uma por dia, até a ponta de gôndola'),
    'L5': ('Panela', 'Stopper', '100', 'receitas A6 destacáveis no bloco da panela'),
    'M1': ('Pote', 'de dessalga', '18', 'pacotes de frente no balcão do açougue ou no checkout'),
    'M2': ('Totem', 'de receita giratório', '72', 'pacotes de frente em 4 prateleiras iluminadas'),
    'M3': ('Cesto cross', 'acoplável', '14', 'pacotes de frente pendurados na gôndola de mercearia'),
    'M4': ('Máquina', 'de Receitas', '99', 'pacotes de frente e 452 cápsulas de receita'),
    'M5': ('Food', 'Truck', '156', 'pacotes de frente e mais 70 no estoque da própria peça'),
    'H1': ('Balcão', 'de degustação', '138', 'pacotes em 12 frentes; tampo livre para a promotora'),
    'H2': ('Torre giratória', 'de 4 receitas', '160', 'pacotes em 40 frentes, 4 receitas que giram'),
    'H3': ('Ilha', 'Pirâmide', '80', 'pacotes em 20 frentes nas 4 faces'),
    'H4': ('Caminhão', 'Friboi', '480', 'pacotes em 60 frentes nas 2 laterais do baú'),
    'H5': ('Barraca', 'de feira', '144', 'pacotes em 48 frentes em caixotes de feira'),
}


def mil(n):
    return f'{n:,.0f}'.replace(',', '.')


def kg(n):
    if n < 1:
        return f'{n * 1000:.0f} g'
    return (f'{n:.1f}' if n < 10 else f'{n:.0f}').replace('.', ',') + ' kg'


# nome curto e número para a grade da abertura (sem código de peça)
CURTO = {
    'L1': ('Relógio de dessalga', 'Ø 25 cm na ponta do bloco'), 'L2': ('Régua e porta-bloco', '40 pacotes em 1 m'),
    'L3': ('Colarinho sanfona', 'faixa de 50 mm'), 'L4': ('Amarelinha do Almoço', '7 casas no piso'),
    'L5': ('Panela Stopper', '100 receitas A6'), 'M1': ('Pote de dessalga', '18 pacotes de frente'),
    'M2': ('Totem giratório', '72 pacotes'), 'M3': ('Cesto cross', '14 pacotes'), 'M4': ('Máquina de Receitas', '99 pacotes'),
    'M5': ('Food Truck', '156 pacotes + 70'), 'H1': ('Balcão de degustação', '138 pacotes'), 'H2': ('Torre de 4 receitas', '160 pacotes'),
    'H3': ('Ilha Pirâmide', '80 pacotes'), 'H4': ('Caminhão Friboi', '480 pacotes'), 'H5': ('Barraca de feira', '144 pacotes'),
}


def sem_fundo(im, W, H, folga=.03):
    """render transparente (peça sem fundo): recorta pelo conteúdo, com a sombra, e centraliza num quadro transparente W x H"""
    a = im.getchannel('A').point(lambda v: 255 if v > 6 else 0)
    im = im.crop(a.getbbox())
    s = min(W * (1 - 2 * folga) / im.width, H * (1 - 2 * folga) / im.height)
    fr = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    tela = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    tela.paste(fr, ((W - fr.width) // 2, (H - fr.height) // 2), fr)
    return tela


def heroi(im, W=2200, H=1040):
    """render da tela de peça: enquadra pela peça (alfa forte), não pela sombra; a sombra continua, mas some em degradê
    antes da borda do quadro do render e da borda do recorte (sem retângulo nem corte seco)"""
    import numpy as np
    im = im.convert('RGBA')
    a = np.asarray(im.getchannel('A')).astype(np.float32)
    h, w = a.shape
    def rampa(n, f):
        r = np.minimum(np.arange(n), np.arange(n)[::-1]) / (f * n)
        r = np.clip(r, 0, 1)
        return r * r * (3 - 2 * r)
    a = a * rampa(h, .10)[:, None] * rampa(w, .10)[None, :]
    forte = Image.fromarray((np.asarray(im.getchannel('A')) > 80).astype('uint8') * 255).getbbox()
    x0, y0, x1, y1 = forte
    mx, my = (x1 - x0) * .07, (y1 - y0) * .07
    x0, y0, x1, y1 = int(max(0, x0 - mx)), int(max(0, y0 - my)), int(min(w, x1 + mx)), int(min(h, y1 + my))
    a = a[y0:y1, x0:x1]
    hh, ww = a.shape
    sob = np.asarray(im.getchannel('A'))[y0:y1, x0:x1] > 80           # a peça em si nunca esmaece
    fade = rampa(hh, .06)[:, None] * rampa(ww, .06)[None, :]
    a = np.where(sob, a, a * fade)
    c = im.crop((x0, y0, x1, y1))
    c.putalpha(Image.fromarray(np.clip(a, 0, 255).astype('uint8')))
    s = min(W * .985 / c.width, H * .985 / c.height)
    c = c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS)
    tela = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    tela.paste(c, ((W - c.width) // 2, (H - c.height) // 2), c)
    return tela


def quadro(im, W, H):
    if im.mode in ('RGBA', 'LA') and im.getchannel('A').getextrema()[0] < 255:
        return sem_fundo(im.convert('RGBA'), W, H)
    """encaixa a foto num quadro W x H sem cortar a peça: a sobra continua o fundo do estúdio
    (a borda da foto esticada e suavizada), com emenda em degradê"""
    im = im.convert('RGB')
    s = min(W / im.width, H / im.height)
    fr = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (W - fr.width) // 2, (H - fr.height) // 2
    tela = Image.new('RGB', (W, H))
    def faixa(box, horiz, tam):
        f = fr.crop(box)
        if horiz:                                   # faixa de linhas -> 1 linha suave, esticada na vertical
            f = f.resize((fr.width, 1), Image.BOX).resize((max(1, fr.width // 40), 1), Image.BOX).resize((fr.width, 1), Image.BICUBIC)
            return f.resize((fr.width, tam), Image.BICUBIC)
        f = f.resize((1, fr.height), Image.BOX).resize((1, max(1, fr.height // 40)), Image.BOX).resize((1, fr.height), Image.BICUBIC)
        return f.resize((tam, fr.height), Image.BICUBIC)
    if y > 0:
        tela.paste(faixa((0, 0, fr.width, 10), True, y + 2), (x, 0))
        tela.paste(faixa((0, fr.height - 10, fr.width, fr.height), True, H - y - fr.height + 2), (x, y + fr.height - 2))
    if x > 0:
        tela.paste(faixa((0, 0, 10, fr.height), False, x + 2), (0, y))
        tela.paste(faixa((fr.width - 10, 0, fr.width, fr.height), False, W - x - fr.width + 2), (x + fr.width - 2, y))
    # emenda: a foto entra por cima com as bordas que encostam na sobra em degradê de 40 px
    import numpy as np
    f = 40
    m = np.ones((fr.height, fr.width), np.float32)
    if y > 0:
        r = np.minimum(np.arange(fr.height), np.arange(fr.height)[::-1]) / f
        m = np.minimum(m, np.clip(r, 0, 1)[:, None])
    if x > 0:
        r = np.minimum(np.arange(fr.width), np.arange(fr.width)[::-1]) / f
        m = np.minimum(m, np.clip(r, 0, 1)[None, :])
    tela.paste(fr, (x, y), Image.fromarray((m * 255).astype('uint8')))
    return tela


def recorte_folha(p):
    """da folha A3/A2 tira só o desenho (vistas e cotas), sem carimbo, notas e moldura"""
    im = Image.open(PD / 'engenharia' / 'folhas' / f'{p}-folha.png').convert('RGB')
    k = 8                                    # px por mm da folha
    caixa = (25 * k + 8, 10 * k + 8, im.width - 10 * k - 8, im.height - 10 * k - 57 * k)
    a = im.crop(caixa)
    bb = ImageChops.difference(a, Image.new('RGB', a.size, 'white')).getbbox()
    a = a.crop((max(0, bb[0] - 30), max(0, bb[1] - 30), min(a.width, bb[2] + 30), min(a.height, bb[3] + 30)))
    return a, im


def webp(im, nome, lado=None, q=82):
    if lado and max(im.size) > lado:
        s = lado / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im.save(OUT / nome, 'WEBP', quality=q, method=6)


def imagens(p):
    # renders feitos no formato da tela (pdv3d/blender/deck.sh: 1:1 e 4:3); sem eles, cai no render final encaixado
    dk = PD / 'renders' / 'deck'
    fin = Image.open(dk / f'{p}.png') if (dk / f'{p}.png').exists() else Image.open(PD / 'renders' / 'final' / f'{p}.jpg')
    webp(quadro(fin, 1240, 1240), f'{p}.webp')
    webp(quadro(fin, 360, 360), f'{p}-t.webp')
    if fin.mode == 'RGBA':
        webp(heroi(fin), f'{p}-heroi.webp', q=86)
    exp = Image.open(dk / f'{p}-exp.png') if (dk / f'{p}-exp.png').exists() else Image.open(PD / 'renders' / 'explodida' / f'{p}.jpg')
    webp(quadro(exp, 1000, 750), f'{p}-exp.webp')
    vis, folha = recorte_folha(p)
    webp(vis, f'{p}-vis.webp', 1000, 86)
    webp(folha, f'{p}-folha.webp', 3000, 86)


def loc(p):
    g = p[0]
    on = ' class="on"'
    return ('<div class="v-loc" data-a="sobe"><span>Enxoval</span>' +
            ''.join(f'<span{on if k == g else ""}>{v}</span>' for k, v in GRUPO.items()) + '<span>Calendário</span></div>')


def tela_abertura():
    linhas = []
    d = 3
    for g, nome in GRUPO.items():
        cel = []
        for p in [c for c in D.ORDEM if c[0] == g]:
            t = TXT[p]
            c = CURTO[p]
            cel.append(f'<figure data-a="zoom" style="--d:{d}"><img src="assets/pdv/{p}-t.webp" data-amplia="assets/pdv/{p}.webp" alt="{D.PECAS[p]["nome"]}" loading="lazy">'
                       f'<figcaption>{c[0]}<small>{c[1]}</small></figcaption></figure>')
            d += 1
        linhas.append(f'<div class="pdv0-l"><h3 data-a="esq" style="--d:{2 + len(linhas)}">{nome}</h3>{"".join(cel)}</div>')
    return f'''
  <!-- 21c · PDV 3D: as 15 peças modeladas, com engenharia -->
  <section class="tela papel v pdv0" data-parte="4" data-titulo="PDV 3D · as 15 peças" data-capitulo="4 · Como">
    {{{{marcas claro|(00)|PDV 3D}}}}
    <div class="v-corpo pdv0-g">
      <div class="pdv0-esq">
        <div class="v-loc" data-a="sobe"><span>Enxoval</span><span class="on">PDV 3D</span><span>Calendário</span></div>
        <h2 data-a="sobe" style="--d:1">15 peças em 3D, <em>prontas para orçar.</em></h2>
        <p class="sub" data-a="sobe" style="--d:2">Cada uma com modelo, vista explodida, folha cotada, faca e lista de materiais. Produto à vista em primeiro lugar: nenhuma peça tapa frente nem preço.</p>
        <div class="v-chips" data-a="sobe" style="--d:3"><span class="forte">5 leves</span><span>5 médias</span><span>5 pesadas</span></div>
      </div>
      <div class="pdv0-grade">{"".join(linhas)}</div>
    </div>
    <p class="fonte">Fonte: projeto 75 LAB (modelos 3D em Blender, engenharia e folhas técnicas NBR). Pacote de Jerked Beef considerado com 500 g até a ficha da Friboi; custos e quantidades para cotação.</p>
    <aside class="roteiro" hidden>Aqui está o enxoval em três dimensões: quinze peças, cinco leves, cinco médias e cinco pesadas, todas modeladas, com vista explodida, folha cotada, faca de corte e lista de materiais. A regra de todas foi a mesma: o produto vem primeiro. Nenhuma peça tapa frente nem preço, e as de chão foram desenhadas pela quantidade de pacotes que expõem. Nas próximas telas, uma por uma.</aside>
  </section>
'''


def tela(p):
    """tela da peça (pedido do Caique, 03/12/2026): só o render 3D grande e o nome da peça. A engenharia (explodida, vistas,
    contas) vai para o capítulo Engenharia (fonte/engenharia-telas.py)."""
    P = D.PECAS[p]
    t = TXT[p]
    nome = P['nome']
    return f'''
  <!-- 21c · PDV 3D {p}: {nome} (código só no comentário) -->
  <section class="tela papel v pdv1" data-parte="4" data-titulo="PDV 3D · {nome}" data-capitulo="4 · Como">
    {{{{marcas claro|(00)|PDV 3D · {GRUPO[p[0]]}}}}}
    <div class="v-corpo">
      <h2 data-a="sobe">{t[0]} <em>{t[1]}</em></h2>
      <figure class="pdv1-r" data-a="zoom" style="--d:1"><img src="assets/pdv/{p}-heroi.webp" data-amplia alt="{nome}, render 3D"></figure>
    </div>
    <aside class="roteiro" hidden>{P['resumo']}</aside>
  </section>
'''


TITULO_G = {'L': ('Peças', 'leves'), 'M': ('Peças', 'médias'), 'H': ('Peças', 'pesadas')}
FRAME_G = {'L': (900, 600), 'M': (560, 1000), 'H': (560, 1000)}


def tela_grupo(g):
    """deck de no máximo 25 telas (03/12/2026): as 15 peças em 3 telas, uma por grupo; só render e nome"""
    ps = [c for c in D.ORDEM if c[0] == g]
    W, H = FRAME_G[g]
    cel = ''
    for i, p in enumerate(ps):
        fin = Image.open(PD / 'renders' / 'deck' / f'{p}.png')
        webp(heroi(fin, W, H), f'{p}-g.webp', q=86)
        cel += (f'<figure data-a="zoom" style="--d:{1 + i * .5:.1f}"><div class="pdvg-im"><img src="assets/pdv/{p}-g.webp" data-amplia="assets/pdv/{p}-heroi.webp" alt="{D.PECAS[p]["nome"]}, render 3D"></div>'
                f'<figcaption>{CURTO[p][0]}</figcaption></figure>')
    t = TITULO_G[g]
    rot = (f'As peças {GRUPO[g].lower()}, todas modeladas em 3D com o produto em primeiro lugar: ' +
           '; '.join(f'{CURTO[p][0].lower()}, {CURTO[p][1]}' for p in ps) + '. Clique em qualquer uma para ver maior.')
    return f'''
  <!-- 21c · PDV 3D: peças {GRUPO[g].lower()} (render e nome; códigos só no comentário: {", ".join(ps)}) -->
  <section class="tela papel v pdvg pdvg-{g}" data-parte="4" data-titulo="PDV 3D · peças {GRUPO[g].lower()}" data-capitulo="4 · Como">
    {{{{marcas claro|(00)|PDV 3D}}}}
    <div class="v-corpo">
      <h2 data-a="sobe">{t[0]} <em>{t[1]}</em> em 3D</h2>
      <div class="pdvg-g">{cel}</div>
    </div>
    <aside class="roteiro" hidden>{rot}</aside>
  </section>
'''


def renumerar():
    n = 0
    for f in sorted(p for p in (R / 'src').glob('s[0-9]*.html')):
        s = f.read_text()
        def troca(m):
            nonlocal n
            n += 1
            return f'{{{{marcas {m.group(1)}|({n:02d})|'
        s2 = re.sub(r'\{\{marcas (claro|escuro)\|\(\d+\)\|', troca, s)
        if s2 != s:
            f.write_text(s2)
    return n


if __name__ == '__main__':
    for f in (R / 'src').glob('s21c-pdv-*.html'):
        f.unlink()
    for p in D.ORDEM:
        imagens(p)
        print('ok', p)
    for i, g in enumerate('LMH', 1):
        (R / 'src' / f's21c-pdv-{i}-{g}.html').write_text(tela_grupo(g))
    print('cabeçalhos', renumerar())
