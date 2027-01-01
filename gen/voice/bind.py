"""One version of the published game may hold 512 files, so the voices of the small jobs share a few: this moves voice/<job>.js into voice/jobs<n>.js.
Run it after make.py has recorded one of them (it also unpacks what is there). story.js knows which job is in which file by BOUND below. usage: python3 bind.py"""
import json, os, re
V = os.path.dirname(os.path.abspath(__file__)) + '/../../site/js/voice/'; BOUND = [['eel', 'getaway', 'riptide', 'sunset', 'map'], ['causeway', 'tail', 'pelicans', 'repo', 'midnight'], ['air', 'switch', 'cooler', 'taxi', 'arena', 'film']]
read = lambda f: json.loads(re.search(r'export default (\{.*\});', open(f).read(), re.S).group(1)) if os.path.exists(f) else {}
for n, L in enumerate(BOUND):
    f = f'{V}jobs{n}.js'; D = read(f)
    for j in L:
        if os.path.exists(V + j + '.js'): D[j] = read(V + j + '.js'); os.remove(V + j + '.js')
    open(f, 'w').write('// recorded with Kokoro by gen/voice/make.py, put together by bind.py\nexport default ' + json.dumps(D, separators=(',', ':')) + ';\n'); print(f'jobs{n}.js', {k: len(v) for k, v in D.items()}, os.path.getsize(f) // 1024, 'KB')
