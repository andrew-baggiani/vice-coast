"""python fetch.py: downloads the people named in cast.py from the OpenGame Game Character Database (about 11 MB each) into GUEST_GLB. They may be used in the game but not passed on as files: read README.md first"""
import os, json, urllib.request, pathlib
from paths import WK
from cast import CAST
out = pathlib.Path(os.environ.get('GUEST_GLB', WK)); out.mkdir(parents=True, exist_ok=True); L = json.load(urllib.request.urlopen('https://raw.githubusercontent.com/opengamehq/game-character-database/main/data/catalogue.json'))['characters']; url = {c['id']: c['model'] for c in L}
for n in CAST:
    f = out / f'{n}.glb'
    if not f.exists(): print(n, flush=True); urllib.request.urlretrieve(url[n], f)
