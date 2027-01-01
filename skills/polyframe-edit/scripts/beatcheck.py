"""beatcheck.py: after EVERY render, prove the cuts sit on the beat (polyframe-edit step 7).

Finds the hard cuts in the rendered video (frame difference), measures the beat grid from the RENDER'S OWN audio
(so encoder priming / mux offsets are included), and reports each cut's distance to the nearest beat and half beat.
  must fix: > 3 frames   |   good: <= 1.5 frames
Usage:
  python beatcheck.py RENDER.mp4 [--from S --to E] [--grid beat_data.json --offset X]   # grid in render seconds = song + offset
  python beatcheck.py RENDER.mp4 --from 89 --to 148 --cut-thresh 28
A systematic same-sign error on every cut = an audio offset in the output chain: fix it with ONE offset constant,
never by hand-moving each cut.
"""
import argparse, json, subprocess, sys
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('video'); ap.add_argument('--from', dest='t0', type=float, default=0.0); ap.add_argument('--to', dest='t1', type=float, default=None)
ap.add_argument('--grid', default=None, help='beat_data.json from beatgrid.py (song clock)'); ap.add_argument('--offset', type=float, default=0.0, help='render time = song time + offset')
ap.add_argument('--cut-thresh', type=float, default=28.0, help='mean abs diff on a 96x54 gray thumbnail that counts as a cut')
ap.add_argument('--json', default=None)
a = ap.parse_args()

def probe(k):
    return subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', f'stream={k}', '-of', 'csv=p=0', a.video], capture_output=True, text=True).stdout.strip().split()[0].strip(',')
num, den = probe('r_frame_rate').split('/'); fps = float(num) / float(den)
dur = a.t1 - a.t0 if a.t1 else None
cmd = ['ffmpeg', '-v', 'error', '-ss', str(a.t0), '-i', a.video] + (['-t', str(dur)] if dur else []) + ['-vf', 'scale=96:54,format=gray', '-f', 'rawvideo', '-']
raw = subprocess.run(cmd, capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 54, 96).astype(np.float32)
d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
cut_idx = [i + 1 for i in range(len(d)) if d[i] > a.cut_thresh and (i == 0 or d[i] > 2.5 * np.median(d[max(0, i - 6):i + 6]))]
cuts = [a.t0 + i / fps for i in cut_idx]

if a.grid:
    G = json.load(open(a.grid)); per = G['period']; b0 = G['beat0'] + a.offset
else:
    import librosa, scipy.signal as ss
    au = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a.t0), '-i', a.video] + (['-t', str(dur)] if dur else []) + ['-vn', '-ac', '1', '-ar', '22050', '-f', 'f32le', '-'], capture_output=True).stdout
    y = np.frombuffer(au, np.float32); sr = 22050; H = 64
    on = librosa.onset.onset_strength(y=y, sr=sr, hop_length=H); b, bb = ss.butter(4, [40 / (sr / 2), 160 / (sr / 2)], 'band')
    kk = librosa.onset.onset_strength(y=ss.filtfilt(b, bb, y), sr=sr, hop_length=H); sc = on / on.max() + kk / kk.max()
    t = librosa.times_like(on, sr=sr, hop_length=H); est = float(np.atleast_1d(librosa.beat.beat_track(onset_envelope=on, sr=sr, hop_length=H)[0])[0])
    best = None
    for per_ in np.linspace(60 / est * 0.985, 60 / est * 1.015, 201):
        for ph in np.arange(0, per_, 0.003):
            s = np.interp(np.arange(ph, len(y) / sr, per_), t, sc).mean()
            if best is None or s > best[0]: best = (s, per_, ph)
    _, per, ph = best; b0 = a.t0 + ph
    print(f'grid measured from the render audio: {60 / per:.2f} BPM, beat0 {b0:.4f}s')
rows = []
for c in cuts:
    n = (c - b0) / per; full = (n - round(n)) * per; half = (2 * n - round(2 * n)) * per / 2
    on_half = abs(half) < abs(full) - 1e-6
    e = half if on_half else full
    rows.append({'t': round(c, 4), 'frame': int(round(c * fps)), 'beat': round(n, 2), 'err_ms': round(e * 1000, 1), 'err_f': round(e * fps, 2), 'on': 'half' if on_half else 'beat'})
bad = [r for r in rows if abs(r['err_f']) > 3]
print(f'{len(rows)} cuts @ {fps:g} fps')
for r in rows: print(f"  {r['t']:9.3f}s  beat {r['beat']:8.2f}  {r['err_f']:+6.2f} f ({r['err_ms']:+.0f} ms) {r['on']}{'   <-- FIX' if abs(r['err_f']) > 3 else ''}")
if rows:
    e = np.array([r['err_f'] for r in rows]); print(f'mean |err| {np.abs(e).mean():.2f} f, max {np.abs(e).max():.2f} f, mean signed {e.mean():+.2f} f, >3f: {len(bad)}')
    if len(rows) >= 4 and abs(e.mean()) > 1.5 and np.std(e) < 1.0: print('NOTE: same-sign offset on every cut -> output/audio offset, fix with one constant')
if a.json: json.dump({'fps': fps, 'period': per, 'beat0': b0, 'cuts': rows}, open(a.json, 'w'), indent=1)
sys.exit(1 if bad else 0)
