"""beatgrid.py: measure a song's REAL beat grid before any cut is planned (polyframe-edit step 2).

  * librosa's tempo scalar is often off by 1-3 % -> never trust it; fit the grid to onsets instead
  * score candidates at 0.5x / 1x / 2x of the estimate on full-band + KICK-band (40-160 Hz) onset strength
  * phase comes from the kick band (the full band can lock onto off-beat hats -> every cut half a beat late)
  * report: period, bpm, beat0, downbeat guess, the strongest kick hits (slam candidates), RMS sections
Usage:
  python beatgrid.py SONG.wav [--start S --end E] [--out beat_data.json] [--bpm-hint 158]
Times are float seconds in the SONG's clock. Convert to frames only at the very last step.
"""
import argparse, json, sys
import numpy as np, librosa, scipy.signal as ss

ap = argparse.ArgumentParser()
ap.add_argument('song'); ap.add_argument('--start', type=float, default=0.0); ap.add_argument('--end', type=float, default=None)
ap.add_argument('--out', default=None); ap.add_argument('--bpm-hint', type=float, default=None)
ap.add_argument('--hits', type=int, default=12, help='how many strongest kick hits to list')
a = ap.parse_args()

y, sr = librosa.load(a.song, sr=22050, mono=True, offset=a.start, duration=(a.end - a.start) if a.end else None)
H = 64
full = librosa.onset.onset_strength(y=y, sr=sr, hop_length=H)
b, bb = ss.butter(4, [40 / (sr / 2), 160 / (sr / 2)], 'band'); lo = ss.filtfilt(b, bb, y)
kick = librosa.onset.onset_strength(y=lo, sr=sr, hop_length=H)
t = librosa.times_like(full, sr=sr, hop_length=H)
sc = full / (full.max() + 1e-9) + kick / (kick.max() + 1e-9)
dur = len(y) / sr

est = a.bpm_hint or float(np.atleast_1d(librosa.beat.beat_track(onset_envelope=full, sr=sr, hop_length=H)[0])[0])
def fit(bpm0):
    p0 = 60.0 / bpm0; best = None
    for per in np.linspace(p0 * 0.985, p0 * 1.015, 301):
        for ph in np.arange(0, per, 0.003):
            g = np.arange(ph, dur, per); s = np.interp(g, t, sc).mean()
            if best is None or s > best[0]: best = (s, per, ph)
    s, per, ph = best
    g = np.arange(ph, dur, per)
    # match: share of grid beats with a real onset peak within 40 ms
    pk, _ = ss.find_peaks(sc, height=np.percentile(sc, 75), distance=max(1, int(0.08 * sr / H)))
    pt = t[pk]
    err = np.array([np.min(np.abs(pt - x)) if len(pt) else 1 for x in g])
    return {'bpm': 60 / per, 'period': per, 'beat0': ph, 'score': float(s), 'match': float((err < 0.04).mean()),
            'mean_abs_ms': float(np.mean(err[err < 0.04]) * 1000) if (err < 0.04).any() else None}
cands = {f'{m}x': fit(est * m) for m in (0.5, 1, 2) if 50 <= est * m <= 220}
# winner = best transient coverage (match); within 2 % match the higher onset score wins.
# (score alone prefers half-time grids: they only sit on the strongest hits.) Half-time stays listed for slow cuts.
top = max(v['match'] for v in cands.values())
win = max(((k, v) for k, v in cands.items() if v['match'] >= top - 0.02), key=lambda kv: kv[1]['score'] * (1.12 if kv[0] == '1x' else 1.0))
W = win[1]; per, ph = W['period'], W['beat0']
grid = np.arange(ph, dur, per)
kv = np.interp(grid, t, kick)
mod4 = [float(kv[m::4].mean()) for m in range(4)]
down = int(np.argmax(mod4))
# strongest kick hits on the grid (slam candidates: use 2-3 of them for whole-frame impacts)
order = np.argsort(kv)[::-1][:a.hits]
hits = sorted([{'beat': int(i), 't': round(float(grid[i]) + a.start, 4), 'strength': round(float(kv[i] / kv.max()), 3)} for i in order], key=lambda h: h['t'])
# RMS per bar -> sections (drops = jumps of 6+ dB)
rms = librosa.feature.rms(y=y, hop_length=512)[0]; rt = librosa.times_like(rms, sr=sr, hop_length=512)
bars = []
for i in range(down, len(grid) - 4, 4):
    m = (rt >= grid[i]) & (rt < grid[i + 4]); db = float(20 * np.log10(rms[m].mean() + 1e-9))
    bars.append({'bar_beat': i, 't': round(float(grid[i]) + a.start, 4), 'db': round(db, 1)})
for i in range(1, len(bars)):
    d = bars[i]['db'] - bars[i - 1]['db']
    if d >= 6: bars[i]['mark'] = 'DROP/ENTRY'
    elif d <= -6: bars[i]['mark'] = 'BREAK'
out = {'song': a.song, 'clock': 'song seconds', 'winner': win[0], 'bpm': round(W['bpm'], 3), 'period': round(per, 5),
       'beat0': round(ph + a.start, 4), 'downbeat_phase_mod4': down, 'kick_by_mod4': [round(x, 3) for x in mod4],
       'candidates': {k: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in cands.items()},
       'strongest_kicks': hits, 'bars': bars,
       'formula': f'beat(n) = {ph + a.start:.4f} + n*{per:.5f}   (downbeats: n % 4 == {down})'}
print(f"BPM {W['bpm']:.2f}  period {per:.5f}s  beat0 {ph + a.start:.4f}s  winner {win[0]}  match {W['match']:.0%}  downbeat n%4=={down}")
print('candidates:', {k: (round(v['bpm'], 2), round(v['score'], 3), f"{v['match']:.0%}") for k, v in cands.items()})
print('strongest kicks:', [(h['t'], h['strength']) for h in hits[:8]])
print('sections:', [(b_['t'], b_['db'], b_['mark']) for b_ in bars if 'mark' in b_])
if W['match'] < 0.9: print('WARN: grid match < 90 % -> tempo changes or weak drums: fit per section (--start/--end) or split drums (hpss/demucs)')
if a.out: json.dump(out, open(a.out, 'w'), indent=1); print('->', a.out)
