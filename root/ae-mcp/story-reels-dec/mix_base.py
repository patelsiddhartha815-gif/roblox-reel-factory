"""python mix_reels.py <id...>: VO (clock) + real recorded CC0 ambience/SFX. Levels are RMS dB relative to the voice at -20."""
import json, subprocess, re, sys, numpy as np, soundfile as sf
from pathlib import Path
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import uniform_filter1d
R = Path(__file__).parent; SR = 48000; db = lambda g: 10 ** (g / 20); cache = {}
def load(p):
    p = str(p)
    if p not in cache: cache[p] = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    return cache[p]
N_ = dict(panting=321127, whine=118970, growl=532967, thunder=338091, thunder2=458015, knock=629987, crack=524312, drag=578488, push=558254, stone=364711, creak=125957, flap=50736, buzz=553075, flick=881763, off=440499, on=788643, crowd=637466, car=237337, match=237391, blow=242867, kids=396118, handle=214003, steps=637556, whoosh=486234, fire=363092, dirt=504626,
          night=436528, birds=471891, wind=159509, rumble=856174, cave=825964, punch=593886, thud=879272, place=434130, steps2=521587, click=640020, typing=754201)
def snd(n):
    if n in ('deep', 'glitch'): return load(R / 'assets/sfx' / {'deep': 'deep_impact.wav', 'glitch': 'glitch_stab_a.wav'}[n])
    for d in ('fs', 'old'):
        p = R / f'assets/sfx/{d}/fs-{N_[n]}.mp3'
        if p.exists(): return load(p)
    raise FileNotFoundError(n)
def env10(x): h = 480; m = x[:len(x) // h * h].reshape(-1, h * 2); return np.sqrt((m ** 2).mean(1) + 1e-12)
def lp(x, fc): return sosfiltfilt(butter(4, fc / (SR / 2), output='sos'), x, axis=0).astype(np.float32)
def meas(p):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(p), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])
def tools(S, DUR, N):
    k = ''; out = np.zeros((N, 2), np.float32); log = []
    def w(si, word, nth=1):
        c = 0
        for x in S[si]['words']:
            if re.sub(r"[^a-z']", '', x['w'].lower()) == word:
                c += 1
                if c == nth: return x['s']
        raise KeyError((k, si, word))
    sh = lambda i: (S[i]['shot_s'], S[i]['shot_e'])
    def add(x, a): a = int(a * SR);
    def hit(n, t, g=-18, a=0, b=None, rate=1.0, low=None, fo=.12, at=None):
        """slice a..b of sound n, its loudest 10 ms (or `at`) lands on t, loudest window set to g dB"""
        x = snd(n)[int(a * SR):int(b * SR) if b else None].copy()
        if rate != 1: idx = np.arange(0, len(x) - 1, rate); x = np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1).astype(np.float32)
        if low: x = lp(x, low)
        e = env10(x); pk = e.argmax() * .01 if at is None else (at - a) / rate; x *= db(g) / e.max(); m = min(len(x), int(fo * SR)); x[-m:] *= np.linspace(1, 0, m)[:, None]
        m = min(len(x), 240); x[:m] *= np.linspace(0, 1, m)[:, None]; s = int((t - pk) * SR)
        if s < 0: x = x[-s:]; s = 0
        q = min(N, s + len(x)); out[s:q] += x[:max(0, q - s)]; log.append((round(t, 2), n))
    def bed(n, t0, t1, g=-44, off=0, fi=.25, fo=.25, low=None):
        t1 = min(t1, DUR); x = snd(n)[int(off * SR):]; m = int((t1 - t0) * SR)
        if len(x) < m:  # loop with a 0.3 s crossfade
            c = int(.3 * SR); r = np.linspace(0, 1, c)[:, None]; y = x.copy()
            while len(y) < m: y = np.concatenate([y[:-c], y[-c:] * (1 - r) + x[:c] * r, x[c:]])
            x = y
        x = x[:m].copy(); x = lp(x, low) if low else x; x *= db(g) / np.sqrt((x ** 2).mean() + 1e-12)
        for f, rev in ((fi, 0), (fo, 1)):
            c = min(m, int(f * SR)); r = np.linspace(0, 1, c)[:, None]
            if rev: x[-c:] *= r[::-1]
            else: x[:c] *= r
        s = int(t0 * SR); q = min(N, s + m); out[s:q] += x[:q - s]
    return hit, bed, w, sh, out, log
