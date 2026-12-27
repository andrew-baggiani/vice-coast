"""Puts the 20 rendered rooms on one sheet: 4 x 5 pictures of 512, then 20 small distance maps (0 at the glass, 1 at the back wall), then the 20 rooms without their furniture. usage: python3 shoppack.py"""
import paths
import os, sys, numpy as np; from PIL import Image
O = paths.OUT + 'shop/'; D = paths.SITE + 'tex/scan/'; S = Image.new('RGB', (2048, 4096)); srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - .055)
for i in range(20):
    f = f'{O}{i:02d}.png' if os.path.exists(f'{O}{i:02d}.png') else f'{O}q{i:02d}.png'; S.paste(Image.open(f).convert('RGB').resize((512, 512), Image.LANCZOS), (i % 4 * 512, i // 4 * 512))
    z = np.asarray(Image.open(f'{O}z{i:02d}.png')).astype(np.float32) / 65535; z = np.asarray(Image.fromarray(z).resize((256, 256), Image.NEAREST)); S.paste(Image.fromarray((srgb(z) * 255 + .5).astype(np.uint8)).convert('RGB'), (i % 8 * 256, 2560 + i // 8 * 256))
    w = f'{O}w{i:02d}.png'; S.paste(Image.open(w if os.path.exists(w) else f).convert('RGB').resize((256, 256), Image.LANCZOS), (i % 8 * 256, 3328 + i // 8 * 256))
S.save(D + 'shops.webp', quality=82, method=6); S.resize((1024, 2048), Image.LANCZOS).save(D + 'shops_512.webp', quality=80, method=6); S.save(paths.TMP + 'shops.png'); print(os.path.getsize(D + 'shops.webp') // 1024, os.path.getsize(D + 'shops_512.webp') // 1024, 'KB', [i for i in range(20) if not os.path.exists(f'{O}{i:02d}.png')])
