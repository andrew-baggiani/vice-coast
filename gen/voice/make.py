"""Records every line of dialogue with Kokoro (Apache 2.0 open voice model) and packs it for the game.
usage: python3 make.py [job ...]   needs kokoro-onnx, soundfile, ffmpeg and the model files (KOKORO=/path with kokoro.onnx and voices.bin)
Writes site/js/voice/<job>.js: { key: base64 mp3 }.  The key is a hash of speaker + text, see vkey() in story.js."""
import re, os, json, base64, subprocess, sys, tempfile, numpy as np, soundfile as sf
here = os.path.dirname(os.path.abspath(__file__)); J = here + '/../../site/js/'; out = J + 'voice/'; os.makedirs(out, exist_ok=True); src = os.environ.get('KOKORO', '/home/claude/src/kokoro')
VOICE = {'Miko': ('am_puck', 1.08), 'Coral': ('af_heart', 1.02), 'Juno': ('af_nova', 1.08), 'Marlowe': ('am_onyx', .95), 'DJ Halogen': ('am_fenrir', 1.06), 'Old Salt': ('am_santa', 1.0), 'Tía Pilar': ('ef_dora', 1.10), 'Stunt Sal': ('bm_fable', 1.06), 'Lifeguard Bo': ('am_michael', 1.10), 'Chrome Club': ('em_alex', 1.05), 'Teller': ('af_bella', 1.04),
         # the Venice jobs. A blend is {voice: share}; the third number is pitch. Cal and Wren sound as they do in the street (street.py)
         'Cal': ({'am_michael': .6, 'am_fenrir': .4}, 1.0, .97), 'Wren': ({'af_sarah': .5, 'af_bella': .5}, 1.06, .99), 'Dot': ({'bf_emma': .6, 'bf_isabella': .4}, .98, .94), 'Vale': ({'bm_george': .7, 'bm_fable': .3}, 1.06, 1), 'The Commodore': ('bm_lewis', .96, .97)}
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
v = open(J + 'venice/jobs.js').read(); v = v[v.index('export const JOBS'):]
for m in re.split(r"\{ id: '", v)[1:]:
    i = m[:m.index("'")]; q = r"'((?:[^'\\]|\\.)*)'"; m = m[:m.index('\nconst beat')] if '\nconst beat' in m else m
    L = re.findall(Q, m) + re.findall(r"M\.say\('([^']+)', '((?:[^'\\]|\\.)*)'", m) + [x for a, b in re.findall(r"\{ Cal: " + q + ", Wren: " + q, m) for x in (('Cal', a), ('Wren', b))]; jobs[i] = [x for x in L if x[0] in VOICE]
b_ = json.loads(subprocess.run(['node', '--input-type=module', '-e', f"import {{BOSS}} from '{J}says.js';console.log(JSON.stringify(BOSS))"], capture_output=True, text=True, check=True).stdout) # whoever hires you for a job you made up
me_ = b_.pop('me') + b_.pop('end'); jobs['own'] = [(w, t) for w in VOICE if w not in ('Miko', 'Cal', 'Wren', 'Teller', 'Chrome Club') for v in b_.values() for t in (v if isinstance(v, list) else [v])] + [(w, t) for w in ('Miko', 'Cal', 'Wren') for t in me_]
if '--list' in sys.argv: print({k: len(v) for k, v in jobs.items()}, sum(map(len, jobs.values()))); sys.exit()
only = [a for a in sys.argv[1:] if not a.startswith('-')]; jobs = {k: v for k, v in jobs.items() if not only or k in only}
if '--check' in sys.argv: # listens to the recordings with a small speech recogniser and lists the lines it hears differently
    import sherpa_onnx, difflib; m = os.environ.get('ASR', '/home/claude/src/asr/sherpa-onnx-whisper-tiny.en'); A = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=m + '/tiny.en-encoder.int8.onnx', decoder=m + '/tiny.en-decoder.int8.onnx', tokens=m + '/tiny.en-tokens.txt', num_threads=1); norm = lambda s: re.sub(r'[^a-z0-9 ]', '', re.sub(r'[-—]', ' ', s.lower().replace('’', '')).replace('  ', ' ')).strip(); n = bad = 0
    for j, L in jobs.items():
        if not os.path.exists(out + j + '.js'): print(j, 'not recorded'); continue
        D = json.loads(re.search(r'export default (\{.*\});', open(out + j + '.js').read(), re.S).group(1))
        for w, t in dict.fromkeys(L):
            d = D.get(key(w, t)); n += 1
            if not d: print('  missing', j, w, t); bad += 1; continue
            a = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', 'pipe:0', '-ar', '16000', '-ac', '1', '-f', 's16le', 'pipe:1'], input=base64.b64decode(d), capture_output=True).stdout, np.int16).astype(np.float32) / 32768; st = A.create_stream(); st.accept_waveform(16000, np.concatenate([np.zeros(4000, np.float32), a, np.zeros(6000, np.float32)])); A.decode_stream(st); h = st.result.text; q = difflib.SequenceMatcher(None, norm(t), norm(h)).ratio(); r = len(t) / (len(a) / 16000)
            if q < .8 or r > 24 or r < 6: bad += 1; print(f'  {j:8s} {w:14s} {q:.2f} {r:4.1f}/s  {t}  ->  {h.strip()}')
    print(n, 'lines,', bad, 'to look at'); sys.exit()
from kokoro_onnx import Kokoro
K = Kokoro(os.environ.get('KOKORO_MODEL', src + '/kokoro.onnx'), src + '/voices.bin'); tot = 0
for j, L in jobs.items():
    D = {}
    for w, t in dict.fromkeys(L):
        v, sp, pt = (*VOICE[w], 1)[:3]; v = sum(K.get_voice_style(n) * k for n, k in v.items()) if isinstance(v, dict) else v; txt = t.replace('’', "'").replace('…', '...').replace('—', ', ').replace('Goooood', 'Good')
        a, sr = K.create(txt, voice=v, speed=sp / pt, lang='en-us'); a = np.trim_zeros(np.where(np.abs(a) < .004, 0, a)); a = a / max(1e-6, np.abs(a).max()) * .92
        with tempfile.TemporaryDirectory() as d: sf.write(d + '/a.wav', a, sr); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', d + '/a.wav', '-af', f'asetrate={round(sr * pt)},aresample=24000,highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:makeup=3dB', '-ac', '1', '-ar', '24000', '-b:a', '24k' if j == 'own' else '40k', d + '/a.mp3'], check=True); b = open(d + '/a.mp3', 'rb').read()
        D[key(w, t)] = base64.b64encode(b).decode(); tot += len(a) / sr
    open(out + j + '.js', 'w').write('// recorded with Kokoro by gen/voice/make.py\nexport default ' + json.dumps(D, separators=(',', ':')) + ';\n'); print(j, len(D), os.path.getsize(out + j + '.js') // 1024, 'KB', flush=True)
print(round(tot), 'seconds of speech')
