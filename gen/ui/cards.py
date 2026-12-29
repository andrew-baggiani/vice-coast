# Puts the menu pictures (gen/ui/cards, shot by tools/pictures.mjs) onto two sheets: one version of the game may hold 512 files, so small ones travel together.
# usage: python3 gen/ui/cards.py   writes site/tex/ui/{jobs,cars}.webp and site/js/cards.js (which picture sits where)
import glob, json, math, os
from PIL import Image
R = os.path.dirname(os.path.abspath(__file__)) + '/'; S = R + '../../site/'; W, H = 480, 270; out = {}; os.makedirs(S + 'tex/ui', exist_ok=True)
for kind, name in (('job', 'jobs'), ('car', 'cars')):
    L = sorted(glob.glob(f'{R}cards/{kind}_*.webp')); n = math.ceil(math.sqrt(len(L))); rows = math.ceil(len(L) / n); im = Image.new('RGB', (n * W, rows * H), '#171b20')
    for i, f in enumerate(L): im.paste(Image.open(f).convert('RGB').resize((W, H)), (i % n * W, i // n * H))
    im.save(f'{S}tex/ui/{name}.webp', quality=82, method=6); out[kind] = [n, rows, [os.path.basename(f)[4:-5] for f in L]]; print(name, im.size, os.path.getsize(f'{S}tex/ui/{name}.webp') // 1024, 'KB')
open(S + 'js/cards.js', 'w').write('// made by gen/ui/cards.py: columns, rows and order of the pictures on tex/ui/jobs.webp and cars.webp\nexport default ' + json.dumps(out, separators=(',', ':')) + ';\n')
