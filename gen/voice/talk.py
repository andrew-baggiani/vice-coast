"""Records what people answer when you talk to them in your own words (site/js/says.js), with Kokoro, an open voice model (Apache 2.0) that runs offline.
usage: python3 talk.py render [who ...]   one small file per line into the cache (TALK_CACHE, default /tmp/talk_cache); lines that are there already are skipped. Start two of these on two cores
       python3 talk.py pack               the cache into site/js/voice/talk<n>.webm (three kinds of people each) and talk.js (where every line is)
needs node, kokoro-onnx, soundfile, ffmpeg with libopus and the model files (KOKORO=/path with kokoro.onnx and voices.bin; KOKORO_MODEL=the full-precision model, three times as fast on most machines)
A pack is an ordinary WebM file with one Opus track, one cluster per line. wit's player (talk.js) cuts out a cluster, puts HEAD in front of it, and has a small complete WebM to decode."""
import os, re, sys, json, base64, struct, subprocess, tempfile, numpy as np, soundfile as sf
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); import street
J, src = street.J, street.src; cache = os.environ.get('TALK_CACHE', '/tmp/talk_cache'); PER = 3
SAID = json.loads(subprocess.run(['node', '--input-type=module', '-e', f"import {{SELF,voiced}} from '{J}/says.js';import {{NAMES}} from '{J}/lines.js';const o={{}};for(const w in SELF)o[w]=voiced(w,NAMES[w]||[w[0].toUpperCase()+w.slice(1)]);console.log(JSON.stringify(o))"], capture_output=True, text=True, check=True).stdout)
FIX = {'’': "'", '…': '...', '¡': '', '¿': '', 'Tía': 'Tia', 'Claro que sí': 'Claro kay see', 'Ooh là là': 'Ooh la la', 'Ayy.': 'Ay.', 'Mmm.': 'Mm.', 'DJ': 'D J', 'a dj': 'a D J'}
QUICK = re.compile(r"^(Where\? Where|Nope\. Nope|I knew it|Yo\.|Okay!|Quick one)")
def speak(K, w, t, style):
    mixv, sp, pt = street.VOICE[w]; txt = t
    for a, b in FIX.items(): txt = txt.replace(a, b)
    v = sp / pt * (1.1 if QUICK.search(t) else 1); say = lambda v: K.create(txt, voice=style, speed=min(v, 1.6), lang='en-gb' if w in ('tourist', 'holiday', 'fisher') else 'en-us'); a, sr = say(v); trim = lambda a: np.trim_zeros(np.where(np.abs(a) < .004, 0, a)); fast = len(t) / (len(trim(a)) / sr * pt)
    if fast > 22: a, sr = say(v * 19 / fast) # nobody can follow that
    a = trim(a); a = np.concatenate([a / max(1e-6, np.abs(a).max()) * .92, np.zeros(int(sr * .06))]); return a, sr, pt
def packets(b): # the Opus packets out of a WebM file
    out = []; i = 0
    def num(i, keep=0):
        n = 1; m = 0x80
        while not b[i] & m: m >>= 1; n += 1
        v = b[i] if keep else b[i] & (m - 1)
        for k in range(1, n): v = v << 8 | b[i + k]
        return v, i + n, n
    while i < len(b):
        e, i, _ = num(i, 1); n, i, w = num(i)
        if e in (0x18538067, 0x1F43B675): continue # step inside the segment and its clusters
        if e == 0xA3: out.append(b[i + 4:i + n])
        i += n
    return out
def render(only):
    from kokoro_onnx import Kokoro; import onnxruntime as ort; so = ort.SessionOptions(); so.intra_op_num_threads = int(os.environ.get('THREADS', 1)); K = Kokoro.from_session(ort.InferenceSession(os.environ.get('KOKORO_MODEL', src + '/kokoro.onnx'), so, providers=['CPUExecutionProvider']), src + '/voices.bin')
    for w in only or SAID:
        os.makedirs(f'{cache}/{w}', exist_ok=True); style = sum(K.get_voice_style(v) * q for v, q in street.VOICE[w][0].items()); new = 0
        for t in SAID[w]:
            f = f'{cache}/{w}/{street.key(w, t)}.webm'
            if os.path.exists(f): continue
            a, sr, pt = speak(K, w, t, style); new += 1
            with tempfile.TemporaryDirectory() as d:
                sf.write(d + '/a.wav', a, sr); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', d + '/a.wav', '-af', f'asetrate={round(sr * pt)},aresample=48000,highpass=f=80,acompressor=threshold=-18dB:ratio=2.8:makeup=3dB', '-ac', '1', '-c:a', 'libopus', '-b:a', '12k', '-vbr', 'on', '-frame_duration', '60', '-application', 'voip', '-map_metadata', '-1', '-fflags', '+bitexact', d + '/a.webm'], check=True); os.replace(d + '/a.webm', f + '.part') if os.stat(d).st_dev == os.stat(cache).st_dev else open(f + '.part', 'wb').write(open(d + '/a.webm', 'rb').read()); os.replace(f + '.part', f)
        print(w, len(SAID[w]), 'lines,', new, 'new', flush=True)
vint = lambda n, w: (n | 1 << 7 * w).to_bytes(w, 'big'); el = lambda i, b: bytes.fromhex(i) + vint(len(b), 1 if len(b) < 127 else 2 if len(b) < 16383 else 4) + b; u = lambda n: n.to_bytes(max(1, (n.bit_length() + 7) // 8), 'big')
HEAD = el('1A45DFA3', el('4286', u(1)) + el('42F7', u(1)) + el('42F2', u(4)) + el('42F3', u(8)) + el('4282', b'webm') + el('4287', u(4)) + el('4285', u(2))) + bytes.fromhex('18538067') + b'\x01' + b'\xff' * 7 + el('1549A966', el('2AD7B1', u(1000000)) + el('4D80', b'vice') + el('5741', b'vice')) + el('1654AE6B', el('AE', el('D7', u(1)) + el('73C5', u(1)) + el('9C', u(0)) + el('86', b'A_OPUS') + el('56AA', u(6500000)) + el('56BB', u(80000000)) + el('83', u(2)) + el('E1', el('B5', struct.pack('>d', 48000)) + el('9F', u(1))) + el('63A2', b'OpusHead' + struct.pack('<BBHIhB', 1, 1, 312, 48000, 0, 0))))
def pack():
    who = list(SAID); idx = {}; tot = 0
    for f in os.listdir(J + '/voice'):
        if re.match(r'talk\d+\.webm$', f): os.remove(J + '/voice/' + f)
    for g in range(0, len(who), PER):
        out = bytearray(HEAD); at = 0
        for w in who[g:g + PER]:
            L = []; start = len(out)
            for t in SAID[w]:
                k = street.key(w, t); f = f'{cache}/{w}/{k}.webm'
                if not os.path.exists(f): print('missing', w, t); continue
                P = packets(open(f, 'rb').read()); body = bytes.fromhex('E784') + at.to_bytes(4, 'big') + b''.join(el('A3', b'\x81' + struct.pack('>h', i * 60) + b'\x80' + p) for i, p in enumerate(P)); c = bytes.fromhex('1F43B675') + vint(len(body), 4) + body; out += c; L.append(k + ' ' + np.base_repr(len(c), 36).lower()); at += len(P) * 60 + 200
            idx[w] = [g // PER, start, ','.join(L)]
        f = f'{J}/voice/talk{g // PER}.webm'; open(f, 'wb').write(out); tot += len(out); print(os.path.basename(f), ' '.join(who[g:g + PER]), len(out) // 1024, 'KB', round(at / 1000), 's')
    open(J + '/voice/talk.js', 'w').write('// recorded with Kokoro by gen/voice/talk.py. who: [pack, where their lines start, key and length of every line]\nexport const HEAD = ' + json.dumps(base64.b64encode(HEAD).decode()) + ';\nexport default ' + json.dumps(idx, separators=(',', ':')) + ';\n'); print(round(tot / 1e6, 1), 'MB,', sum(len(v[2].split(',')) for v in idx.values()), 'lines')
if __name__ == '__main__': pack() if sys.argv[1:2] == ['pack'] else render(sys.argv[2:])
