#!/bin/bash
# Renders finais das peças 3D (rodar da raiz do projeto): bash fonte/blender/renderizar.sh
B=/Applications/Blender.app/Contents/MacOS/Blender
cd "$(dirname "$0")/../.."
for v in cuscuz feijoada carreteiro recheio; do $B -b -P fonte/blender/cena.py -- cross "$PWD/assets/3d/cross-$v.png" 128 $v >/dev/null 2>&1; echo "ok cross $v"; done
$B -b -P fonte/blender/cena.py -- gondola "$PWD/assets/3d/gondola.png" 128 >/dev/null 2>&1; echo "ok gondola"
$B -b -P fonte/blender/cena.py -- balcao "$PWD/assets/3d/balcao.png" 128 >/dev/null 2>&1; echo "ok balcao"
python3 fonte/blender/webp.py
