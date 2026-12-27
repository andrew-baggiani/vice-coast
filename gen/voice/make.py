"""Records every line of dialogue with Kokoro (Apache 2.0 open voice model) and packs it for the game.
usage: python3 make.py [job ...]   needs kokoro-onnx, soundfile, ffmpeg and the model files (KOKORO=/path with kokoro.onnx and voices.bin)
Writes site/js/voice/<job>.js: { key: base64 mp3 }.  The key is a hash of speaker + text, see vkey() in story.js."""
import re, os, json, base64, subprocess, sys, tempfile, numpy as np, soundfile as sf
here = os.path.dirname(os.path.abspath(__file__)); J = here + '/../../site/js/'; out = J + 'voice/'; os.makedirs(out, exist_ok=True); src = os.environ.get('KOKORO', '/home/claude/src/kokoro')
VOICE = {'Miko': ('am_puck', 1.08), 'Coral': ('af_heart', 1.02), 'Juno': ('af_nova', 1.08), 'Marlowe': ('am_onyx', .95), 'DJ Halogen': ('am_fenrir', 1.06), 'Old Salt': ('am_santa', 1.0), 'Tía Pilar': ('ef_dora', 1.10), 'Stunt Sal': ('bm_fable', 1.06), 'Lifeguard Bo': ('am_michael', 1.10), 'Chrome Club': ('em_alex', 1.05), 'Teller': ('af_bella', 1.04)}
def key(w, t):
    h = 5381
    for c in w + '|' + t: h = (h * 33 + ord(c)) & 0xffffffff
    s = ''; d = '0123456789abcdefghijklmnopqrstuvwxyz'
    while h: s = d[h % 36] + s; h //= 36
    return s or '0'
Q = r"\['([^'\]]{2,20})', '((?:[^'\\]|\\.)*)'\]"
jobs = {}
s = open(J + 'missions.js').read(); s = s[s.index('export const MISSIONS'):]
for m in re.split(r"\{ id: '", s)[1:]:
    i = m[:m.index("'")]; L = re.findall(Q, m) + re.findall(r"M\.say\('([^']+)', '((?:[^'\\]|\\.)*)'", m); jobs.setdefault(i, []).extend(x for x in L if x[0] in VOICE)
h = open(J + 'heist.js').read(); jobs['heist'] = [x for x in re.findall(Q, h) + re.findall(r"M\.say\('([^']+)', '((?:[^'\\]|\\.)*)'", h) + re.findall(r"once\('\w', '([^']+)', '((?:[^'\\]|\\.)*)'", h) if x[0] in VOICE] + [('Stunt Sal', 'Up is the green one! Go up!'), ('Juno', 'Bag in the back, foot on the floor!')]
s = open(J + 'script.js').read()
for part in ('INTRO', 'OUTRO'):
    b = s[s.index('export const ' + part):]; b = b[:b.index('\n};')]
    for m in re.finditer(r"(\w+): \[((?:\['[^\]]*'\](?:, )?)+)\]", b): jobs.setdefault(m.group(1), []).extend(re.findall(Q, m.group(2)))
jobs['film'] = re.findall(Q, s[s.index('export const FILM'):])
if '--list' in sys.argv: print({k: len(v) for k, v in jobs.items()}, sum(map(len, jobs.values()))); sys.exit()
only = [a for a in sys.argv[1:] if not a.startswith('-')]; jobs = {k: v for k, v in jobs.items() if not only or k in only}
from kokoro_onnx import Kokoro
K = Kokoro(src + '/kokoro.onnx', src + '/voices.bin'); tot = 0
for j, L in jobs.items():
    D = {}
    for w, t in dict.fromkeys(L):
        v, sp = VOICE[w]; txt = t.replace('’', "'").replace('…', '...').replace('—', ', ').replace('Goooood', 'Good')
        a, sr = K.create(txt, voice=v, speed=sp, lang='en-us'); a = np.trim_zeros(np.where(np.abs(a) < .004, 0, a)); a = a / max(1e-6, np.abs(a).max()) * .92
        with tempfile.TemporaryDirectory() as d: sf.write(d + '/a.wav', a, sr); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', d + '/a.wav', '-af', 'highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:makeup=3dB', '-ac', '1', '-ar', '24000', '-b:a', '40k', d + '/a.mp3'], check=True); b = open(d + '/a.mp3', 'rb').read()
        D[key(w, t)] = base64.b64encode(b).decode(); tot += len(a) / sr
    open(out + j + '.js', 'w').write('// recorded with Kokoro by gen/voice/make.py\nexport default ' + json.dumps(D, separators=(',', ':')) + ';\n'); print(j, len(D), os.path.getsize(out + j + '.js') // 1024, 'KB', flush=True)
print(round(tot), 'seconds of speech')
