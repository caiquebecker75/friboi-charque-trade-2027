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
    nome = P['nome']
    nm = CURTO[p][0].split(' ', 1)   # mesmo nome da plataforma e da planta da loja
    return f'''
  <!-- 21c · PDV 3D {p}: {nome} (código só no comentário) -->
  <section class="tela papel v pdv1" data-parte="4" data-titulo="PDV 3D · {nome}" data-capitulo="4 · Como">
    {{{{marcas claro|(00)|PDV 3D · {GRUPO[p[0]]}}}}}
    <div class="v-corpo">
      <h2 data-a="sobe">{nm[0]} <em>{nm[1] if len(nm) > 1 else ''}</em></h2>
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


# ---------------------------------------------------------------------------------------------------------------------
# 03/12/2026, pedido do Caique: uma peça por tela (só o nome), e ficar claro (1) a que ativação cada peça serve e (2) onde
# ela entra na loja. Fonte única dessas duas ligações: ATIV e ZONAS. Ativações e provas vêm de src/_fora/s13 a s16.
ATIV = [
    (1, 'Preparo que dá confiança', 'Preparo', 'Provas 1 e 2',
     'A promotora mostra a dessalga e dá a prova da receita, ao lado do produto.', ['H1', 'L1', 'M1', 'L3']),
    (2, 'Espaço da refeição', 'Espaço da refeição', 'Provas 2 e 3',
     'O Jerked Beef junto da receita: cuscuz, feijoada, carreteiro e recheios.', ['M3', 'H2', 'M2', 'H5']),
    (3, 'Segunda receita', 'Segunda receita', 'Prova 3',
     'Cada compra leva a próxima receita: um motivo para voltar na outra semana.', ['L5', 'M4', 'L2', 'L4']),
    (4, 'Cozinha profissional', 'Cozinha profissional', 'Provas 2 e 3 no B2B',
     'No atacarejo, volume e custo por prato para quem cozinha para vender.', ['M5', 'H4', 'H3']),
]
DA_ATIV = {p: a for a in ATIV for p in a[5]}
assert sorted(DA_ATIV) == sorted(D.ORDEM), 'toda peça precisa de uma ativação'
# planta esquemática: (nome, onde, peças, left, top, width, height em % da planta). Local de cada peça tirado de dados.py
ZONAS = [
    ('Açougue', 'no balcão ou no caixa', ['M1'], 0, 0, 17, 50),
    ('Ponto natural', 'gôndola de carnes salgadas', ['L1', 'L2', 'L3', 'L5'], 17, 0, 50, 50),
    ('Degustação', 'ao lado do setor', ['H1'], 67, 0, 33, 50),
    ('Mercearia', 'gôndola de feijão, arroz e flocão', ['M3'], 0, 50, 17, 50),
    ('Corredor', 'da entrada até o setor', ['L4'], 17, 50, 17, 50),
    ('Ponto extra', 'uma destas por loja, conforme o espaço', ['M2', 'M4', 'M5', 'H2', 'H3', 'H4', 'H5'], 34, 50, 66, 50),
]
assert sorted(p for z in ZONAS for p in z[2]) == sorted(D.ORDEM), 'toda peça precisa de um lugar na loja'


def mini(p):
    fin = Image.open(PD / 'renders' / 'deck' / f'{p}.png')
    webp(heroi(fin, 420, 360), f'{p}-mini.webp', q=84)


def li_peca(p, d=None, num=True):
    a = DA_ATIV[p][0]
    st = f' data-a="sobe" style="--d:{d}"' if d is not None else ''
    b = f'<i class="a7-n a7-{a}">{a}</i>' if num else ''
    return (f'<li{st}><img src="assets/pdv/{p}-mini.webp" data-amplia="assets/pdv/{p}-heroi.webp" alt="{D.PECAS[p]["nome"]}, render 3D">'
            f'<span>{b}{CURTO[p][0]}</span></li>')


def tela_plataforma():
    cols = ''
    for n, nome, _, prov, frase, ps in ATIV:
        cols += (f'<div class="a7-col" data-a="sobe" style="--d:{2 + n}"><div class="a7-cab"><b class="a7-{n}">{n}</b><div><h3>{nome}</h3>'
                 f'<small>{prov}</small></div></div><p>{frase}</p><ul class="a7-pc">{"".join(li_peca(p, num=False) for p in ps)}</ul></div>')
    rot = ('A plataforma Almoço da Semana precisa provar três coisas ao shopper: que ele sabe preparar, que rende e que vale voltar. '
           'Quatro ativações entregam essas provas, e cada peça que criamos trabalha para uma delas. ' +
           ' '.join(f'Ativação {n}, {nome.lower()}: {frase[0].lower() + frase[1:]} Peças: ' + ', '.join(CURTO[p][0].lower() for p in ps) + '.'
                    for n, nome, _, prov, frase, ps in ATIV) +
           ' Nas próximas telas, cada peça aparece sozinha, na ordem das ativações.')
    return f'''
  <!-- 10 · a plataforma: 3 provas, 4 ativações e as peças de cada uma (gerado por fonte/pdv-telas.py, ATIV) -->
  <section class="tela papel v ativ7" data-parte="3" data-titulo="A plataforma: 3 provas, 4 ativações" data-capitulo="3 · A ideia">
    {{{{marcas claro|(00)|A ideia}}}}
    <div class="v-corpo">
      <div class="a7-topo">
        <div><span class="rot" data-a="sobe">A plataforma Almoço da Semana</span>
        <h2 data-a="cortina" style="--d:1">Três provas, <em>quatro ativações.</em></h2></div>
        <ol class="a7-provas" data-a="sobe" style="--d:2"><li><i>1</i>Sabe preparar</li><li><i>2</i>Vê quanto rende</li><li><i>3</i>Volta a comprar</li></ol>
      </div>
      <div class="a7-cols">{cols}</div>
    </div>
    <p class="fonte">Fontes: planejamento 75 LAB e Vouchtrade; peças 3D 75 LAB (clique para ampliar). Nome da plataforma sujeito à aprovação de marketing Friboi.</p>
    <aside class="roteiro" hidden>{rot}</aside>
  </section>
'''


def tela_loja():
    zs = ''
    d = 2
    for nome, onde, ps, x, y, w, h in ZONAS:
        lis = ''
        for p in ps:
            lis += li_peca(p, d)
            d += .4
        zs += (f'<div class="l7-z" style="left:calc({x}% + 7px);top:calc({y}% + 7px);width:calc({w}% - 14px);height:calc({h}% - 14px)"><span class="l7-t"><b>{nome}</b>{onde}</span>'
               f'<ul class="l7-pc">{lis}</ul></div>')
    leg = ''.join(f'<span><i class="a7-n a7-{n}">{n}</i>{curto}</span>' for n, _, curto, *_ in ATIV)
    rot = ('Este é o mapa de onde cada peça entra na loja. ' +
           ' '.join(f'{nome}, {onde}: ' + ', '.join(CURTO[p][0].lower() for p in ps) + '.' for nome, onde, ps, *_ in ZONAS) +
           ' O número ao lado do nome diz a qual ativação a peça serve. As peças grandes do ponto extra são alternativas: '
           'a loja recebe a que cabe no espaço dela.')
    return f'''
  <!-- 20 · na loja: onde entra cada peça (gerado por fonte/pdv-telas.py, ZONAS) -->
  <section class="tela papel v loja7" data-parte="4" data-titulo="Na loja: onde entra cada peça" data-capitulo="4 · Como">
    {{{{marcas claro|(00)|Na loja}}}}
    <div class="v-corpo">
      <div class="l7-topo"><h2 data-a="sobe">Onde entra <em>cada peça.</em></h2><div class="l7-leg" data-a="sobe" style="--d:1"><small>Ativação</small>{leg}</div></div>
      <div class="l7-planta">{zs}<span class="l7-entrada">Entrada</span></div>
    </div>
    <p class="fonte">Fonte: planejamento 75 LAB e Vouchtrade; local de cada peça pelo projeto 3D 75 LAB. Planta esquemática, sem escala. Clique numa peça para ampliar.</p>
    <aside class="roteiro" hidden>{rot}</aside>
  </section>
'''


# ponto de contato da tela "Pontos de contato" (src/s08-contato.html) em que cada zona da loja entra: número e nome
TOQUE = {'Açougue': '4 · Açougue ou 7 · Caixa', 'Ponto natural': '2 · Ponto natural', 'Degustação': '3 · Degustação',
         'Mercearia': '5 · Mercearia', 'Corredor': '1 · Entrada e corredor', 'Ponto extra': '6 · Ponto extra'}
DA_ZONA = {p: z[0] for z in ZONAS for p in z[2]}


def tag(p):
    """pequena tag no canto da tela da peça: a ativação que ela entrega e o ponto de contato da loja (03/12/2026)"""
    n, nome = DA_ATIV[p][0], DA_ATIV[p][1]
    return (f'<div class="pdv-tag" data-a="sobe" style="--d:2"><span><i class="a7-n a7-{n}">{n}</i><small>Ativação</small>{nome}</span>'
            f'<span><small>Ponto de contato</small>{TOQUE[DA_ZONA[p]]}</span></div>')


if __name__ == '__main__':
    import os
    for f in (R / 'src').glob('s21c-pdv-*.html'):
        f.unlink()
    if os.environ.get('SEM_IMAGENS') != '1':
        for p in D.ORDEM:
            imagens(p)
            mini(p)
            print('ok', p)
    i = 0
    for n, _, curto, *_, ps in ATIV:
        for p in ps:
            i += 1
            s = tela(p).replace(f'PDV 3D · {GRUPO[p[0]]}}}}}', 'Peças 3D}}').replace('<div class="v-corpo">', '<div class="v-corpo">' + tag(p), 1)
            (R / 'src' / f's21c-pdv-{i:02d}-{p}.html').write_text(s)
    # a plataforma com as peças e a planta com as peças (tela_plataforma, tela_loja) saíram do deck em 03/12/2026: src/_fora/
    print('cabeçalhos', renumerar())
