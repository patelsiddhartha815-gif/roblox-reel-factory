# Beat sync: from a song to cuts within 3 frames

Adapted from video-shotcraft `music-beat-sync.md` (measured: 18 cuts at 132 BPM, all ≤2.2 f after render) and

## Rules
- **Music first.** No storyboard before the grid passes. Record times as float seconds in the song's clock.
  Convert to reel time with one offset per segment, and round to frames only at the last step.
- **Don't trust librosa's tempo scalar** (off by 1–3 %). Fit the grid to onsets: `scripts/beatgrid.py`.
- **Check 0.5x / 1x / 2x.** At the right tempo the kicks fall on whole beats. Half-time grids score high on onset
  strength because they only sit on the big hits. Pick by transient coverage (match ≥ 90–98 %).
- **Phase from the kick band (40–160 Hz).** The full band locks onto off-beat hats and puts every cut half a beat
  late.
- **Busy mixes:** measure on `librosa.effects.hpss` percussive, or a demucs drum stem:
  `uvx --from demucs demucs --two-stems=drums -n htdemucs song.wav -o analysis/`.
- **Tempo changes:** fit per section (`--start/--end`, about 20–30 s windows).
- Keep the analysis: `analysis/<song>_grid.json` is the audit trail for every cut.

## Writing the timeline
- `beat(n) = beat0 + n*period`. Reel time = beat(n) + segment offset. Shot boundaries are whole beats. Inside a
  shot, motion uses local beats.
- Dense regular cuts use the grid. Sparse accents and freezes use the REAL transient (from the strongest kicks or
  onsets). The final freeze goes on the last real hit, confirmed by the RMS decay.
- Footage and SFX align by their internal peak: `clip start = target - (peak - trim)`.
- Acceleration: CUT_BEATS like [48, 49.5, 50.5, 51, 51.25] (converging). Every-beat stepping only moves content,
  not the camera.
- **Whole-frame impacts** (flash, shake, invert, zoom pump) ≤ 3 per film, on the strongest kicks, ≥ 16 beats apart.
  Beat-pumping the whole frame reads as "the camera shakes with the music".

- Cut downbeat to downbeat (`n % 4 == downbeat phase`), with a 10–15 ms crossfade. Check that the energy on both
  sides matches (RMS per bar from beatgrid's `bars`).
- Chapter change = land on a downbeat, then a reverb + beat-echo ring-out (`tail()` in
- Quiet intros can be lifted with a gain envelope. Pre-roll the next song under speech at low level so it "arrives".
- The ending is the song's real final hit and its natural ring-out (find the last loud bar, then RMS falling
  -20 → -60 dB).

## After the render (mandatory)
`scripts/beatcheck.py RENDER.mp4 --from A --to B [--grid song_grid.json --offset (reel-song)]`
- Measures the cuts by frame difference and the grid from the render's own audio (or your grid). It reports the
  error per cut in frames.
- ≤ 1.5 f ideal, ≤ 3 f OK, > 3 f fix. Quantisation alone is ±8.3 ms at 60 fps and ±16.7 ms at 30 fps.
- Same sign and size on every cut = output audio offset (AAC priming ≈ 1024–2112 samples). Fix it with ONE offset
  constant, never per cut.
- Sections cut to speech (not music) are judged by phrase, not by beat: run beatcheck only on music sections.
