"""python mix2.py <id...>: reference-style mix (TEMPOREX "Numbers" intro loop + voice matched to the reference + sparse scene SFX).
Reference (rngaSkOl3VM) measured: song at 1.20x, loop 17.047 s, constant level, voice 3 dB over music, -11 LUFS, SFX only for visible actions."""
import json, subprocess, re, sys, numpy as np, soundfile as sf
from pathlib import Path
from scipy.signal import butter, sosfiltfilt, firwin2, fftconvolve
from scipy.ndimage import uniform_filter1d
import mix_base as M
R = Path(__file__).parent; SR = 48000; db = lambda g: 10 ** (g / 20); DB = lambda x: 20 * np.log10(x + 1e-9)
M.N_.update(clap=412157, cgasp=763875, cscream=220817, yay=563845, door=556689, trunk=136535, box=346169, boxopen=364740, giggle=458645, bark=277058, page=215743, flip=573067, boots=533044, stomp=813053,
            pop=411462, gasp=509880, engine=401558, slide=743262, scrape=669449, run=459965, sigh=318089, beast=844096, mclick=215387, keys=538521, owl=465697, toon=563356, cloth=19291, breath=483702)
load, snd, env10, lp = M.load, M.snd, M.env10, M.lp

def music(dur, speed, dark):
    s = load(R / 'ref/song/C87YnB58sKE.wav'); a = int(.0646 * 1.2 * SR); L = int(17.047 * 1.2 * SR); x = s[a:a + L + 4800]
    idx = np.arange(0, len(x) - 1, speed); x = np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1).astype(np.float32); L = int(round(L / speed)); c = int(.008 * SR); r = np.linspace(0, 1, c)[:, None]
    one = x[:L].copy(); one[:c] = one[:c] * r + x[L:L + c] * (1 - r) ; first = x[:L]
    y = np.concatenate([first] + [one] * 6)[:int(dur * SR)]
    if dark:  # same song, slowed: softer top, small room behind it
        y = lp(y, 5200); wet = np.zeros_like(y)
        for d, g in ((.061, .34), (.113, .27), (.187, .2), (.29, .14), (.43, .09)): k = int(d * SR); wet[k:] += y[:-k][:, ::-1] * g
        y = y + lp(wet, 2600)
    return y / np.sqrt((y ** 2).mean())

def bands(x, sr):
    f = [100, 160, 250, 400, 630, 1000, 1600, 2500, 4000, 6300, 10000, 15000]; e = env_(x, sr); X = np.abs(np.fft.rfft(e)) ** 2; fr = np.fft.rfftfreq(len(e), 1 / sr)
    return np.array(f), np.array([10 * np.log10(X[(fr >= a / 1.26) & (fr < a * 1.26)].mean() + 1e-12) for a in f])
env_ = lambda x, sr: x.mean(1) if x.ndim > 1 else x
rv, rsr = sf.read(R / 'ref/sep2/htdemucs/nomus/vocals.wav'); RF, RB = bands(rv, rsr)

def voice(k, S, N):
    vo = load(R / f'assets/{k}_vo.wav').copy(); L0 = .35; g = np.ones(len(vo), np.float32)
    for x in S:
        a, b = int(max(0, x['s'] - L0) * SR), int((x['e'] - L0 + .05) * SR); e = env10(vo[a:b]); e = e[e > e.max() * .1]; g[max(0, a - 2400):b + 2400] = db(np.clip(-20 - DB(np.sqrt((e ** 2).mean())), -12, 12))
    vo *= uniform_filter1d(g, int(.08 * SR))[:, None]
    f, b = bands(vo, SR); d = (RB - b); d -= d[2:8].mean(); d = np.clip(d * .7, -5, 5); d = np.convolve(np.pad(d, 1, 'edge'), [.25, .5, .25], 'valid')
    h = firwin2(2049, [0, 60, *f, 19000, SR / 2], [0, db(d[0]) * .5, *db(d), db(d[-1]), db(d[-1])], fs=SR); vo = np.stack([fftconvolve(vo[:, c], h, 'same') for c in (0, 1)], 1)
    t = R / f'analysis/{k}_v.wav'; sf.write(t, vo, SR, subtype='FLOAT'); o = R / f'analysis/{k}_vc.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(t), '-af', 'acompressor=threshold=-25dB:ratio=4:attack=4:release=90:knee=4', '-c:a', 'pcm_f32le', str(o)], check=True)
    vo = load(o); M.cache.pop(str(o), None); v = np.zeros((N, 2), np.float32); s = int(L0 * SR); q = min(N, s + len(vo)); v[s:q] = vo[:q - s]; a = np.abs(v).max(1) > .02; v *= db(-20) / np.sqrt((v[a] ** 2).mean()); return v, np.round(d, 1)

def cues(k, w, sh, S, DUR, H, B):
    end = lambda i: S[i]['words'][-1]['e']
    if k == 'rb1':
        H('slide', w(0, 'drops'), -27); H('push', w(0, 'block') + .13, -14); H('toon', w(0, 'block') + .13, -20); H('gasp', w(0, 'block') + .5, -25)
        H('dirt', w(1, 'dirt') - .01, -14); H('push', w(1, 'stone') - .01, -13); H('crack', w(1, 'stone') + .02, -17, 0, 1.2); H('gasp', w(1, 'stone') + .4, -25)
        H('slide', sh(2)[0] + .25, -24); H('scrape', w(2, 'nobody') + .35, -24); H('slide', w(2, 'face') + .2, -26)
        t = sh(3)[0] + .3; n = 0
        while t < sh(3)[1] - .15: H('stomp', t, -21 - 2 * (n % 2), low=1800); t += .74; n += 1
        B('drag', sh(3)[0], sh(3)[1], -33, .6); H('sigh', sh(4)[0] + .9, -25); H('cloth', w(4, 'everyone', 2) + .1, -27, 0, 1); H('pop', w(5, 'head') - .05, -22)
        H('owl', sh(6)[0] + .9, -27, 2.0, 4.2); tl = w(6, 'taller') - .05; H('push', tl, -13); H('deep', tl, -15); H('slide', w(7, 'lands') + .1, -24)
        H('box', sh(8)[0] + .3, -20, .4, 1.6); H('boxopen', sh(8)[0] + 1.1, -25); H('pop', w(8, 'nova') - .1, -21); H('cloth', w(8, 'next'), -27, 0, 1)
        H('cloth', sh(10)[0] + .35, -26, 0, 1); H('crack', w(10, 'cracked') - .01, -11, 0, 2.0); H('deep', w(10, 'cracked'), -17)
        H('thunder2', w(11, 'thunder') + .02, -10, .6, 3.6, fo=1); H('off', w(12, 'went') - .25, -17); H('off', w(12, 'went') - .05, -16); H('off', w(12, 'went') + .12, -17); H('cgasp', w(12, 'went') + .5, -20); H('cloth', w(12, 'turned'), -25, 0, 1)
        H('scrape', sh(13)[0] + .35, -21); H('push', w(13, 'block') + .05, -17); H('deep', w(13, 'name') - .08, -14); H('gasp', w(14, 'my') + .1, -22)
        t0 = w(15, 'tower') - .4
        for q in range(4):
            t = t0 + .85 * q
            if t < sh(15)[1]: H('stomp', t, -11); H('dirt', t, -15, rate=.7)
        H('cscream', w(15, 'tower') + .2, -22, fo=.5); B('run', sh(15)[0], sh(15)[1], -33)
        t0 = sh(16)[0] + .1; q = 0
        while t0 + .85 * q < DUR - .8: H('stomp', t0 + .85 * q, -23 + 1.3 * q, low=2500); q += 1
        H('whoosh', DUR - .58, -17, 0, .45, rate=.8); H('push', DUR - .42, -9, fo=.1); H('deep', DUR - .42, -9, fo=.1)
    if k == 'rb2':
        H('cloth', .25, -27, 0, 1); H('pop', w(0, 'goodbye') - .06, -20); H('whoosh', w(0, 'loses') + .15, -20, 0, .45, rate=.9); H('gasp', w(0, 'their') + .2, -22)
        H('yay', sh(1)[0] + .5, -22, 0, 1.6, fo=.4); H('sigh', w(1, 'grandparents') + .35, -24); H('pop', w(2, 'see') - .06, -20); H('clap', sh(3)[0] + .22, -15); H('pop', w(3, 'theo') - .03, -22)
        H('trunk', sh(4)[0] + .35, -17); H('box', sh(4)[0] + 1.35, -21, .4, 1.6); H('door', w(4, 'away') - .1, -19, 3.2, 4.0); H('pop', w(5, 'just') - .03, -21); H('cloth', sh(5)[0] + .3, -27, 0, 1); H('pop', w(6, 'goodbye') - .05, -19)
        H('whoosh', w(7, 'i') + .02, -16, 0, .45, rate=.8); H('deep', w(7, 'i') - .02, -15); H('gasp', w(7, 'all'), -20); H('engine', sh(8)[0] + .25, -20, .5, 2.4, fo=.5); B('car', sh(8)[0] + .6, sh(8)[0] + 3.2, -30, 8.2, .3, 1.4)
        H('gasp', sh(9)[0] + .35, -24); B('run', w(9, 'grownups') - .05, w(9, 'street') + .4, -29)
        B('boots', w(10, 'red') - .3, sh(10)[1], -33, 1.0, low=2500); H('deep', w(10, 'red') - .15, -18); B('steps', sh(11)[0], sh(11)[1], -28, .65); B('boots', sh(12)[0], w(12, 'knocked') - .5, -29, 1.0)
        for q in range(3): H('knock', w(12, 'knocked') - .02 + .34 * q, -10, .31, .52)
        H('flap', w(13, 'and') + .4, -15); H('creak', w(13, 'and') + .5, -24, 1.2, 2.2); H('deep', w(13, 'see') - .03, -17); te = end(14); H('gasp', sh(14)[0] + .4, -24); H('handle', te + .45, -14); H('creak', te + 1.1, -13, .35, 2.2, at=.9); H('deep', DUR - .5, -9, fo=.1)
    if k == 'rb3':
        B('steps', .05, sh(0)[1], -33, .65); on = w(1, 'on') - .05; H('on', on, -13); H('flick', on + .1, -23, .25, 1.0); H('giggle', on + .9, -22); H('off', w(1, 'dark') + .1, -12); H('sigh', w(1, 'gone') + .1, -25)
        H('pop', w(2, 'milo') - .04, -21); B('steps', w(2, 'mine'), sh(2)[1], -31, .65); B('fire', sh(3)[0], sh(3)[1], -33, 5); H('flick', w(3, 'flickering'), -25, .25, 1.3)
        B('steps', sh(4)[0], sh(4)[1], -29, .65); B('boots', sh(4)[0], sh(4)[1], -33, 1.0); B('run', sh(5)[0], w(5, 'i') + .2, -32, fo=.5); H('sigh', w(5, 'i') + .4, -23); H('cloth', sh(6)[0] + .35, -24, 0, 1); H('cloth', w(6, 'every') + .2, -26, 0, 1)
        H('flick', w(7, 'out') - .35, -20, .25, .9); H('off', w(7, 'out') - .1, -10); H('deep', w(7, 'out') - .05, -18); H('sigh', w(8, 'goodbye') + .15, -22); B('crowd', sh(8)[0], sh(8)[1], -37, 40)
        H('cloth', w(9, 'hand') + .02, -19, 0, 1); H('gasp', w(9, 'hand') + .3, -20); H('cloth', w(9, 'it'), -26, 0, 1); B('steps', sh(11)[0], sh(11)[1], -28, .65); H('gasp', sh(12)[0] + .4, -23); H('deep', w(12, 'never') - .05, -15)
        H('match', w(13, 'lights') - .05, -16); H('match', sh(13)[0] + .1, -20); B('fire', sh(13)[0], end(14) + .4, -32, 5, fo=.4); e0 = end(14) + .35
        for q in range(3): H('blow', e0 + .05 + .5 * q, -17 + q)
        H('off', e0 + 1.5, -12); H('deep', e0 + 1.52, -14)
    if k == 'mc1':
        H('whoosh', .12, -20, 0, .45); H('dirt', w(0, 'in') + .05, -20); H('mclick', w(1, 'deleted') + .15, -17); H('pop', w(1, 'deleted') + .3, -22); H('mclick', w(1, 'made') + .05, -17); H('place', w(1, 'the'), -13)
        H('mclick', w(2, 'said') - .1, -22); H('pop', w(2, 'two') - .08, -17); H('pop', w(2, 'kai', 2) - .05, -19); B('keys', w(3, 'who') - .25, w(3, 'who') + .95, -27, .65); H('pop', w(4, 'you') - .06, -15); H('deep', w(4, 'you'), -15); H('gasp', w(4, 'you') + .35, -23)
        H('mclick', w(5, 'my') - .4, -17); H('place', w(5, 'already') + .05, -17); H('door', w(6, 'same') + .1, -21, .5, 1.6); H('slide', w(6, 'same', 2), -23); H('fire', w(6, 'same', 3) + .1, -27, 5, 6.4); B('boots', sh(7)[0], w(7, 'was'), -32, 1.0); H('page', sh(8)[0] + .12, -15)
        for n in range(6):
            t = sh(8)[0] + .22 + n / 3.2
            if t < w(8, 'day') - .15: H('page', t, -20)
        H('page', w(8, 'day') - .05, -15); H('flip', sh(9)[0] + .5, -21, 1.4, 2.4); H('place', w(9, 'years') + .12, -15); a = w(10, 'footsteps') - .1; n = 0
        while a + .42 * n < sh(10)[1] - .05: H('stomp', a + .42 * n + .03, -15 - 2 * (n % 2), low=1600); H('place', a + .42 * n + .04, -22); n += 1
        H('deep', w(11, 'the') - .05, -15); H('gasp', w(11, 'the') + .4, -23); H('whoosh', w(12, 'right') + .35, -17, 0, .45, rate=.8); H('place', end(12), -11); H('deep', end(12), -13); B('steps2', w(13, 'and') - .1, sh(13)[1], -29); H('scrape', sh(13)[0] + .6, -24)
        H('pop', w(14, 'kai'), -17); H('mclick', w(14, "don't"), -20); te = end(14) + .55; H('pop', te, -13); H('whoosh', te - .02, -17, 0, .4); H('deep', te + .02, -11)
    if k == 'mc2':
        B('steps2', .05, sh(0)[1], -30); H('whine', w(0, 'listened'), -25, 0, 1.2); H('bark', w(1, 'biscuit') - .06, -14); B('breath', w(1, 'his'), w(1, 'for'), -32, 0); B('steps2', w(1, 'for'), sh(1)[1], -29, 1); H('bark', w(1, 'never') - .1, -20); H('dirt', w(2, 'sat') + .15, -19)
        H('pop', w(4, 'two') - .08, -16); H('deep', w(4, 'two') - .06, -18); B('breath', w(5, 'but') - .2, sh(5)[1] + .1, -24, 0, .2, .12); H('gasp', w(5, 'panting') + .45, -24); s0, s1 = sh(6)
        for n in range(4): H('dirt', s0 + n * (s1 - s0) / 4 + .06, -20 + n)
        H('owl', s0 + .7, -26, 2.0, 4.2); H('cloth', w(7, 'stood'), -22, 0, 1); B('steps2', w(7, 'walked') - .1, sh(7)[1], -27); B('steps2', sh(8)[0], w(8, 'and') - .1, -27, 2); H('slide', w(8, 'and') + .02, -20); H('deep', w(8, 'and') - .05, -17); H('cloth', w(9, 'biscuits' if any(x['w'].lower().startswith("biscuit") and "'" not in x['w'] for x in S[9]['words']) else "biscuit's"), -22, 0, 1)
        H('whoosh', sh(10)[0] + .5, -15, 0, .45); H('gasp', sh(10)[0] + .85, -19); H('creak', w(11, 'slowly'), -21, 1.2, 2.6); H('crack', w(11, 'the') - .12, -20, 0, .5); H('growl', end(11) + .2, -19, 1.6, 2.6, rate=.9); H('whine', w(12, 'dog') + .5, -23, 0, 1.3); H('growl', sh(13)[0] + .5, -20, .2, 1.8); H('beast', w(13, 'coming') + .2, -15, .9, 2.6, rate=.8)
        for n in range(3): H('stomp', w(13, 'what') + .15 + n * .62, -17, low=1200)
        H('whine', sh(14)[0] + .7, -25, 0, 1.2); te = end(14) + .75; H('deep', te, -11); H('growl', te + .25, -14, 1.2, 2.6, rate=.75)

def mk(k):
    TL = json.load(open(R / f'analysis/tl_{k}.json')); S = TL['sentences']; DUR = TL['dur']; N = int(DUR * SR); H, B, w, sh, out, log = M.tools(S, DUR, N); cues(k, w, sh, S, DUR, H, B)
    v, eq = voice(k, S, N); dark = k[0] == 'm'; m = music(DUR, .82 if dark else 1.2, dark)
    sfx = sosfiltfilt(butter(2, 45 / (SR / 2), btype='high', output='sos'), out, axis=0).astype(np.float32)
    # same metric as the reference: median of 1 s windows, voice RMS minus music RMS = 3 dB (4 for the slowed one)
    W = [DB(np.sqrt((v[i:i + SR] ** 2).mean())) for i in range(0, N - SR, SR // 2)]; m = m * db(np.median(W) - (4.0 if dark else 3.2)); f = int(.3 * SR); m[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
    ve = uniform_filter1d((np.abs(v).max(1) > .02).astype(np.float32), int(.1 * SR)); sfx *= (1 - .25 * np.clip(ve * 2, 0, 1))[:, None]; mix_ = v + m[:N] + sfx; t = int(.02 * SR); mix_[-t:] *= np.linspace(1, 0, t)[:, None]
    pre = R / f'analysis/{k}_pre2.wav'; mix = R / f'assets/{k}_mix2.wav'; sf.write(pre, mix_, SR, subtype='FLOAT'); G = -11 - M.meas(pre)[0]
    for _ in range(5):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(pre), '-af', f'volume={G:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=2:release=60:level=false,aresample=48000', '-c:a', 'pcm_s24le', str(mix)], check=True); I, P = M.meas(mix)
        if abs(I + 11) < .2: break
        G += -11 - I
    fin = R / f'renders/{k}_m.mp4'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(R / f'renders/{k}_v.mp4'), '-i', str(mix), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac_mf', '-b:a', '320k', '-shortest', '-movflags', '+faststart', str(fin)], check=True)
    a = np.abs(v).max(1) > .02; r = lambda x: DB(np.sqrt((x[a] ** 2).mean())); print(k, 'final LUFS/TP', M.meas(fin), '| voice-music %.1f voice-sfx %.1f' % (r(v) - r(m[:N]), r(v) - r(sfx)), '| cues', len(log), '| voice EQ', eq.tolist(), flush=True)
if __name__ == '__main__':
    for k in sys.argv[1:] or ['rb1', 'rb2', 'rb3', 'mc1', 'mc2']: mk(k)
