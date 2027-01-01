"""Puts the 20 rendered rooms on one sheet: 4 x 5 pictures of 512 x 512, and below them the same rooms without their loose furniture, 512 x 304 each. rooms.webp holds how far away everything is
in both (red and green, 0 at the glass, 255 at the back wall), exact to the pixel: no lossy compression, no smoothing. First shops.py <n>, depth <n> and shell <n>. usage: python3 shoppack.py [folder with the second layer]"""
import os, sys, numpy as np; from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import paths
O = paths.OUT + 'shop/'; O2 = (sys.argv[1].rstrip('/') + '/') if len(sys.argv) > 1 else O; D = paths.SITE + 'tex/scan/'; S = Image.new('RGB', (2048, 4096)); R = np.zeros((2560, 2048, 3), np.uint8)
far = lambda p: (np.asarray(Image.fromarray(np.asarray(Image.open(p)).astype(np.float32) / 65535).resize((512, 512), Image.NEAREST)) * 255 + .5).astype(np.uint8)
for i in range(20):
    x, y = i % 4 * 512, i // 4 * 512; S.paste(Image.open(f'{O}{i:02d}.png').convert('RGB').resize((512, 512), Image.LANCZOS), (x, y)); S.paste(Image.open(f'{O2}w{i:02d}.png').convert('RGB').resize((512, 304), Image.LANCZOS), (x, 2560 + i // 4 * 304))
    R[y:y + 512, x:x + 512, 0] = a = far(f'{O}z{i:02d}.png'); R[y:y + 512, x:x + 512, 1] = np.maximum(far(f'{O2}y{i:02d}.png'), a)
Image.fromarray(R).save(D + 'rooms.webp', lossless=True, quality=100, method=6)
S.save(D + 'shops.webp', quality=84, method=6); S.resize((1024, 2048), Image.LANCZOS).save(D + 'shops_512.webp', quality=82, method=6); print(*[f'{n} {os.path.getsize(D + n) // 1024} KB' for n in ('rooms.webp', 'shops.webp', 'shops_512.webp')])
