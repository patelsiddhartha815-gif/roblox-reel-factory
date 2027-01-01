# Engines and kits

Use the engine the project was built in. Port only when the owner asks.

| Engine | Where | Use for |
|---|---|---|
| HyperFrames (HTML + GSAP) | installed skills `hyperframes`, `hyperframes-cli`, `hyperframes-registry`; Herk copies in `{ROOT}\skills-vendor\herk-edit-kit\skills\` | new motion pieces, captions, overlays, talking-head edits |
| Remotion + shot cards | `{ROOT}\skills-vendor\video-shotcraft\` (`references/shots/*.md` = 124 cards; `demos/**/*.tsx` = tuned implementations; `assets/lib/` = PageCam, ClipCard, FlashCut, Caption…; `template/` = full promo) | product promos, single signature moves (crash zoom, slam entrance, card flips…) |
| After Effects | MCP `after-effects` (live AE) + `{ROOT}\skills-vendor\hyperframes-to-after-effects` (HyperFrames → editable .aep, `node scripts/hf2ae.mjs doctor/export/build/verify`) | when the owner wants to keep editing in AE |
| CutCraft engines (Python, OpenCV) | `{ROOT}\skills-vendor\cutcraft\` (see [cutcraft.md](cutcraft.md)) | measuring a reference (`refdna.py`), song-section ID, effect maths (`beat_fx.py`), auto-reframe 16:9→9:16 ideas (`seamless_engine.py`), HyperFrames animation templates (`skills\`) |

## Talking-head and long-form tools (Herk)
- `cut-silences` → `cut-mistakes` (in that order; use the retimed transcript; never mix timestamps).
- `short-form-edit` (plan schema + validators), `video-storytelling`, `hyperframes-video-beats`, `make-a-video`,
  `motion-showreel` (scripts: `music-grid.mjs`, `splice-music.mjs`, `beatgrid.mjs`, `analyze-reference.mjs`,
  `mix.mjs`). `kie.mjs` = paid generation: ask first.
- Transcription: local faster-whisper (`small`/`small.en`, CPU int8). Pass audio as a numpy array (`soundfile`),
  because the installed `av` breaks `faster_whisper.decode_audio`. Put `sys.stdout.reconfigure(encoding="utf-8")`
  first, because `python -I` ignores PYTHONIOENCODING.

## Shot cards: how to use one
1. Find the card: `gallery/api/library.json` (name + style key) or browse
   https://vincentwei1021.github.io/video-shotcraft/library.html.
2. Read the card's full text AND the exact demo TSX from its "reference implementation". Parameters marked as
   known pitfalls must not be lowered.
3. Adapt it to the engine. In three.js/HyperFrames, port the easing and timing ratios, not the React code.
