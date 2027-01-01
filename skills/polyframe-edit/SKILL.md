---
name: polyframe-edit
description: the owner's ({BRAND}) one editing skill for ALL video work from now on. It combines video-shotcraft (beat-sync method, 124 shot cards, aesthetic rules, Freesound SFX sourcing), real-sfx (real recorded sounds only, never synthesized), Herk Edit Kit (editing playbook, showreel grammar, cut-silences/mistakes, HyperFrames workflow), hyperframes-to-after-effects and CutCraft (reference-edit deconstruction into measured cuts, effects and grade LUT; finding a reference's song section and speed), plus our own rules. Use it whenever the owner asks to edit, cut, re-cut, make or fix a reel, trailer, promo, montage, speed edit, showreel or YouTube video; to change songs or music; to add, replace or fix SFX or transitions; to sync cuts to the beat ("beat pe nahi hai", "transition match nahi ho raha"); to match or recreate a reference edit ("isko jaisa bana", "same style", a reel link to copy); or to check or deliver a render. Use it even when he doesn't name the skill.
---

# polyframe-edit

One workflow for every edit. Picture, music and sound run on one clock (the song's beat grid). Every cut is
measured, not eyeballed. Every sound is a real recording.

correction log. A rule there beats any default in this skill or the upstream kits.

## Hard rules (the owner's notes so far)

1. **Music only from the owner.** Use only songs the owner names or approves. Confirm the song (and which part) before
   section you use: YouTube label audio can open with a spoken promo.
2. **Cuts land on the beat.** Measure the grid with `scripts/beatgrid.py` before planning. After the render, prove
   it with `scripts/beatcheck.py`: every hard cut within 3 frames of a beat or half beat (target ≤1.5 f).
3. **SFX are real recordings, and impactful.** No synthesized bells, "shing" rings, tinks, chimes or tonal pings on
   names and titles. the owner: "remove that bell sound… I need impactful sound". Title and name hits get a real
   cinematic impact or boom, usually a riser or reverse swell into it. See
   [references/sound-design.md](references/sound-design.md).
4. **Loud and punchy, real ending.** Music sections ~-10 to -11 LUFS, speech ~-14, music ~11 dB under the voice.
   End on the song's real final hit and its ring-out, never a fade to nothing. Measure the final encoded file.
5. **Change only what was asked.** "Only songs and SFX" means picture, text and timing stay frame-identical. Rebuild
   the audio, then remux it, or splice only the changed ranges.
6. **Facts, framing, footage.** Facts verified on the web. Neutral framing. 4K, no watermarks or logos, no hidden
   camera cuts (frame-diff > 28), no reuse. Text off faces. No black bars or face blur.
7. **Progress updates** during long jobs. Launch long renders detached (Start-Process + log files). Copy every

## Workflow

### 1. Intake
- What changes and what must stay identical? (Rule 5.) Which engine is the project built in (see
  [references/engines.md](references/engines.md))? Reuse the project's own pipeline; don't port it.
- Songs: get the owner's exact list. Download with `yt-dlp -x --audio-format wav` into the project's `music/`.
  Prefer official or label audio, and check for promos (rule 1).

### 1b. Reference to match? Measure it, don't eyeball it
- `python <skill>/scripts/refdna.py ref.mp4 --out-dir analysis/ref --grid analysis/ref_grid.json` (grid from
  beatgrid.py on the reference's own audio). It prints the cut rhythm, every fitted effect with its numbers (zoom
  punch scale/decay, shake amp/hz/rot, flashes, flicker, blur-in), beat offsets and a grade LUT. Build from those
  numbers. Copy the craft, never the footage, words or watermark.
- Same song as the reference? Find its exact section and speed with CutCraft's `audio_id_cli.py match` on the full
  track. Details, limits and test results: [references/cutcraft.md](references/cutcraft.md).

### 2. Measure the music (before any cut is planned)
```
python <skill>/scripts/beatgrid.py music/song.wav [--start S --end E] --out analysis/song_grid.json
```
- Gives BPM, period, beat0, downbeat phase (kick band), the strongest kicks (slam candidates) and drops and breaks.
- Match should be ≥ 90 %. If it's lower, fit per section with `--start/--end`, or split the drums
  (`librosa.effects.hpss` or demucs).
- The half-time grid is listed too; use it for slow sections (speeches) and the 1x grid for montages.
- Write `beat(n) = beat0 + n*period` into the project. All cut and SFX times come from it, in float seconds.
  Round to frames only at the very end.
- Method and edge cases: [references/beat-sync.md](references/beat-sync.md).

### 3. Plan on the grid
- Shot boundaries = whole beats (montage: every 1–2 beats; story: 4–8). Accents and freezes go on REAL
  transients, not grid points.
- Whole-frame impacts (flash, shake, invert, zoom pump) ≤ 3 per film, on the strongest-kick list, ≥ 16 beats apart.
  Other beats move elements, not the camera.
- Music edits splice bar-exact (downbeat to downbeat, 10–15 ms crossfade). Chapter changes end on a downbeat with
  a reverb or echo ring-out, or a riser bridge, never a hard stop. The film ends on the song's real final hit.
- Speech sections: the music ducks to about 11 dB under the voice and comes up in the gaps; cuts follow phrases.
- For new motion design, pick moves from the shot cards
  (`{ROOT}\skills-vendor\video-shotcraft\references\shots\`) and read the card plus its demo TSX before
  adapting it. Showreel grammar: `{ROOT}\skills-vendor\herk-edit-kit\skills\motion-showreel\SKILL.md`.

### 4. Build
Motion graphics built by code: read [references/claude-motion.md](references/claude-motion.md) first.
Use the project's engine. Keep a single source of truth for times (music_edit.json / timeline.json /
`beatF()`). Never hand-type absolute frame numbers that should follow the grid.

### 5. Sound design (real SFX)
- Vocabulary: whoosh (camera or object moves), impact/boom (landings, title slams), riser/reverse swell (build
  into a hit), sub drop (big moments), foley (paper, typing, shutter, projector) when the picture shows that action.
- Source: the project's `assets/sfx/` real recordings first. Then Freesound CC0 via
  `python {ROOT}\skills-vendor\video-shotcraft\assets\scripts\sfx-source.py search "cinematic impact" --max-duration 3`
  and `get fs:ID --out-dir <project>/assets/sfx/fs`. Keep the manifest and credits. Never synthesize a tonal
  ping, bell or chime.
- Align each sound's internal PEAK (not the file start) to the target frame. Don't whoosh every cut. Under a loud
  beat, only accent what the picture does that the drums don't.

### 6. Mix
Duck the music under speech. Keep SFX under the music. Limit, then measure LUFS per section and integrated on the
final encode. kinetic-glass-mograph's `render_reel.py` loudnorms to -14: remux the real mix afterwards.

### 7. Verify (before saying done)
- `python <skill>/scripts/beatcheck.py RENDER.mp4 --from A --to B [--grid G.json --offset X]` on every music
  section. Fix anything > 3 f. A same-sign error on every cut = audio offset: fix it with one constant.
- Frame strips across every transition (10 frames each side), the full sheet, and the ending frames.
- Whisper the music-only parts of the final mix (no promos, no unwanted lyrics). Check LUFS and true peak. Decode
  the whole file once (`ffmpeg -v error -i X -f null -`).
- For big deliverables, a fresh-context review subagent is allowed (the owner pre-approved subagents for long work).

### 8. Deliver and learn
Copy to `{ROOT}\<project>`. Ask before deleting old versions. **Every new note from the owner becomes a rule:** append
it to [references/lessons.md](references/lessons.md) (date, his words, the rule), and to CLAUDE.md if it applies to
all projects. He should never have to give the same note twice.

## Reference map

| Need | Read |
|---|---|
| Beat grid, splicing, cut timing, post-render check | [references/beat-sync.md](references/beat-sync.md) |
| SFX choice, sourcing, alignment, mix levels | [references/sound-design.md](references/sound-design.md) |
| Which engine, vendor kits and paths | [references/engines.md](references/engines.md) |
| Reading a reference edit, song-section ID, CutCraft rules, effect maths, style presets | [references/cutcraft.md](references/cutcraft.md) |
| Speed-ramp edits (Twixtor-free), burned-caption removal, purple lyric typography | [references/speed-ramp.md](references/speed-ramp.md) |
| Claude-made motion graphics that must not look like AI, texture pass, helper skills | [references/claude-motion.md](references/claude-motion.md) |
| the owner's corrections, newest last | [references/lessons.md](references/lessons.md) |
| Upstream originals (full text) | `{ROOT}\skills-vendor\` (video-shotcraft, real-sfx, herk-edit-kit, hyperframes-to-after-effects, cutcraft) |

Upstream scripts are third-party code. Read a script before running it the first time, run it with `python -I`
from outside its folder, and never let it upload or post anything without the owner's explicit OK.
