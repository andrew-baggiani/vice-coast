"""Records what people on the street say (site/js/lines.js) with Kokoro, an open voice model (Apache 2.0) that runs offline.
usage: python3 street.py [who ...]   needs node, kokoro-onnx, soundfile, ffmpeg and the model files (KOKORO=/path with kokoro.onnx and voices.bin)
Writes site/js/voice/st_<who>.js: { key: base64 mp3 }, key = vkey(who, text) in story.js. Only lines that are new or changed are recorded again; --all does everything."""
import os, re, json, base64, subprocess, sys, tempfile, numpy as np, soundfile as sf
here = os.path.dirname(os.path.abspath(__file__)); J = os.path.abspath(here + '/../../site/js'); out = J + '/voice/'; src = os.environ.get('KOKORO', '/home/claude/src/kokoro')
# who: ({voice: share}, speed, pitch)
VOICE = {
    'tourist': ({'bm_fable': .5, 'bm_daniel': .5}, 1.02, 1), 'surfer': ({'am_liam': .6, 'am_puck': .4}, .98, 1), 'street': ({'am_fenrir': .55, 'am_onyx': .45}, 1.1, 1.02), 'suit': ({'am_adam': .5, 'am_eric': .5}, 1.14, 1),
    'vaquero': ({'am_onyx': .4, 'em_alex': .6}, .94, .97), 'grandpa': ({'am_santa': 1}, 1.0, 1), 'runner': ({'am_echo': .5, 'am_liam': .5}, 1.16, 1.03), 'worker': ({'am_michael': .3, 'am_adam': .7}, 1.04, .96), 'bigman': ({'am_onyx': .7, 'am_santa': .3}, 1.0, .95),
    'sundress': ({'af_bella': .5, 'af_heart': .5}, 1.08, 1.02), 'jogger': ({'af_nova': .5, 'af_sarah': .5}, 1.14, 1), 'office': ({'af_kore': .6, 'af_alloy': .4}, 1.04, .98), 'beach': ({'af_sky': .6, 'af_aoede': .4}, 1.0, 1.03), 'night': ({'af_river': .45, 'af_bella': .55}, 1.0, .96),
    'abuela': ({'ef_dora': .75, 'bf_emma': .25}, .98, .92), 'student': ({'af_jessica': .5, 'af_aoede': .5}, 1.16, 1.03), 'holiday': ({'bf_isabella': .5, 'bf_alice': .5}, 1.06, 1), 'clerk': ({'am_eric': .6, 'am_echo': .4}, 1.06, 1), 'bouncer': ({'am_onyx': 1}, .92, .92),
    'jazz': ({'am_onyx': .45, 'bm_george': .55}, .92, .95), 'fed': ({'am_adam': .55, 'am_fenrir': .45}, 1.0, .94), 'boxer': ({'am_fenrir': .7, 'am_puck': .3}, 1.06, .96), 'fisher': ({'bm_george': .55, 'bm_lewis': .45}, .98, .95), 'baller': ({'am_puck': .5, 'am_michael': .5}, 1.1, .95), 'velvet': ({'am_onyx': .5, 'am_fenrir': .5}, .94, .88),
    'reporter': ({'af_kore': .45, 'af_nova': .55}, 1.14, 1), 'nurse': ({'af_heart': .6, 'af_alloy': .4}, 1.04, .96), 'roadcrew': ({'af_river': .6, 'af_kore': .4}, 1.02, .93), 'marta': ({'af_aoede': .5, 'af_kore': .5}, 1.1, .98), 'chef': ({'ef_dora': .5, 'af_bella': .5}, 1.06, 1), 'clerkf': ({'af_nicole': .15, 'af_sarah': .85}, 1.06, 1),
    'cop1': ({'am_eric': .45, 'am_onyx': .55}, 1.04, 1), 'cop2': ({'af_alloy': .6, 'af_nova': .4}, 1.08, .99),
    'miko': ({'am_puck': 1}, 1.08, 1), 'cal': ({'am_michael': .6, 'am_fenrir': .4}, 1.0, .97), 'wren': ({'af_sarah': .5, 'af_bella': .5}, 1.06, .99)}
HOT = {'stolen': (1.1, 1.05), 'bribed': (1.08, 1.04), 'runs': (1.1, 1.06), 'gun': (1.05, 1.02), 'fan': (1.06, 1.03), 'out': (1.08, 1.03), 'mad': (1.05, 1.02), 'fight': (1.08, 1.03), 'help': (1.06, 1.06), 'nope': (1.06, 1.03), 'you': (1.03, 1.01), 'dare': (1.02, 1.01), 'back': (1.06, 1.03), 'rob': (1.0, 1.03), 'call': (1.1, 1.04), 'crash': (1.08, 1.04), 'air': (1.1, 1.05), 'fast': (1.08, 1.03), 'cops': (1.06, 1.02), 'guns': (1.1, 1.04)} # faster and higher when it matters
def key(w, t):
    h = 5381
    for c in w + '|' + t: h = (h * 33 + ord(c)) & 0xffffffff
    s = ''; d = '0123456789abcdefghijklmnopqrstuvwxyz'
    while h: s = d[h % 36] + s; h //= 36
    return s or '0'
T = json.loads(subprocess.run(['node', '--input-type=module', '-e', f"import {{FOLKS,LEADS}} from '{J}/lines.js';console.log(JSON.stringify({{...FOLKS,...LEADS}}))"], capture_output=True, text=True, check=True).stdout)
def fetch(names, file, body): return json.loads(subprocess.run(['node', '--input-type=module', '-e', f"import {{{names}}} from '{J}/{file}';console.log(JSON.stringify({body}))"], capture_output=True, text=True, check=True).stdout)
def duo(): # Cal and Wren to each other: (voice, name in the key, occasion, text)
    q = fetch('DUO,TALK', 'duo.js', '{d:DUO,t:TALK}'); return [(w, w.capitalize(), c, t) for w in q['d'] for c, ls in q['d'][w].items() for t in ls] + [(n.lower(), n, 'talk', t) for e in q['t'] for n, t in e[1:]]
def main():
    only = [a for a in sys.argv[1:] if not a.startswith('-')]; from kokoro_onnx import Kokoro; K = Kokoro(src + '/kokoro.onnx', src + '/voices.bin'); tot = 0
    sets = [(f'st_{w}', [(w, w, c, t) for c, ls in L.items() for t in ls]) for w, L in T.items()] + [('duo', duo())]
    for name, lines in sets:
        if only and name.replace('st_', '') not in only: continue
        f = f'{out}{name}.js'; old = {}; D = {}; style = {}
        if os.path.exists(f) and '--all' not in sys.argv: old = json.loads(re.search(r'export default (\{.*\});', open(f).read(), re.S).group(1))
        for w, kn, c, t in lines:
            k = key(kn, t); mixv, sp, pt = VOICE[w]
            if k in old or k in D: D[k] = old.get(k) or D[k]; continue
            if w not in style: style[w] = sum(K.get_voice_style(v) * q for v, q in mixv.items())
            s2, p2 = HOT.get(c, (1, 1)); p = pt * p2; txt = t.replace('’', "'").replace('…', '...').replace('Ayyy', 'Ay').replace('Heyyy', 'Hey').replace('Hiii', 'Hi').replace('Nooo', 'No').replace('Duuude', 'Dude').replace('Ohhh', 'Oh').replace('H.R.', 'H R')
            say = lambda v: K.create(txt, voice=style[w], speed=min(v, 1.6), lang='en-gb' if w in ('tourist', 'holiday', 'fisher') else 'en-us'); a, sr = say(sp * s2 / p); fast = len(t) / (len(np.trim_zeros(np.where(np.abs(a) < .004, 0, a))) / sr * p)
            if fast > 23: a, sr = say(sp * s2 / p * 20 / fast) # nobody can follow that
            a = np.trim_zeros(np.where(np.abs(a) < .004, 0, a)); a = a / max(1e-6, np.abs(a).max()) * .92; tot += len(a) / sr / p
            with tempfile.TemporaryDirectory() as d:
                sf.write(d + '/a.wav', a, sr); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', d + '/a.wav', '-af', f'asetrate={round(sr * p)},aresample=24000,highpass=f=80,acompressor=threshold=-18dB:ratio=2.8:makeup=3dB', '-ac', '1', '-ar', '24000', '-b:a', '32k' if w in ('miko', 'cal', 'wren') else '24k', '-compression_level', '0', d + '/a.mp3'], check=True); D[k] = base64.b64encode(open(d + '/a.mp3', 'rb').read()).decode()
        open(f, 'w').write('// recorded with Kokoro by gen/voice/street.py\nexport default ' + json.dumps(D, separators=(',', ':')) + ';\n'); print(name, len(D), os.path.getsize(f) // 1024, 'KB', flush=True)
    print(round(tot), 'seconds of speech')
if __name__ == '__main__': main()
