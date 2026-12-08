# Blender -b -P pdv3d/blender/loja.py -- <saida.png> [amostras=256] [lado=1400] [vista=planta|gondola|contato]
# vista contato (08/12/2026): planta mais larga para a tela dos 7 pontos de contato, com açougue e placa da mercearia; pinos 1 a 7.
# Loja em corte (casa de bonecas) para a tela "Na loja" do deck: piso, 2 paredes, 4 gôndolas de mercearia, 4 caixas, entrada,
# setor de carnes salgadas e o percurso A -> B. Peças reais nas zonas: A amarelinha (L4), B ponto natural com o kit leve na
# gôndola, C ponto extra (ilha H3), D degustação (balcão H1). Fundo transparente, como as peças.
# Mesma planta da tela (SVG 720 x 560): 1 unidade = 2,5 cm. Grava também <saida>-pinos.json com a posição das zonas na foto.
import bpy, bmesh, sys, os, json, math, random, importlib.util
from mathutils import Vector
sys.path.insert(0, os.path.dirname(__file__))
import lib as L
from bpy_extras.object_utils import world_to_camera_view

a = sys.argv[sys.argv.index('--') + 1:]
SAIDA = os.path.abspath(a[0])
AMOSTRAS = int(a[1]) if len(a) > 1 else 256
LADO = int(a[2]) if len(a) > 2 else 1400
VISTA = a[3] if len(a) > 3 else 'planta'
K = .025
X = lambda x: (x - 360) * K
Y = lambda y: (280 - y) * K
random.seed(7)

L.limpar()
cena = bpy.context.scene


def peca(cod, loc, rotz=0., fora=('contexto',)):
    """constrói a peça de pecas/<cod>.py, tira o contexto de estúdio e põe na loja"""
    spec = importlib.util.spec_from_file_location('p' + cod, os.path.join(os.path.dirname(__file__), 'pecas', cod + '.py'))
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    antes = set(bpy.data.objects)
    P.construir(L)
    novos = [o for o in bpy.data.objects if o not in antes]
    emp = bpy.data.objects.new('peca_' + cod, None)
    cena.collection.objects.link(emp)
    for o in novos:
        if o.get('parte') in fora or o.name.startswith('piso'):
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        if o.parent is None:
            o.parent = emp
    emp.location = loc
    emp.rotation_euler = (0, 0, math.radians(rotz))
    L.parte('loja')
    return emp


# ---------------------------------------------------------------- casca: piso, paredes, entrada
L.parte('loja')
piso = L.mat_xadrez('piso_loja', '#ECE9E3', '#E2DED7', 36.)
x0, x1, y0, y1 = X(6), X(714), Y(554), Y(6)
L.caixa((x1 - x0, y1 - y0, .12), ((x0 + x1) / 2, (y0 + y1) / 2, -.06), piso, bevel=.01)
parede = L.mat('parede_loja', '#F3F0EA', .8)
H = 2.9
L.caixa((x1 - x0 + .14, .14, H), ((x0 + x1) / 2, y1 + .07, H / 2), parede, bevel=.01)
L.caixa((.14, y1 - y0, H), (x0 - .07, (y0 + y1) / 2, H / 2), parede, bevel=.01)
L.caixa((x1 - x0 + .14, .145, .10), ((x0 + x1) / 2, y1 + .06, 2.45), L.NAVY(), bevel=.003)          # faixa da parede
L.caixa((.145, y1 - y0, .10), (x0 - .06, (y0 + y1) / 2, 2.45), L.NAVY(), bevel=.003)
# entrada: tapete amarelo e portas de vidro abertas
L.caixa((X(680) - X(560), .9, .012), ((X(560) + X(680)) / 2, y0 + .45, .006), L.AMAR(), bevel=.003)
vidro = L.mat_vitrine('vidro_porta', '#EEF6FA', .04, 1.1)
for xx in (X(560), X(680)):
    L.caixa((.06, .06, 2.3), (xx, y0 + .05, 1.15), L.mat('alu_porta', '#BFC3C9', .3, metal=1.), bevel=.004)
for xx in (X(575), X(665)):
    L.caixa((.7, .02, 2.2), (xx, y0 + .3, 1.12), vidro, bevel=.002)

# ---------------------------------------------------------------- gôndolas de mercearia com produto genérico
aco = L.mat('gondola_aco', '#ECECEE', .38, metal=.1)
PALETA = ['#B5453A', '#D9A441', '#5E8C61', '#4A6FA5', '#D07A3A', '#7A5C8E', '#E8E4DA', '#8A6A55', '#3F8A8C', '#A5546E', '#E0C25A', '#6B5446']
mats = [L.mat('prod_%d' % i, c, .55, coat=.1) for i, c in enumerate(PALETA)]


def produtos(nome, xs, y_ini, y_fim, z, prof, lado):
    """uma fileira de caixas e potes genéricos numa prateleira (malha única, cor por face)"""
    me = bpy.data.meshes.new(nome)
    bm = bmesh.new()
    y = y_ini
    idx = []
    while y < y_fim - .06:
        w = random.uniform(.07, .16)
        h = random.uniform(.12, .27)
        if y + w > y_fim:
            break
        c = random.randrange(len(mats))
        r = bmesh.ops.create_cube(bm, size=1.)
        for v in r['verts']:
            v.co = Vector((xs + lado * prof / 2 + v.co.x * prof * .92 * lado, y + w / 2 + v.co.y * w * .94, z + h / 2 + v.co.z * h))
        idx.append((r['verts'], c))
        y += w + .006
    bm.faces.ensure_lookup_table()
    for f in bm.faces:
        f.material_index = 0
    # cor por cubo: cada 6 faces seguidas são de um cubo
    cs = [c for _, c in idx]
    for i, f in enumerate(bm.faces):
        f.material_index = cs[i // 6]
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nome, me)
    cena.collection.objects.link(o)
    for m in mats:
        o.data.materials.append(m)
    return o


def gondola(xc, ya, yb, alt=1.7, duplo=True, prod=True):
    yc, comp = (ya + yb) / 2, yb - ya
    L.caixa((.06, comp, alt), (xc, yc, alt / 2), aco, bevel=.003)                    # costas
    for s in ((-1, 1) if duplo else (-1,)):
        L.caixa((.36, comp, .14), (xc + s * .21, yc, .07), aco, bevel=.003)          # base
        for z in (.14, .50, .86, 1.22):
            if z > .14:
                L.caixa((.36, comp, .02), (xc + s * .21, yc, z - .01), aco, bevel=.002)
                L.caixa((.006, comp, .035), (xc + s * .392, yc, z - .018), L.mat('porta_preco', '#C9CED6', .35), bevel=.001)
            if prod:
                produtos('prod', xc + s * .035, ya + .02, yb - .02, z, .33, s)
    for yy in (ya, yb):
        L.caixa((.80 if duplo else .45, .03, alt), (xc if duplo else xc - .2, yy, alt / 2), aco, bevel=.003)


for x in (105, 215, 325, 435):
    if VISTA == 'gondola' and x == 435:     # close da gôndola B: tira a vizinha (corte de câmera) para ver o B de frente
        continue
    gondola(X(x), Y(390), Y(90))

# ---------------------------------------------------------------- caixas
for x in (110, 210, 310, 410):
    xc, yc = X(x), Y(485)
    L.caixa((1.5, .7, .88), (xc, yc, .44), L.mat('caixa_loja', '#2B2D42', .5), bevel=.01)
    L.caixa((1.1, .5, .012), (xc - .1, yc, .886), L.PRETO(), bevel=.003)
    L.caixa((.04, .04, .9), (xc + .62, yc + .25, 1.33), L.mat('alu_porta', '#BFC3C9', .3, metal=1.), bevel=.004)
    L.caixa((.16, .16, .16), (xc + .62, yc + .25, 1.86), L.mat('numero_caixa', '#FDC300', .4, emis=1.5), bevel=.01)

# ---------------------------------------------------------------- carnes salgadas: gôndola de parede (charque e jerked)
yb0, yb1 = Y(74), Y(40)
xa, xb = X(560), X(690)
L.caixa((xb - xa, yb1 - yb0, 1.7), ((xa + xb) / 2, (yb0 + yb1) / 2 + .1, .85), L.NAVY(), bevel=.004)
SK = L.PACOTES_JB + L.PACOTES_CH
k = 0
for z in (.16, .52, .88, 1.24):
    L.caixa((xb - xa, .5, .02), ((xa + xb) / 2, yb0 + .25, z - .01), aco, bevel=.002)
    x = xa + .14
    while x < xb - .12:
        L.pacote(SK[k % len(SK)], .23, .172, (x, yb0 + .02, z + .088), esp=.034, rot=(90, 0, 0))
        k += 1
        x += .245
txt = bpy.data.curves.new('placa', 'FONT')
txt.body = 'CARNES SALGADAS'
txt.size = .42
txt.extrude = .01
txt.align_x = 'CENTER'
ot = bpy.data.objects.new('placa_setor', txt)
cena.collection.objects.link(ot)
ot.location = ((xa + xb) / 2, y1 - .01, 2.05)
ot.rotation_euler = (math.radians(90), 0, 0)
ot.data.materials.append(L.NAVY())

# ---------------------------------------------------------------- açougue no fundo da loja (ponto 4) e placa da mercearia (ponto 5)
ax0, ax1, ay = X(130), X(450), Y(30)
L.caixa((ax1 - ax0, .82, .62), ((ax0 + ax1) / 2, ay, .31), L.NAVY(), bevel=.006)                     # base do balcão refrigerado
L.caixa((ax1 - ax0, .82, .03), ((ax0 + ax1) / 2, ay, .635), L.mat('inox_acougue', '#D9DCE0', .25, metal=.8), bevel=.003)
carne = [L.mat('carne_%d' % i, c, .45, coat=.3) for i, c in enumerate(('#A8322D', '#B8433A', '#8E2A26', '#C25A4A'))]
xx = ax0 + .18
i = 0
while xx < ax1 - .18:
    L.caixa((.30, .40, .015), (xx, ay - .02, .66), L.mat('bandeja_inox', '#E6E8EB', .3, metal=.6), bevel=.003)
    L.caixa((.24, .32, .05), (xx, ay - .02, .69), carne[i % 4], bevel=.012)
    xx += .36
    i += 1
L.caixa((ax1 - ax0, .02, .42), ((ax0 + ax1) / 2, ay - .40, .86), L.mat_vitrine('vidro_acougue', '#EEF6FA', .03, 1.2), bevel=.002, rot=(-18, 0, 0))
L.caixa((ax1 - ax0, .5, .02), ((ax0 + ax1) / 2, ay + .12, 1.08), L.mat('inox_acougue', '#D9DCE0', .25, metal=.8), bevel=.003)
L.caixa((ax1 - ax0 + .3, .04, 1.2), ((ax0 + ax1) / 2, y1 - .02, 1.75), L.mat('azulejo_acougue', '#FFFFFF', .3), bevel=.004)
ta = bpy.data.curves.new('placa_acougue', 'FONT')
ta.body = 'AÇOUGUE'
ta.size = .40
ta.extrude = .01
ta.align_x = 'CENTER'
oa = bpy.data.objects.new('placa_acougue', ta)
cena.collection.objects.link(oa)
oa.location = ((ax0 + ax1) / 2, y1 - .05, 2.05)
oa.rotation_euler = (math.radians(90), 0, 0)
oa.data.materials.append(L.mat('vermelho_placa', '#E2021D', .4))
if VISTA == 'contato':
    tm = bpy.data.curves.new('placa_merc', 'FONT')
    tm.body = 'MERCEARIA'
    tm.size = .34
    tm.extrude = .01
    tm.align_x = 'CENTER'
    om = bpy.data.objects.new('placa_merc', tm)
    cena.collection.objects.link(om)
    om.location = (X(270), Y(250), 2.55)
    om.rotation_euler = (math.radians(90), 0, 0)
    om.data.materials.append(L.NAVY())
    L.caixa((2.3, .03, .5), (X(270), Y(250) + .03, 2.64), L.AMAR(), bevel=.01)
    for xx in (X(270) - .9, X(270) + .9):
        L.cilindro(.008, .3, (xx, Y(250) + .03, 3.03), L.mat('cabo', '#555555', .5))

# ---------------------------------------------------------------- B: ponto natural (gôndola navy) com o kit leve
bx, by0, by1 = X(530), Y(340), Y(110)
L.caixa((.5, by1 - by0, 1.62), (bx + .25 + .25, (by0 + by1) / 2, .81), L.NAVY(), bevel=.004)          # costas e lado leste
L.caixa((.5, by1 - by0, .15), (bx + .25, (by0 + by1) / 2, .075), L.NAVY(), bevel=.003)
for yy in (by0, by1):
    L.caixa((1.0, .03, 1.62), (bx + .5, yy, .81), L.NAVY(), bevel=.003)
L.plano(L.ARTE('h1-testeira'), 1.6, .52, (bx - .005, (by0 + by1) / 2, 1.92), rot=(90, 0, -90), rough=.35, coat=.3, nome='cabecalho_B')
L.caixa((.03, .06, .4), (bx + .3, (by0 + by1) / 2, 1.72), L.NAVY(), bevel=.002)
k = 0
for i, z in enumerate((.15, .50, .85, 1.20)):
    if i:
        L.caixa((.5, by1 - by0, .02), (bx + .25, (by0 + by1) / 2, z - .01), aco, bevel=.002)
    L.caixa((.006, by1 - by0, .035), (bx - .003, (by0 + by1) / 2, z - .018), L.mat('porta_preco', '#C9CED6', .35), bevel=.001)
    y = by0 + .16
    while y < by1 - .14:
        L.pacote(L.PACOTES_JB[k % 5], .23, .172, (bx + .02, y, z + .088), esp=.034, rot=(90, 0, -90))
        if k % 4 == 0:
            L.plano(L.ARTE('h3-preco'), .08, .04, (bx - .0075, y, z - .018), rot=(90, 0, -90), rough=.4)
        k += 1
        y += .245
# kit leve: relógio de dessalga (L1) e stoppers de lado, saindo da prateleira para o corredor
for yy, zz in ((Y(160), .85), (Y(260), .50)):
    L.chapa(L.ARTE('l1-capa'), .25, .25, .003, (bx - .13, yy, zz - .14), rot=(90, 0, 0), verso=L.ARTE('l1-verso'))
for yy, zz in ((Y(205), 1.20), (Y(305), .85)):
    L.chapa(L.ARTE('l5-corpo'), .22, .22, .003, (bx - .12, yy, zz - .13), rot=(90, 0, 0), verso=L.ARTE('l5-verso'))

# ---------------------------------------------------------------- percurso no piso (A -> B)
verm = L.mat('percurso', '#E2021D', .5)
pts = [(620, 535), (620, 430), (490, 430), (490, 132)]
for (xa_, ya_), (xb_, yb_) in zip(pts, pts[1:]):
    p0, p1 = Vector((X(xa_), Y(ya_), .004)), Vector((X(xb_), Y(yb_), .004))
    d = p1 - p0
    L.caixa((abs(d.x) + .14 if d.x else .14, abs(d.y) + .14 if d.y else .14, .006), tuple((p0 + p1) / 2), verm, bevel=0)
me = bpy.data.meshes.new('seta')
xs, ys = X(490), Y(120)
me.from_pydata([(xs - .32, ys - .3, .005), (xs + .32, ys - .3, .005), (xs, ys + .25, .005)], [], [(0, 1, 2)])
os_ = bpy.data.objects.new('seta', me)
cena.collection.objects.link(os_)
os_.data.materials.append(verm)

# ---------------------------------------------------------------- peças reais nas zonas
peca('L4', (X(620) - .0, Y(548) + .1, 0.), 0.)                     # A: amarelinha da entrada até a virada
peca('H3', (X(415), Y(430), 0.), 0.)                               # C: ilha no ponto extra, perto dos caixas
peca('H1', (X(645), Y(250), 0.), 90.)                              # D: balcão de degustação, frente para o corredor do B

# ---------------------------------------------------------------- luz, câmera e render
mn = Vector((x0, y0, 0.))
mx = Vector((x1, y1, H))
alvo = (mn + mx) / 2
L.luzes(tuple(alvo), 3.2)
L.hdri(so_reflexo=True)
for i, (lx, ly) in enumerate([(x, y) for x in (-5.5, 0, 5.5) for y in (-3.5, 2.5)]):
    bpy.ops.object.light_add(type='AREA', location=(lx, ly, 3.6))
    l = bpy.context.object
    l.data.energy = 380
    l.data.size = 2.4
    l.visible_camera = False

if VISTA == 'gondola':
    prop = (640, 900)
    az, el, lente = -46., 9., 38.
    alvo_c = Vector((bx, Y(222), 1.12))
    dist = 3.7
elif VISTA == 'contato':
    prop = (1000, 640)
    az, el, lente = -10., 46., 35.
    alvo_c = Vector((alvo.x + .2, alvo.y - .1, 0.35))
    dist = None
else:
    prop = (700, 692)
    az, el, lente = -12., 48., 35.
    alvo_c = Vector((alvo.x + .3, alvo.y - .2, 0.3))
    dist = None
res = (LADO, int(LADO * prop[1] / prop[0])) if prop[0] >= prop[1] else (int(LADO * prop[0] / prop[1]), LADO)
L.config_render(res, AMOSTRAS, .02)
cd = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
cam_d = bpy.data.cameras.new('cam')
cam_d.lens = lente
cam = bpy.data.objects.new('cam', cam_d)
cena.collection.objects.link(cam)
cena.camera = cam
cantos = [Vector((xx, yy, zz)) for xx in (x0 - .2, x1 + .1) for yy in (y0 - .1, y1 + .2) for zz in (0, H)]


def poe(dd):
    cam.location = alvo_c + cd * dd
    cam.rotation_euler = (alvo_c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()


if dist is None:                       # aproxima até a loja inteira caber com 3 % de folga
    lo, hi = 5., 60.
    for _ in range(30):
        mid = (lo + hi) / 2
        poe(mid)
        vs = [world_to_camera_view(cena, cam, c) for c in cantos]
        ok = all(.03 <= v.x <= .97 and .03 <= v.y <= .97 for v in vs)
        lo, hi = (lo, mid) if ok else (mid, hi)
    dist = hi
poe(dist)
cena.view_settings.exposure = float(os.environ.get('EXPO', -2.1))

# posição das zonas na foto (para os pinos A a D em HTML)
bpy.context.view_layer.update()
zonas = {'A': (X(620), Y(470), .2), 'B': (bx - .1, Y(225), 1.75), 'C': (X(415), Y(430), 1.2), 'D': (X(645), Y(250), 1.6), 'entrada': (X(620), Y(554), 0.),
         'caixas': (X(260), Y(485), .9), 'carnes': ((xa + xb) / 2, y1, 2.4)}
if VISTA == 'contato':
    zonas = {'1': (X(620), Y(505), .25), '2': (bx - .05, Y(225), 1.7), '3': (X(645), Y(250), 1.55), '4': ((ax0 + ax1) / 2, ay, .9),
             '5': (X(270), Y(250), 2.3), '6': (X(415), Y(430), 1.15), '7': (X(160), Y(485), 1.0)}
pin = {}
for k_, p in zonas.items():
    v = world_to_camera_view(cena, cam, Vector(p))
    pin[k_] = (round(v.x * 100, 2), round((1 - v.y) * 100, 2))
json.dump(pin, open(SAIDA.rsplit('.', 1)[0] + '-pinos.json', 'w'), indent=1)
print('PINOS', pin)

cena.render.filepath = SAIDA
bpy.ops.render.render(write_still=True)
print('RENDER OK', SAIDA)
