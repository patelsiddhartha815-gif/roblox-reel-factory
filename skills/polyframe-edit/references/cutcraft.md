# CutCraft (adapted 15 Dec 2026)

Source: github.com/echo-ilovech3ss/cutcraft v0.2.1 (the owner's Discord, 11 Dec). It's a Rust web app ("agentic Premiere
editor") with ~40 skills. We did NOT install the app: it needs Rust + Bun + a local LLM, and its built-in clip source
is MovieBox (a pirated movie/series stream client), which has no place in client work. We took the parts that run
on their own.

Vendored copy: `{ROOT}\skills-vendor\cutcraft\` (Python engines in `backend\scripts\`, `skills\`, `styles\`,
`docs\`, `kit\`, the Rust Premiere/AE exporters for reference, `UPSTREAM_COMMIT.txt`). Reviewed 15 Dec: the Python
engines only call ffmpeg/ffprobe, no network. Deps (numpy, scipy, opencv, Pillow, soundfile, jsonschema) are
already installed. Optional: `pip install rapidocr-onnxruntime` for reading burned-in text.

## 1. Read a reference edit: `scripts/refdna.py` (tested)

When the owner sends a reference ("isko jaisa bana", a reel link, a style to match):
```
yt-dlp -f "bv*+ba/b" -o analysis/ref.mp4 URL
ffmpeg -i analysis/ref.mp4 -vn -ac 1 -ar 44100 analysis/ref.wav
python <skill>/scripts/beatgrid.py analysis/ref.wav --out analysis/ref_grid.json        # reel clock
python <skill>/scripts/refdna.py analysis/ref.mp4 --out-dir analysis/ref --grid analysis/ref_grid.json
```
It writes `dna.json` (Edit DNA v1, schema `docs/edit-dna.schema.json`), `grade.cube` and `ref_summary.txt`:
- **Rhythm:** cuts/s, median shot, every shot with its transition (cut / dissolve + frames), zoom/s and drift.
  Shots of 1–2 frames are flash or impact frames, not shots.
- **Effects, fitted with numbers:** `zoom_punch` (scale, decay), `shake` (amp as a fraction of width, hz, decay,
  rot_deg), `flash` (white/black, dur, alpha), `rgb_split`, `impact_frame`, `flicker`, `letterbox`, `blur_in`.
  `decay` = seconds to settle to 10 %. Use these numbers directly in our engine (three.js / HyperFrames / AE).
- **Beat offsets** per cut and effect against the grid. Only hard cuts count (a dissolve is timed from its first
  frame).
- **Grade:** params + `grade.cube` (33-pt LUT for ffmpeg `lut3d`, Premiere, Resolve). Confidence is usually "low"
  on graphic or dark reels: use it as a direction, then grade by eye. the owner's rules still win (neutral, never reddish).
- **Text and branding** (with `--ocr`): timed text boxes, font class, animation, and the creator's watermark/handle.
  Copy the style, never the words or the mark.

Speed: ~110 s for an 18 s 1080x1920 60 fps reel (`--width 240` is faster, less precise).

- Smooth keyframed zooms and pans come out as `unmatched camera_zoom / camera_motion`, not as events: read the
  shot's `zoom/s` instead.
- The beat offsets are only as good as the grid. On the IG mix (music + SFX), beatgrid.py picked 56 BPM, then
  84 BPM with `--bpm-hint 166.7`, while the song is 166.7 BPM; the phase also differed from the project's
  beats.json by ~0.1 s. If most cuts are off by the same sign, fix the grid (grid the clean song section that
  audio-id finds, or use `--bpm-hint`), don't conclude the editor was off-beat.
- Shake rot/amp often hit the upstream clamp (8°, 0.12) on hard hits: "clamped" in `analysis` lists them.

## 2. Find the reference's song section and speed: `audio_id_cli.py` (tested)

```
python -I {ROOT}\skills-vendor\cutcraft\backend\scripts\audio_id_cli.py match --reference analysis/ref.mp4 ^
  --track music/full_song.wav [--library assets/sfx/library.json --clips analysis/ref_sfx] --out analysis/audio_match.json
python -I {ROOT}\skills-vendor\cutcraft\backend\scripts\audio_id_cli.py index --dir assets/sfx --out assets/sfx/library.json
```
- Gives `offset_sec` (where in the full song the reel starts), `rate` (speed-up), `section_start/end`, and a match
  score with a margin against every other section. Test: a 1.04x-sped section from 63.4 s of aari.wav came back as
  offset 63.43 s, rate 1.036 (z 6.3). At 1.0x: offset 63.40 s.
- **Needs the full song.** Giving it the already-cut section returns `matched: false` (z 0, nothing to compare).
- SFX in the reel (after removing the aligned music): at 1.0x it found an impact at 5.04 s (true 5.0) and matched
  the right library file (0.99); a whoosh came back as `soft_hit` at its peak. On a sped-up reel it missed both
  and listed false hits. Treat the SFX list as hints; check by ear and with a spectrogram.
- Our rules still apply: the song comes from the owner (hard rule 1), real SFX only. This tool tells us WHICH section and
  speed the reference used once the owner has said "same song".

## 3. Rules from CutCraft's director bible worth keeping (`skills\_director.md`)

These agree with ours and are now part of the playbook:
- First second shows the hook (a face, a motion or a line), never a logo or a black frame.
- Motivate every effect with a sound: a shake without a bass hit looks like a mistake.
- Build toward the drop with less, then spend everything on it. A held face after a hard section lands harder than
  another effect.
- Shots: 1, 2, 4 or 8 beats. Hook 0–1 cuts, build every 2–4 beats, main section every beat, half-beat doubles only
  on fills. No shot under 0.30 s unless it's a flash/impact frame. Never the same shot twice in a row.
- Effect vocabulary and timing: shake on bar downbeats and the drop (decays < 0.3 s, light on snares); zoom punch
  on cuts (exponential decay, bigger on the drop); white flash ~0.12 s on the drop, weaker on downbeats, black flash
  on build downbeats; impact frame (2 frames threshold B/W, then inverse) on the drop only; RGB split short on cuts;
  flicker in the last bar before the drop; glow / film burn for emotional moments and the outro; velocity ramp slow
  on the hit, fast between, the hit lands on the beat; a ramp must follow the motion in the shot.
- Text: 1–3 words per pop, ≤ 2 text layers on screen, ≤ 2 colours, name titles on the drop or the outro.
- Perception: label every shot layer by layer (background/compositing, grade, camera, typography, overlays,
  transitions + SFX anchor). "Fast-paced edit with zoom" is not a breakdown.

Where CutCraft disagrees with the owner, **the owner wins**:
| CutCraft says | Our rule |
|---|---|
| default to the reference's own music and SFX | music only from the owner; confirm the song first |
| synthesize SFX when the library has no match | real recordings only |
| letterbox slam on drops | no black bars |

## 4. Other parts (not tested, use on demand)

- `backend\scripts\beat_fx.py` + `motion_fx.py` + `grade_ops.py`: numpy/OpenCV implementations of the effects above
  (shake with motion blur, zoom punch, flash, RGB split, impact frame, flicker, glow, film burn, section grades).
  Read the maths here when porting an effect to our engine; the effect models are in `docs\edit-dna.md`.
- `backend\scripts\seamless_engine.py` (`spec.json out.mp4`): their whole 9:16 renderer: face-aware auto-reframe
  16:9 → 9:16 (Haar/saliency), letterbox removal, per-clip exposure match, DIS optical-flow 60 fps, velocity-matched
  transitions. Useful ideas for footage-only speed edits. It needs a TimelineIR spec; read the header first.
- `render_qa.py` and `hero_gate.py` need ONNX face/YOLOX models that aren't in the repo (`MODELS_DIR`). Skip them;
  our verify step already covers this.
- `styles\*.dna.json`: 14 style presets (velocity, smooth, cinematic, hype, aesthetic, anime, horror, meme, story,
  dark_psych, edit_*). Each lists the transitions, effects and planner numbers: a quick starting point when the owner
  names a style.
- `docs\viral-edit-dna.md`, `docs\edit-channel-dna.md`: HOOK → BUILD → DROP → MAIN → OUTRO grammar for character
  edits (anime/film edit channels), with per-beat effect timelines.
- `skills\` animation suite (HyperFrames-based templates with `build.py` + `template.html`): kurzgesagt, dan-koe,
  map-route, graph, ranking-list, split-screen, scene-switch, shape-shift, picture-stack, behind-the-person,
  breakdown, visual-notes, minimalistic-graphics, low-poly, minecraft, orbit-reel, storytelling, trial-reels,
  stick-figure, pro-video-edit, explainer. Shared kit in `kit\` (`reel.py words/frame/sheet`, safe-zone sheet).
  Setup is `kit\setup.ps1` (npm + venv): run it only when a job needs one of these. `kit\transcribe.py`,
  `kit\cutout.py`, `stick-figure` TTS and `zackd-director` call paid APIs when keys are set: ask the owner first.
- `backend\src\exporters\fcp7_xml.rs` (Rust): how they write Premiere XML (ticks = 254,016,000,000/s). Port it to
  Python if the owner wants a Premiere timeline instead of a render.
