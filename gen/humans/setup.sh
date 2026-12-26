#!/bin/sh
# Fetches everything build.py needs. Only for rebuilding characters; the game itself never needs this.
# Afterwards: HUMAN_SRC=$HOME/vice-src FACE_SRC=/tmp/pipdl/a/anny/data/faceunits01/targets/faceunits/ python3 build.py
set -e
SRC=${HUMAN_SRC:-$HOME/vice-src}; HERE=$(cd "$(dirname "$0")" && pwd); mkdir -p "$SRC/ara" /tmp/fonts /tmp/pipdl/a
pip install numpy scipy pillow opencv-python-headless embreex rectpack fonttools brotli
# MakeHuman base body, clothes, hair and skins (CC0), repackaged as an npm data package
cd "$SRC/ara" && npm pack ara3d-data@1.4.0 && tar xzf ara3d-data-1.4.0.tgz
# MPFB2: skeleton weights and targets (assets CC0)
cd "$SRC" && [ -d mpfb2 ] || git clone --depth 1 https://github.com/makehumancommunity/mpfb2
# Face units (blend shapes), from the anny wheel
cd /tmp/pipdl && pip download --no-deps anny==0.6.2 && (cd a && unzip -qo ../anny-*.whl)
# Mesh simplifier used for the levels of detail, and the texture helper
cd "$SRC" && [ -d meshoptimizer ] || git clone --depth 1 https://github.com/zeux/meshoptimizer
g++ -O3 -shared -fPIC meshoptimizer/src/*.cpp -o /tmp/meshopt.so
gcc -O3 -march=native -ffast-math -shared -fPIC "$HERE/fast.c" -o /tmp/fast.so -lm
# Lettering on shirts (SIL Open Font License)
for f in anton bangers righteous; do (cd /tmp/fonts && npm pack @fontsource/$f && mkdir -p x_$f && tar xzf fontsource-$f-*.tgz -C x_$f && python3 - "$f" <<'P'
import sys, glob
from fontTools.ttLib import TTFont
f = sys.argv[1]; t = TTFont(sorted(glob.glob(f'/tmp/fonts/x_{f}/**/{f}-latin-400-normal.woff*', recursive=True))[0]); t.flavor = None; t.save(f'/tmp/fonts/{f}.ttf')
P
); done
echo "For clips.py put UAL1.glb and UAL2.glb (Quaternius Universal Animation Library 1 and 2, CC0, quaternius.com) in $SRC"
echo "For gen/voice/make.py put kokoro.onnx and voices.bin (Kokoro 82M, Apache 2.0) in $SRC/kokoro and set KOKORO=$SRC/kokoro"
