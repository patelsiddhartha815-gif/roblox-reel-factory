# Speed-ramp edits (Twixtor-free) + burned-caption removal + lyric typography

Learned 17 Dec 2026 building the CKay *love nwantiti* walking reel (ref IG reel
`DfBb5khvU54` by @qv_ghost14; tutorial `SWMSPwf0Th0` by "Editing Edition"/Shobit).
Tools live in `{ROOT}\speedramp-dfbb5\skill\`.

## What a speed ramp is (from the tutorial)
A time-varying playback speed driven by a **velocity graph**: camera pushes in
FAST, glides SLOW, whips FAST again — accents landing on the beat. The tutorial
does it in AE with **Twixtor Pro** (paid): Speed keyframes 100→400, values
500/35 alternating, minus for reverse, then the Speed-% graph is hand-shaped so
"slow is very smooth, fast is very fast". Then: pre-compose → **stabilise**
(Tracker ▸ Stabilise Motion on a high-contrast point, face/eye) → **Motion Tile**
(200/200, mirror edges) to fill the black push-in edges → **shake transitions**
between cuts → **RSMB Pro** motion blur.

## Twixtor replacement — `speedramp.py`
Twixtor is just frame interpolation + time-remap. Free equivalent:
- slow sections (speed<100%): frame-interpolate so they stay smooth
  - **Practical-RIFE** (GitHub `hzwer/Practical-RIFE`) via `--rife <dir>` — best quality, needs CUDA torch
  - else **ffmpeg `minterpolate=mi_mode=mci:mc_mode=aobmc:vsbmc=1`** (CPU, motion-compensated, no model) — the default
- fast sections (speed>100%): drop frames; optional directional `--mblur`
- `--deshake` 2-pass to replace the Tracker stabilise step
- ramp = `(t_out:speed%)` keyframes, e.g. `0:250, 0.4:40, 1.2:40, 1.6:300, 2.0:100`
  (that list IS the velocity graph). Audio is NOT retimed — score the finished ramp.
```
python skill/speedramp.py in.mp4 out.mp4 --fps 60 \
   --ramp "0:260,0.5:38,1.3:38,1.7:300,2.2:100" --mblur --deshake
```
Note: don't re-ramp footage that is **already** speed-ramped (like a finished
reel) — interpolating interpolated frames smears. For an already-ramped clip,
keep its timing and add energy with grade + beat zoom-punches + motion blur
instead (see compose.py in the project).

## Remove a burned-in caption / watermark — `textremove.py`
Screen-fixed overlays sit at the same pixels every frame → one static mask +
per-frame **LaMa** inpaint (`simple-lama-inpainting`, install `--no-deps` on
py3.14; pillow won't build otherwise). Mask keeps dark foreground (a leg crossing
the caption) and removes white text + coloured emoji over the background.
```
python skill/textremove.py in.mp4 out.mp4 --box 30 1308 800 1410 --box 300 1392 505 1505
```
LaMa reconstructs real grass texture (not the blurry smear `cv2.inpaint` gives —
the owner rejects blurry). ~6.5 s/frame on CPU for a 270px strip; run detached.
If the overlay sits over complex moving content, escalate to ProPainter (flow-based,
temporally stable) — needs GPU.

## Purple-glow lyric typography — `lyrics.py` pattern
Montserrat 900 ALL CAPS, white fill + thin dark stroke + **purple neon glow**
(#b04bff, 3 glow radii + brighter inner #cd82ff), words pop 1.28→1 `back.out`
~0.11 s, keyword word pops ×1.06 bigger. One line-segment on screen at a time,
lower-third (cover the removed caption, stay in safe zone y≤1360). Text = official
lyrics from lrclib.net (exact version); word times = wav2vec2 forced alignment on the

## Grade + accents that sell a ramp without retiming (`compose.py`)
- cinematic grade: S-curve contrast, +12% sat, subtle teal-shadows / warm-highlights
  (never reddish — the owner's rule), radial vignette, unsharp.
- per-frame **motion blur** scaled by measured optical-flow translation (fast
  walk frames blur, standing frames stay sharp) — the speed-ramp "whip" look.
- **zoom punches** on vocal/kick onsets (scale 1.0→1.05→1.0, duration-preserving
  so audio stays synced) + slow continuous push-in; ≤3 whole-frame impacts
  (zoom+shake+white-flash) on the strongest hits, ≥16 beats apart.
- audio: the reel's own mix → 2-pass loudnorm to ~-10.5 LUFS, alimiter with
  headroom, verify TRUE PEAK on the final mp4 (mux with `aac_mf`, native aac
  overshoots TP on loud mixes).
