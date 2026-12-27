"""Downloads finished ElevenLabs sound generations and names them $SND/raw/<sound>.<set>.<generation id>.mp3
usage: python3 fetch.py <saved result of creative_get_flow_run_status> [...]      Links in those files expire, so they are never stored."""
import json, sys, os, subprocess, concurrent.futures as cf
here = os.path.dirname(os.path.abspath(__file__)); SND = os.environ.get('SND', '/home/claude/snd'); L = json.load(open(here + '/list.json')); os.makedirs(SND + '/raw', exist_ok=True)
M = json.load(open(SND + '/meta.json')) if os.path.exists(SND + '/meta.json') else {}; jobs = []; left = 0; unk = set(); nolink = 0
for f in sys.argv[1:]:
    s = open(f).read(); d = json.loads(s[s.index('{'):]); url = {}
    for m in d.get('media', []): url[m['generation_id']] = m.get('url') or m.get('master_url'); M[m['generation_id']] = {'model': m['model_id'], **{q['label']: q['value'] for q in m.get('settings', [])}}
    for l in d.get('generation_links', []): url.setdefault(l['generation_id'], l['download_url'])
    for g in d['generations']:
        if g.get('modality') != 'audio' or not g.get('prompt'): continue
        n = L.get(g['prompt'])
        if not n: unk.add(g['prompt']); continue
        M.setdefault(g['id'], {}).update(credits=(g.get('price') or {}).get('credits'), name=n[0], prompt=g['prompt'])
        if g['status'] != 'completed': left += g['status'] != 'failed'; continue
        u = url.get(g['id']) or g.get('content_url'); o = f"{SND}/raw/{n[0]}.{n[1]}.{g['id']}.mp3"
        if os.path.exists(o): continue
        if u: jobs.append((u, o))
        else: nolink += 1
json.dump(M, open(SND + '/meta.json', 'w'))
def get(j):
    r = subprocess.run(['curl', '-sSL', '-m', '90', '--retry', '3', '-o', j[1] + '.part', '-w', '%{http_code} %{size_download}', j[0]], capture_output=True, text=True); c = r.stdout.split()
    if c and c[0] == '200' and int(c[1]) > 800: os.rename(j[1] + '.part', j[1]); return 1
    print('failed', os.path.basename(j[1]), r.stdout, r.stderr[:200]); return 0
with cf.ThreadPoolExecutor(8) as ex: ok = sum(ex.map(get, jobs))
print(f'downloaded {ok} of {len(jobs)}; no link {nolink}; still being made {left}; unknown prompts {sorted(unk)}; credits so far {sum(m.get("credits") or 0 for m in M.values()):.0f}')
