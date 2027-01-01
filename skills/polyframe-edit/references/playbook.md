# Editing playbook (condensed)

rule with a user quote), and the owner's practice. Full originals are in `{ROOT}\skills-vendor\`.

## Pacing (R)
- R1: key info holds ≥ 1 s once it lands. Brand or logo lockups hold ≥ 1 s. Batch animations end with 0.5 s still.
- R2: speed comes from acceleration, not constant speed. Group motion uses a physical metaphor (dealing cards) and
  gets faster.
- R3: when unsure, go one notch slower. The opening hero move gets ≥ 3 s. Every client note in shotcraft's history
  said "slower/hold", never "too slow". (Reels: the owner prefers fast speed-edit energy, but text must be readable.)
- R4: beat sync governs timing, not amplitude. Whole-frame impacts ≤ 3 per film.
- Reels (Herk measured): shots 1.1–1.4 s, none over ~2.8 s; first cut at 0.6–1.0 s; every list item gets its own
  shot.

## Picture (Q)
- Every shot moves (slow push at least); no frozen frames except a deliberate end freeze.
- One move is the hero once per film; don't repeat the same trick or tagline.
- Glints and sweeps are rare (once, on the hero) and clipped to the element's radius.
- Text that must be read: ≥ 56 px effective height at 1080p (Reels labels ≥ 58 px). Check a frame shrunk to 480 px.
- No handheld shake on clean product or UI shots. Every tilt needs a reason.
- Captions never over the mouth, chin or face. Never white on a light background: measure the pixels behind.
- Transitions: transform the object into the next one where possible (showreel grammar). Hard cuts land on beats.

## Sound (S)
See sound-design.md. S1: choose by film type, no game-UI timbres. S2: an SFX sheet with frame and comment per cue.
S3: re-pin the SFX after every timeline change. S4: foley that matches the action, trimmed to its length.

## Copy and facts (C)
- Never invent numbers, dates, names or results. Verify on the web and cite them in the project notes.
- Keep the client's wording exact (the motion text is asserted in code).

## Process (P)
- Herk loop: every note from the owner gets fixed AND written into lessons.md as a rule.
- Change only what was asked. Keep the previous version's scripts (`*_v3.py`) before editing.
- Preview stills before full renders. Render long jobs detached. Patch-render only the changed ranges, joined on
  keyframes (concat demuxer with stream copy works when the x264 params match). Re-encode if they differ.
- Verify on real frames: strips at every cut, the ending, whisper, LUFS, decode, beatcheck. Automated "AI watch"
  complaints must be confirmed on real frames before acting.

## Pacing and effects from CutCraft (E)
Full list and where CutCraft disagrees with the owner: [cutcraft.md](cutcraft.md) section 3. In short: the hook shows in
the first second; every effect is motivated by a sound; less before the drop, everything on it; shots of 1/2/4/8
beats, none under 0.30 s except flash frames, never the same shot twice in a row; shake on downbeats and the drop
(< 0.3 s decay), impact frame on the drop only, flicker in the last bar before it; ≤ 2 text layers, ≤ 2 colours.
