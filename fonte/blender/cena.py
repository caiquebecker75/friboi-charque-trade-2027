# Peças de PDV Almoço da Semana em 3D (Blender, sem interface). Base: fonte/blender/cena.py do deck Ferrero.
#   Blender -b -P fonte/blender/cena.py -- <modo> <saida.png> [amostras] [variante]
# Modos:
#   cross    ponto extra "Espaço da refeição" (P09 + P05), variante = cuscuz | feijoada | carreteiro | recheio
#   gondola  ponto natural (P02 stopper, P03 faixa, P04 etiquetas, P05 placa A5) com os blocos Jerked Beef Friboi e Charque Bertin
#   balcao   estação de degustação (P07 testeira, P08 cartões, P05 placa) com Friboi+
# Texturas: artes das peças (assets/pecas/arte-*.png, fonte/artes.html), embalagens reais do treinamento Friboi (assets/prod),
# complementos genéricos sem marca (fonte/blender/tex). PNG com fundo transparente e sombra (shadow catcher).
import bpy, math, sys, os

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['cross', '/tmp/x.png']
MODO, SAIDA = ARGS[0], ARGS[1]
AMOSTRAS = int(ARGS[2]) if len(ARGS) > 2 else 96
VAR = ARGS[3] if len(ARGS) > 3 else 'cuscuz'
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
A = lambda p: os.path.join(RAIZ, p)

bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c] + [1]


M = {}


def mat(nome, cor, rough=.5, metal=0., coat=0.):
    if nome in M:
        return M[nome]
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = lin(cor)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if coat:
        b.inputs['Coat Weight'].default_value = coat
    M[nome] = m
    return m


def mat_img(caminho, rough=.45, coat=.0):
    chave = 'img:' + caminho
    if chave in M:
        return M[chave]
    m = bpy.data.materials.new(os.path.basename(caminho))
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = bpy.data.images.load(caminho, check_existing=True)
    tx.interpolation = 'Cubic'
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(tx.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = rough
    if coat:
        b.inputs['Coat Weight'].default_value = coat
    M[chave] = m
    return m


NAVY = lambda: mat('navy', '#191B4C', .55)
NAVY2 = lambda: mat('navy2', '#10112F', .6)
BRANCO = lambda: mat('branco', '#F4F1EA', .55)
CINZA = lambda: mat('cinza', '#C9CDD3', .4, .6)
ACO = lambda: mat('aco', '#B8BDC4', .25, 1.)
VERM = lambda: mat('verm', '#E2021D', .45)
AMAR = lambda: mat('amar', '#FDC300', .45)
MADEIRA = lambda: mat('madeira', '#A8774A', .6)


def caixa(nome, dims, loc, material, bevel=.003, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = nome
    o.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        md = o.modifiers.new('bv', 'BEVEL')
        md.width = bevel
        md.segments = 2
    o.data.materials.append(material)
    return o


def plano(caminho, w, h, loc, rot=(90, 0, 0), rough=.45, coat=0.):
    """plano com imagem; rot em graus. Com rot=(90,0,0) a frente olha para -Y (câmera) e o topo da imagem fica em +Z"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=[math.radians(r) for r in rot])
    o = bpy.context.object
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat_img(caminho, rough, coat))
    return o


def cilindro(r, h, loc, material, v=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, vertices=v)
    o = bpy.context.object
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return o


def pacote(img, w, h, loc, esp=.028, incl=0., rz=0.):
    """embalagem a vácuo: miolo fino + frente com a foto real"""
    x, y, z = loc
    caixa('pac', (w * .97, esp, h * .97), (x, y + esp / 2, z), mat('filme', '#5A1E22', .35, coat=.5), bevel=.006,
          rot=(math.radians(-incl), 0, math.radians(rz)))
    p = plano(img, w, h, (x, y - .0005, z), rot=(90 - incl, 0, rz), rough=.22, coat=.6)
    return p


def saquinho(img, w, h, prof, loc):
    """complemento genérico (flocão, feijão, arroz): pacote retangular com rótulo"""
    x, y, z = loc
    caixa('saco', (w, prof, h), (x, y + prof / 2, z), mat('saco_' + os.path.basename(img), '#DDDDDD', .5), bevel=.01)
    plano(img, w * .98, h * .98, (x, y - .001, z), rough=.5)


def chao_sombra():
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    c = bpy.context.object
    c.is_shadow_catcher = True
    c.data.materials.append(mat('chao', '#FFFFFF', .8))


def luzes(alvo=(0, 0, 1)):
    w = cena.world = bpy.data.worlds.new('mundo')
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = lin('#F3EEE6')
    bg.inputs['Strength'].default_value = .38
    for nome, loc, en, tam in (('chave', (-2.6, -3.2, 3.6), 560, 2.4), ('preench', (3.2, -2.4, 2.2), 200, 3.0), ('recorte', (1.0, 3.0, 3.2), 300, 2.0)):
        bpy.ops.object.light_add(type='AREA', location=loc)
        l = bpy.context.object
        l.data.energy = en
        l.data.size = tam
        d = bpy.data.objects.new('alvo_' + nome, None)
        cena.collection.objects.link(d)
        d.location = alvo
        c = l.constraints.new('TRACK_TO')
        c.target = d
        c.track_axis = 'TRACK_NEGATIVE_Z'
        c.up_axis = 'UP_Y'


def camera(loc, alvo, lente=50):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object
    cam.data.lens = lente
    d = bpy.data.objects.new('alvo_cam', None)
    cena.collection.objects.link(d)
    d.location = alvo
    c = cam.constraints.new('TRACK_TO')
    c.target = d
    c.track_axis = 'TRACK_NEGATIVE_Z'
    c.up_axis = 'UP_Y'
    cena.camera = cam


PAC_JB = ['jb-dianteiro', 'jb-traseiro', 'jb-ponta-agulha', 'jb-coxao-duro', 'jb-cubos-traseiro']
PAC_CH = ['ch-bertin-ponta-500', 'ch-bertin-dianteiro-500', 'ch-bertin-ponta-1kg', 'ch-bertin-dianteiro-1kg']
prod = lambda n: A(f'assets/prod/{n}.webp')
tex = lambda n: A(f'fonte/blender/tex/{n}.png')


# ===================== ponto extra: Espaço da refeição =====================
def cena_cross():
    W, D = 1.0, .46
    caixa('base', (W + .04, D + .04, .12), (0, 0, .06), NAVY())
    for sx in (-1, 1):
        caixa('lateral', (.025, D, 1.42), (sx * (W / 2 + .0125), 0, .12 + .71), NAVY())
    caixa('fundo', (W, .02, 1.42), (0, D / 2 - .01, .12 + .71), NAVY2())
    niveis = [.42, .80, 1.18]
    for z in niveis:
        caixa('prat', (W, D - .02, .022), (0, 0, z), BRANCO())
        caixa('testa', (W, .012, .05), (0, -D / 2 + .006, z + .004), VERM())
    # cabeçalho trocável (P09 60 x 30 cm em escala do módulo: 1,0 x 0,5)
    caixa('cab_caixa', (W + .05, .05, .52), (0, -.02, 1.56 + .26), NAVY())
    plano(A(f'assets/pecas/arte-p09-{VAR}.png'), W + .04, .51, (0, -.046, 1.56 + .26), rough=.35)
    # prateleira do meio: a carne (o produto da receita)
    carnes = {'cuscuz': PAC_CH[:2] + PAC_JB[:2], 'feijoada': PAC_JB[:4], 'carreteiro': PAC_JB[1:3] + PAC_CH[2:4], 'recheio': PAC_JB[2:] + PAC_JB[:1]}[VAR]
    for i, n in enumerate(carnes):
        x = -W / 2 + .13 + i * .245
        for k in range(2):
            pacote(prod(n), .21, .16, (x, -.14 + k * .05, .80 + .011 + .085), incl=12)
    # prateleira de cima: complementos da receita
    comp = {'cuscuz': ['flocao'], 'feijoada': ['feijao', 'arroz'], 'carreteiro': ['arroz', 'cebola'], 'recheio': ['goma', 'flocao']}[VAR]
    for i in range(6):
        n = comp[i % len(comp)]
        saquinho(tex(n), .13, .19, .07, (-W / 2 + .1 + i * .16, -.12, 1.18 + .011 + .095))
    # prateleira de baixo: reposição da carne
    for i, n in enumerate((carnes * 2)[:4]):
        pacote(prod(n), .21, .16, (-W / 2 + .13 + i * .245, -.12, .42 + .011 + .085), incl=12)
    # base: volume do complemento principal (pacotes maiores), sem ocupar o corredor
    base = {'cuscuz': 'flocao', 'feijoada': 'feijao', 'carreteiro': 'arroz', 'recheio': 'goma'}[VAR]
    for i in range(5):
        saquinho(tex(base), .16, .24, .09, (-W / 2 + .11 + i * .195, -.1, .12 + .12))
    # P05 placa A5 de serviço, presa na lateral direita
    caixa('haste', (.012, .12, .012), (W / 2 + .07, -.12, 1.30), ACO(), bevel=0)
    caixa('placa_fundo', (.152, .008, .214), (W / 2 + .13, -.19, 1.30), BRANCO(), bevel=.002)
    plano(A('assets/pecas/arte-p05.png'), .148, .21, (W / 2 + .13, -.1945, 1.30), rough=.3)
    # etiquetas de preço (P04) na testa
    for i in range(4):
        plano(A('assets/pecas/arte-p04.png'), .09, .036, (-W / 2 + .13 + i * .245, -D / 2 - .002, .80 + .03), rough=.3)
    luzes((0, 0, 1.0))
    camera((-1.55, -3.1, 1.55), (.05, 0, 1.02), 52)


# ===================== ponto natural: gôndola =====================
def cena_gondola():
    W, D = 1.25, .45
    caixa('rodape', (W, D, .14), (0, 0, .07), mat('rodape', '#3A3F4B', .5))
    caixa('costas', (W, .03, 1.62), (0, D / 2, .81), mat('costas', '#BFC5CE', .55))
    for sx in (-1, 1):
        caixa('coluna', (.04, .05, 1.66), (sx * (W / 2 + .02), D / 2, .83), ACO(), bevel=.002)
    niveis = [.14, .52, .90, 1.28]
    for z in niveis[1:]:
        caixa('prat', (W, D - .04, .02), (0, -.02, z), CINZA(), bevel=.002)
        caixa('trilho', (W, .01, .045), (0, -D / 2 + .005, z - .005), mat('trilho', '#2A2D36', .4))
    # bloco Jerked Beef Friboi (duas prateleiras do meio) e bloco Charque Bertin (abaixo), separados por família
    def fileira(z, nomes, n=5):
        for i in range(n):
            nm = nomes[i % len(nomes)]
            x = -W / 2 + .13 + i * .245
            for k in range(2):
                pacote(prod(nm), .21, .16, (x, -.13 + k * .05, z + .01 + .085), incl=10)
    fileira(niveis[2], PAC_JB)
    fileira(niveis[3], PAC_JB[::-1])
    fileira(niveis[1], PAC_CH)
    fileira(niveis[0] + .0, PAC_CH[::-1])
    # P03 faixa de gôndola na régua do bloco Jerked (60 x 6 cm, dois segmentos)
    for x in (-.31, .31):
        plano(A('assets/pecas/arte-p03.png'), .6, .06, (x, -D / 2 - .002, niveis[3] - .0055), rough=.3)
    # P04 etiquetas sob cada SKU
    for z in niveis[1:3]:
        for i in range(5):
            plano(A('assets/pecas/arte-p04.png'), .085, .034, (-W / 2 + .13 + i * .245, -D / 2 - .002, z - .005), rough=.3)
    # P02 stopper perpendicular na extremidade, na altura de interceptação
    caixa('st_braco', (.012, .06, .012), (-W / 2 + .04, -D / 2 - .03, .79), ACO(), bevel=0)
    plano(A('assets/pecas/arte-p02.png'), .30, .20, (-W / 2 + .04, -D / 2 - .21, .79), rot=(90, 0, -90), rough=.3)
    plano(A('assets/pecas/arte-p02.png'), .30, .20, (-W / 2 + .041, -D / 2 - .21, .79), rot=(90, 0, 90), rough=.3)
    # P05 placa A5 de serviço rente à estrutura, lado direito, centro a 1,25 m
    caixa('p5_fundo', (.152, .008, .214), (W / 2 - .12, -D / 2 - .03, 1.12), BRANCO(), bevel=.002)
    plano(A('assets/pecas/arte-p05.png'), .148, .21, (W / 2 - .12, -D / 2 - .0345, 1.12), rough=.3)
    luzes((0, 0, 1.0))
    camera((-1.75, -2.45, 1.5), (.05, 0, .8), 42)


# ===================== estação de degustação =====================
def cena_balcao():
    W, D, H = 1.0, .5, .92
    caixa('balcao', (W, D, H), (0, 0, H / 2), NAVY(), bevel=.006)
    plano(tex('balcao-frente'), W - .02, H - .04, (0, -D / 2 - .002, H / 2), rough=.4)
    caixa('tampo', (W + .06, D + .06, .035), (0, 0, H + .0175), BRANCO(), bevel=.004)
    for sx in (-1, 1):
        caixa('mastro', (.025, .025, .9), (sx * (W / 2 - .03), D / 2 - .05, H + .45), ACO(), bevel=0)
    caixa('testeira_fundo', (W, .02, .34), (0, D / 2 - .05, H + .78), NAVY(), bevel=.003)
    plano(A('assets/pecas/arte-p07.png'), W - .01, .333, (0, D / 2 - .061, H + .78), rough=.3)
    top = H + .035
    # pratinhos de prova com a receita do KV (decalque no topo)
    for i, (x, y) in enumerate(((-.26, -.08), (-.08, -.14), (.1, -.08), (-.17, .05), (.01, .02))):
        cilindro(.075, .012, (x, y, top + .006), BRANCO())
        plano(A('assets/kv/prato-ne.webp'), .14, .14, (x, y, top + .0125), rot=(0, 0, i * 40), rough=.5)
    # panela com a receita
    cilindro(.12, .09, (.3, .1, top + .045), mat('panela', '#26262B', .35, .4))
    plano(A('assets/kv/prato-ne.webp'), .2, .2, (.3, .1, top + .091), rot=(0, 0, 20), rough=.5)
    # o produto da receita, em pé ao lado, e os cartões P08
    pacote(prod('jb-traseiro'), .19, .145, (-.34, .14, top + .075), incl=14)
    pacote(prod('ch-bertin-ponta-500'), .19, .145, (.14, .16, top + .075), incl=14)
    for k in range(8):
        caixa('cartao', (.105, .148, .0012), (.36, -.17, top + .001 + k * .0013), BRANCO(), bevel=0, rot=(0, 0, math.radians(8)))
    plano(A('assets/pecas/arte-p08.png'), .105, .148, (.36, -.17, top + .0125), rot=(0, 0, 8), rough=.4)
    luzes((0, 0, .95))
    camera((-1.3, -2.6, 1.55), (0, 0, .95), 46)


chao_sombra()
{'cross': cena_cross, 'gondola': cena_gondola, 'balcao': cena_balcao}[MODO]()

cena.render.engine = 'CYCLES'
try:
    pr = bpy.context.preferences.addons['cycles'].preferences
    pr.compute_device_type = 'METAL'
    pr.get_devices()
    for d in pr.devices:
        d.use = True
    cena.cycles.device = 'GPU'
except Exception as e:
    print('GPU indisponível', e)
cena.cycles.samples = AMOSTRAS
cena.cycles.use_denoising = True
cena.render.film_transparent = True
cena.view_settings.view_transform = 'Standard'
cena.view_settings.look = 'Medium High Contrast'
cena.render.resolution_x, cena.render.resolution_y = (1400, 1600) if MODO != 'gondola' else (1500, 1500)
cena.render.image_settings.file_format = 'PNG'
cena.render.image_settings.color_mode = 'RGBA'
cena.render.filepath = SAIDA
bpy.ops.render.render(write_still=True)
print('RENDER OK', SAIDA)
