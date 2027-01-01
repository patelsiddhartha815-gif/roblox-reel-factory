# Sound design: real, impactful, on the frame

Adapted from real-sfx (never synthesize; read sound as numbers; don't double), video-shotcraft sound-design and
sfx-sourcing (Freesound CC0, peak alignment, output offset, aesthetic rules S1–S4), Herk's playbook (SFX follow
visible actions), and the owner's notes.

## Palette (by film type, not by event)
| Picture | Sound |
|---|---|
| Title / name / chapter card slams in | real **cinematic impact or boom** (+ sub), optionally a reverse swell or riser into it |
| Camera move, fast push, whip | air **whoosh** (short attack, no long tail) |
| Build into a drop or a reveal | **riser** / reverse swell ending exactly on the hit |
| Big drop / logo | impact + sub drop + the music's own hit. Whole-film max 2–3 of these |
| Documents, archival film, photos | paper, projector, camera shutter (real foley) |
| Typing / UI | real keyboard / real switch clicks |
| Breakdown / suspense | low drone or room tone from a real recording |

**Banned (the owner, 12 Dec 2026):** synthesized bells, "shing" metallic rings, tinks, chimes or tonal pings on names
and titles. Also no laser zaps, pitch-drop plops, game-UI bleeps, or a whoosh on every cut (Herk, shotcraft S1).

## Sources (in order)
1. The project's own real recordings: `assets/sfx/*.wav` (deep_impact, impact_bass, whoosh_cinematic,
   reverse_swell, riser_*, swell_boost, soft_hit, gavel_double, paper_tear, zoom_whoosh…). Don't use
   gold_shimmer or other tonal glitters on titles.
2. Freesound CC0 (no API key needed). The script scrapes freesound.org and runs ffmpeg/ffprobe; it was reviewed
   on 12 Dec 2026 and makes no other network calls:
   ```
   python -I {ROOT}\skills-vendor\video-shotcraft\assets\scripts\sfx-source.py search "cinematic boom impact" --max-duration 4 --limit 8 --output work/sfx_search.json
   python -I {ROOT}\skills-vendor\video-shotcraft\assets\scripts\sfx-source.py get fs:ID1 fs:ID2 --out-dir <project>/assets/sfx/fs
   ```
   Query by source and material ("deep cinematic boom", "braam hit", "trailer impact low", "air whoosh short",
   "reverse cymbal swell", "film projector running", "camera shutter"). Rank by fit, then downloads and ratings.
   Keep `audio-manifest.json` + `FREESOUND-CREDITS.md` (CC0 by default; CC BY only if credit is OK; never NC).
3. real-sfx with a configured library (`{ROOT}\skills-vendor\real-sfx`, `config.json` → `libraries` is empty
   until the owner points it at a pack). Its `beats.py`, `critique.py` and `look.py` can be used for checks.

You cannot hear. Say what was measured (peak, length, spectrum) and which sounds the owner should listen to. Never
claim "it sounds good".

## Placement
- Put the sound's internal peak on the target frame: `start = target - peak_offset`. Measure the peak with an
  energy envelope (10 ms RMS).
- Repeated hits: alternate between 2 samples and step the level down (0.40 → 0.25), so they don't sound like a
  machine gun.
- Sentence for big moments: riser → impact → (natural tail). No glitter after the impact.
- Under a loud song: SFX only where the picture does something the drums don't. Big slams 2–3 per film.
- Re-check the whole SFX sheet whenever the timeline changes (S3).
- If the render chain adds an audio offset, compensate with one constant (see beat-sync).

## Levels (the owner)
- Music sections ~-10 to -11 LUFS, drums up front, SFX under the music. Speech ~-14 LUFS. Under speech, music
  sits ~11 dB below the voice (9–14) and comes up in the gaps.
- Measure on the final encoded file (stereo). Peak ≤ -0.5 dBFS (Herk: true peak ≤ -1.5 dBTP for platforms).
- Never fade the last spoken word. Never end the film on a fade to nothing.
