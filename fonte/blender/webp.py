#!/usr/bin/env python3
# Converte os renders de assets/3d para webp: tira o véu do apanhador de sombra (chão inteiro levemente escuro)
# e mantém só a sombra de contato. Rodar da raiz: python3 fonte/blender/webp.py
import glob
from PIL import Image
for f in glob.glob('assets/3d/*.png'):
    im = Image.open(f).convert('RGBA'); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a < 255 and max(r, g, b) < 14:
                px[x, y] = (r, g, b, max(0, min(255, int((a - 50) * 1.7))))
    bb = im.getchannel('A').getbbox(); im = im.crop(bb); im.thumbnail((1100, 1100))
    im.save(f[:-4] + '.webp', quality=88, method=6); print('webp', f, im.size)
