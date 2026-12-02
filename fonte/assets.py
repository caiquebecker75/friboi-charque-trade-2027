#!/usr/bin/env python3
# (as imagens com máscara suave do treinamento foram extraídas com a máscara aplicada: extract_image + smask)
# Prepara os assets do deck a partir do material da Friboi (rodar da raiz: python3 fonte/assets.py)
#   material/ : KVs, lâmina e treinamento enviados pela Friboi (pacote Smash de 27/11/2026)
#   fonte/kv-camadas/ : camadas dos PSDs dos KVs (psd-tools); fonte/extraido/ : imagens do treinamento
import pathlib, shutil
from PIL import Image, ImageOps, ImageFilter, ImageDraw

R = pathlib.Path(__file__).resolve().parent.parent
K, X, A = R / 'fonte/kv-camadas', R / 'fonte/extraido', R / 'assets'
BORDON = pathlib.Path('/Volumes/hd caique becker/Mac Caique/Projetos/bordon-enlatados-trade/v3/assets')
for d in ['kv', 'prod', 'logos', 'fotos', 'clientes', 'img']:
    (A / d).mkdir(parents=True, exist_ok=True)

AM, VM, NAVY = (253, 195, 0), (226, 2, 29), (25, 27, 76)


def salva(im, nome, larg=None, q=86):
    if larg and im.width > larg:
        im = im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS)
    p = A / nome
    if p.suffix == '.jpg':
        im.convert('RGB').save(p, quality=q, optimize=True, progressive=True)
    else:
        im.save(p, quality=q, method=6)
    print(nome, im.size)


def recorta(im):
    bb = im.getchannel('A').getbbox() if im.mode == 'RGBA' else None
    return im.crop(bb) if bb else im


def tinge(caminho, cor):
    """vetor preto com transparência vira a cor da marca"""
    im = Image.open(caminho).convert('RGBA')
    alfa = im.getchannel('A')
    cheio = Image.new('RGBA', im.size, cor + (255,))
    cheio.putalpha(alfa)
    return recorta(cheio)


def sem_fundo_branco(caminho, lim=238):
    """tira o fundo branco das embalagens fotografadas: preenche a partir das bordas"""
    im = Image.open(caminho).convert('RGBA')
    w, h = im.size
    mask = Image.new('L', (w + 2, h + 2), 0)
    rgb = im.convert('RGB')
    base = Image.new('RGB', (w + 2, h + 2), (255, 255, 255))
    base.paste(rgb, (1, 1))
    # pixels quase brancos ligados à borda viram fundo
    claro = base.convert('L').point(lambda v: 255 if v >= lim else 0)
    ImageDraw.floodfill(claro, (0, 0), 128)
    fundo = claro.point(lambda v: 255 if v == 128 else 0).crop((1, 1, w + 1, h + 1))
    fundo = fundo.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    im.putalpha(ImageOps.invert(fundo))
    return recorta(im)


# ---------- KV: camadas ----------
salva(Image.open(R / 'material/FRI_241_KV_CARNE SECA_NORDESTE.jpg'), 'kv/kv-ne.jpg', 1920, 84)
salva(Image.open(R / 'material/FRI_241_KV_CARNE SECA_SUDESTE.jpg'), 'kv/kv-se.jpg', 1920, 84)
salva(recorta(Image.open(K / 'no-prato-1.png').convert('RGBA')), 'kv/prato-ne.webp', 1500)
salva(recorta(Image.open(K / 'su-prato-3.png').convert('RGBA')), 'kv/prato-se.webp', 1500)
salva(recorta(Image.open(K / 'no-selo100-0.png').convert('RGBA')), 'kv/selo100.webp', 500)
salva(recorta(Image.open(K / 'no-logofriboi-1.png').convert('RGBA')), 'kv/friboi-vm.webp', 900)
salva(recorta(Image.open(K / 'no-titulo-0.png').convert('RGBA')), 'kv/friboi-br.webp', 900)
salva(recorta(Image.open(K / 'no-logofriboi-0.png').convert('RGBA')), 'kv/onda.webp', 1800)
salva(tinge(K / 'no-raios-0.png', AM), 'kv/raios.webp', 900)
salva(tinge(K / 'no-seta-0.png', AM), 'kv/seta.webp', 500)
salva(tinge(K / 'no-sub-0.png', VM), 'kv/pincel.webp', 1200)
linhas = Image.open(K / 'no-bg-1.png').convert('RGBA')
salva(tinge(K / 'no-bg-1.png', (255, 255, 255)), 'kv/linhas.webp', 1600)
for lado, arq in (('dianteiro', 'no-mkp-0.png'), ('traseiro', 'no-mkp-1.png')):
    salva(recorta(Image.open(K / arq).convert('RGBA')), f'prod/jb-{lado}-400.webp', 900)

# ---------- embalagens do treinamento ----------
def pacote(caminho, m=24, r=14):
    """embalagem a vácuo do treinamento: corta a moldura de filme e arredonda os cantos"""
    im = Image.open(caminho).convert('RGBA')
    im = im.crop((m + 6, m, im.width - m, im.height - m))
    mk = Image.new('L', im.size, 0)
    ImageDraw.Draw(mk).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    im.putalpha(mk)
    return im


for arq, nome in [('t05_39', 'jb-coxao-duro'), ('t05_40', 'jb-dianteiro'), ('t05_41', 'jb-ponta-agulha'), ('t06_44', 'jb-cubos-traseiro'), ('t06_45', 'jb-traseiro')]:
    salva(pacote(X / f'{arq}.png'), f'prod/{nome}.webp', 800)
for arq, nome in [('t12_123', 'ch-bertin-ponta-1kg'), ('t12_124', 'ch-bertin-ponta-pe'), ('t12_125', 'ch-bertin-ponta-500'), ('t12_126', 'ch-bertin-dianteiro-1kg'),
                  ('t12_127', 'ch-bertin-dianteiro-pe'), ('t12_128', 'ch-bertin-dianteiro-500')]:
    salva(sem_fundo_branco(X / f'{arq}.png'), f'prod/{nome}.webp', 800)

salva(recorta(Image.open(X / 't04_35.png').convert('RGBA')), 'prod/jb-linha.webp', 1400)

# ---------- logos ----------
for arq, nome in [('t11_117', 'bertin'), ('t03_26', 'independencia'), ('t03_22', 'anglo'), ('t03_24', 'charquito'), ('t02_15', 'jerked-charque'), ('t07_91', 'jerked-charque-br'), ('t14_178', 'friboi-onda')]:
    salva(recorta(Image.open(X / f'{arq}.png').convert('RGBA')), f'logos/{nome}.webp', 700)
for f in ['logo-preto.png', 'logo-lime.png', 'logo-branco.svg', '75lab-black.png', '75lab-lime.png']:
    shutil.copy(BORDON / 'logos' / f, A / 'logos' / f)
for f in ['seara.png', 'hersheys.png', 'polenghi.png', 'lactalis.png', 'parmalat.png', 'unilever.png', '3coracoes.png', 'madalena.png']:
    shutil.copy(BORDON / 'clientes' / f, A / 'clientes' / f)
for k in range(4):
    shutil.copy(BORDON / f'kv/fumaca-{k}.png', A / f'kv/fumaca-{k}.png')

# ---------- fotos ----------
for arq, nome, larg in [('t02_17', 'tapioca', 1200), ('t10_113', 'acebolado', 1100), ('t07_48', 'mae-filha', 1600), ('t13_131', 'provando', 1600),
                        ('t14_156', 'equipe', 1400), ('t15_182', 'balanca', 700), ('t15_188', 'conferindo', 700), ('t15_189', 'gondola-limpa', 700),
                        ('t15_190', 'repositora', 700), ('t16_193', 'abastecendo', 700), ('t16_194', 'celular', 700), ('t16_197', 'organizando', 700),
                        ('t16_198', 'expondo', 700), ('t17_201', 'promotora', 1400), ('t08_95', 'kv-sal-sol', 1600), ('t09_98', 'kv-sal-sol-2', 1400),
                        ('t09_100', 'pdv-display', 500), ('t09_101', 'pdv-ilha-gondola', 900), ('t09_102', 'pdv-impressos', 900), ('t09_103', 'pdv-cartaz', 500),
                        ('t09_104', 'pdv-balcao', 600), ('t09_105', 'pdv-ilha', 900), ('t09_106', 'pdv-bandeja', 600), ('t09_107', 'pdv-wobbler', 600)]:
    im = Image.open(X / f'{arq}.png')
    ext = 'webp' if im.mode == 'RGBA' else 'jpg'
    salva(recorta(im.convert('RGBA')) if ext == 'webp' else im, f'fotos/{nome}.{ext}', larg)

# lâmina: recortes das fotos de prato (página 1 em 2598 x 3626)
lam = Image.open(X / 'l01_24.png').convert('RGB')
salva(lam.crop((1330, 70, 2530, 960)), 'fotos/pastel.jpg', 1100)
salva(lam.crop((70, 1560, 1380, 3000)), 'fotos/cubos-cebola.jpg', 1100)
lam2 = Image.open(X / 'l02_3.png').convert('RGB')
print('ok')
