"""breakdown.py VIDEO --out DIR   measure everything about an edit, in parallel, and list fixes."""
import argparse, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--out', required=True); ap.add_argument('--no-dna', action='store_true'); a = ap.parse_args()
os.makedirs(a.out, exist_ok=True); V = a.video; PE = os.path.expanduser(r'~\.claude\skills\polyframe-edit\scripts')
run = lambda c, t=240: subprocess.run(c, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=t)
ff = lambda *x: run(['ffmpeg', '-hide_banner', '-y', *x])
pr = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', V]).stdout)
vs = next(s for s in pr['streams'] if s['codec_type'] == 'video'); au = next((s for s in pr['streams'] if s['codec_type'] == 'audio'), None)
n, d = map(int, vs['r_frame_rate'].split('/')); fps = n / d; dur = float(pr['format']['duration']); W, H = vs['width'], vs['height']
def loud():
    if not au: return None
    e = ff('-i', V, '-af', 'ebur128=peak=true,silencedetect=n=-45dB:d=0.35', '-vn', '-f', 'null', '-').stderr; s = e[e.rfind('Integrated'):]; g = lambda p: float(re.search(p, s)[1])
    return {'lufs': g(r'I:\s*(-?[\d.]+)'), 'lra': g(r'LRA:\s*(-?[\d.]+)'), 'true_peak': g(r'Peak:\s*(-?[\d.]+)'), 'silences': re.findall(r'silence_start: ([\d.]+)', e)}
def pic():
    e = ff('-i', V, '-an', '-vf', 'scale=270:-2,blackdetect=d=0.04:pix_th=0.06,freezedetect=n=0.0008:d=0.4,signalstats,metadata=print:key=lavfi.signalstats.YAVG', '-f', 'null', '-').stderr; y = [float(x) for x in re.findall(r'YAVG=([\d.]+)', e)]
    return {'black': re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', e), 'freeze': re.findall(r'freeze_start: ([\d.]+)', e), 'luma_mean': sum(y) / max(1, len(y)), 'first_frame_luma': y[0] if y else None, 'frames': len(y)}
def beat():
    if not au: return None
    w = os.path.join(a.out, 'audio.wav'); ff('-i', V, '-vn', '-ac', '1', '-ar', '22050', w); g = os.path.join(a.out, 'grid.json'); r = run([sys.executable, os.path.join(PE, 'beatgrid.py'), w, '--out', g]); 
    if not os.path.exists(g): raise RuntimeError(r.stderr[-200:])
    return r.stdout.splitlines()[0]
def cuts():
    r = run([sys.executable, os.path.join(PE, 'beatcheck.py'), V]); 
    if r.returncode: raise RuntimeError(r.stderr[-200:])
    return r.stdout[-1500:]
def dna():
    if a.no_dna: return 'skipped'
    r = run([sys.executable, os.path.join(PE, 'refdna.py'), V, '--out-dir', os.path.join(a.out, 'dna')], 600)
    if r.returncode: raise RuntimeError((r.stderr or r.stdout)[-200:])
    return r.stdout
def sheet(name, ss, t, k, col):
    r = max(1, -(-k // col)); x = ff('-ss', f'{max(0, ss):.3f}', '-t', f'{t:.3f}', '-i', V, '-vf', f'fps={k / t:.4f},scale=240:-2,tile={col}x{r}', '-frames:v', '1', os.path.join(a.out, name))
    if x.returncode: raise RuntimeError(x.stderr[-200:])
    return name
J = {'loudness': loud, 'picture': pic, 'beat': beat, 'cuts_vs_beat': cuts, 'effects': dna, 'sheet': lambda: sheet('sheet.jpg', 0, dur, 40, 10), 'hook': lambda: sheet('hook.jpg', 0, min(3, dur), 12, 6), 'end': lambda: sheet('end.jpg', dur - 1.5, 1.5, 12, 6)}
R, bad = {}, {}
with ThreadPoolExecutor(4) as p:
    F = {k: p.submit(f) for k, f in J.items()}
    for k, f in F.items():
        try: R[k] = f.result()
        except Exception as e: bad[k] = str(e).strip()[-200:]
br = int(pr['format'].get('bit_rate', 0)) / 1e6; L, P = R.get('loudness'), R.get('picture'); fix = []
if min(W, H) < 1080: fix.append(f'Resolution is {W}x{H}: go back to a 1080p+ source, upscaling only hides it')
if W > H: fix.append('Landscape: reframe to 9:16 around the subject for Reels/Shorts')
if br < 6 and min(W, H) >= 1080: fix.append(f'Bitrate {br:.1f} Mbps is low for 1080p motion: export at 12-20 Mbps')
if not au: fix.append('No audio track: add music and real SFX')
if L:
    if L['lufs'] < -13: fix.append(f"Quiet mix ({L['lufs']} LUFS): bring music to about -11 LUFS")
    if L['true_peak'] > -0.5: fix.append(f"True peak {L['true_peak']} dBTP can clip: limit below -1")
    if L['silences']: fix.append('Silent gaps at ' + ', '.join(L['silences'][:6]) + ' s: check each is on purpose')
if P:
    if P['black']: fix.append('Black frames at ' + ', '.join(f'{x}-{y}' for x, y in P['black'][:6]) + ' s')
    if P['freeze']: fix.append('Frozen picture at ' + ', '.join(P['freeze'][:6]) + ' s')
    if P['first_frame_luma'] is not None and P['first_frame_luma'] < 28: fix.append('First frame is nearly black: weak thumbnail and hook')
    if P['luma_mean'] < 40: fix.append(f"Dark overall (mean luma {P['luma_mean']:.0f}/255): lift the subject")
for k, e in bad.items(): fix.append(f'CHECK FAILED, not a pass: {k}: {e}')
T = [f'# Breakdown: {os.path.basename(V)}', f'{W}x{H}, {fps:.2f} fps, {dur:.2f} s, {br:.1f} Mbps, audio: {au["codec_name"] if au else "none"}', '', '## Fix list', *([f'{i}. {x}' for i, x in enumerate(fix, 1)] or ['Nothing flagged by the numbers. Look at the sheets.']), '', '## Sound', json.dumps(L), str(R.get('beat')), '', '## Picture', json.dumps(P), '', '## Cuts against the beat', '```', str(R.get('cuts_vs_beat')), '```', '', '## Shots, effects, grade', '```', str(R.get('effects')), '```']
open(os.path.join(a.out, 'report.md'), 'w', encoding='utf-8').write('\n'.join(T)); json.dump({'fix': fix, 'failed': bad, **R}, open(os.path.join(a.out, 'report.json'), 'w', encoding='utf-8'), indent=1)
print('\n'.join(T[:T.index('## Shots, effects, grade')])); print('->', a.out)
