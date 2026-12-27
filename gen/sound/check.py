"""Listens to downloaded takes with an open sound-recognition model (CED, 527 AudioSet classes) and measures them.
usage: python3 check.py [name ...]      needs sherpa-onnx, soundfile, librosa; TAGGER=/path/to/sherpa-onnx-ced-base-audio-tagging-2024-04-19"""
import os, sys, glob, json, subprocess, numpy as np, soundfile as sf, sherpa_onnx
SND = os.environ.get('SND', '/home/claude/snd'); B = os.environ.get('TAGGER', SND + '/tagger/sherpa-onnx-ced-base-audio-tagging-2024-04-19')
T = sherpa_onnx.AudioTagging(sherpa_onnx.AudioTaggingConfig(model=sherpa_onnx.AudioTaggingModelConfig(ced=B + '/model.int8.onnx', num_threads=2, provider='cpu'), labels=B + '/class_labels_indices.csv', top_k=527))
def load(f, sr=44100, ch=1):
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-ac', str(ch), '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; a = np.frombuffer(r, np.float32); return a.reshape(-1, ch) if ch > 1 else a
def tags(a16):
    if len(a16) < 16000: a16 = np.concatenate([a16, np.zeros(16000 - len(a16), np.float32)])
    s = T.create_stream(); s.accept_waveform(16000, a16); return {q.name: q.prob for q in T.compute(s)}
def onsets(a, sr=44100): # separate bangs/steps: peaks of the 10 ms loudness that rise 12 dB over what came before
    h = sr // 100; n = len(a) // h; e = np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1) + 1e-12); d = 20 * np.log10(e); pk = d.max(); o = []; last = -99
    for i in range(1, n):
        if d[i] > pk - 26 and d[i] > min(d[max(0, i - 8):i]) + 10 and i - last > 9: o.append(i / 100); last = i
    return o
if __name__ == '__main__':
    want = sys.argv[1:]
    for f in sorted(glob.glob(SND + '/raw/*.mp3')):
        n, g = os.path.basename(f)[:-4].split('.') if os.path.basename(f).count('.') > 1 else (os.path.basename(f)[:-4], '')
        if want and n not in want: continue
        a = load(f); t = tags(load(f, 16000)); top = sorted(t.items(), key=lambda q: -q[1])[:6]; pk = np.abs(a).max(); lo = np.where(np.abs(a) > pk * .1)[0]; o = onsets(a)
        print(f"{n:13s} {len(a)/44100:4.1f}s peak {20*np.log10(pk+1e-9):5.1f} rms {20*np.log10(np.sqrt((a**2).mean())+1e-9):5.1f} from {lo[0]/44100:4.2f} to {lo[-1]/44100:4.2f} hits {len(o)} | " + ', '.join(f'{k} {v:.2f}' for k, v in top))
