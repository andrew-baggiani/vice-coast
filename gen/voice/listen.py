"""Listens to the street recordings with a small speech recogniser and lists the lines it hears differently.
usage: python3 listen.py [who ...]   needs sherpa-onnx, ffmpeg and ASR=/path/to/sherpa-onnx-whisper-tiny.en"""
import os, re, json, base64, subprocess, sys, difflib, numpy as np, sherpa_onnx
here = os.path.dirname(os.path.abspath(__file__)); J = os.path.abspath(here + '/../../site/js'); m = os.environ.get('ASR', '/home/claude/src/asr/sherpa-onnx-whisper-tiny.en')
R = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=m + '/tiny.en-encoder.int8.onnx', decoder=m + '/tiny.en-decoder.int8.onnx', tokens=m + '/tiny.en-tokens.txt', num_threads=1)
from street import key, T, duo
norm = lambda s: re.sub(r'[^a-z0-9 ]', '', re.sub(r'[-—]', ' ', s.lower().replace('’', '')).replace('  ', ' ')).strip()
only = [a for a in sys.argv[1:] if not a.startswith('-')]; bad = n = 0
for name, lines in [(f'st_{w}', [(w, c, t) for c, ls in L.items() for t in ls]) for w, L in T.items()] + [('duo', [(kn, c, t) for _, kn, c, t in duo()])]:
    f = f'{J}/voice/{name}.js'
    if only and name.replace('st_', '') not in only or not os.path.exists(f): continue
    D = json.loads(re.search(r'export default (\{.*\});', open(f).read(), re.S).group(1)); b = k = 0
    for w, c, t in lines:
        d = D.get(key(w, t))
        if not d: print('  missing', w, c, t); bad += 1; continue
        a = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', 'pipe:0', '-ar', '16000', '-ac', '1', '-f', 's16le', 'pipe:1'], input=base64.b64decode(d), capture_output=True).stdout, np.int16).astype(np.float32) / 32768
        s = R.create_stream(); s.accept_waveform(16000, np.concatenate([np.zeros(4000, np.float32), a, np.zeros(6000, np.float32)])); R.decode_stream(s); h = s.result.text; q = difflib.SequenceMatcher(None, norm(t), norm(h)).ratio(); n += 1; k += 1; sec = len(a) / 16000; rate = len(t) / sec
        if q < .72 or rate > 26 or rate < 6: b += 1; print(f'  {w:9s} {c:7s} {q:.2f} {sec:.1f}s {rate:4.1f}/s  {t}  ->  {h.strip()}')
    print(name, k, 'lines,', b, 'to look at', flush=True); bad += b
print(n, 'lines,', bad, 'to look at')
