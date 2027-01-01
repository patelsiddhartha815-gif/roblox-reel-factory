---
name: video-breakdown
description: "Break down ANY video the owner gives (file or link) completely, then fix it: cuts, beat sync, zooms, shakes, flashes, speed, grade, loudness, true peak, black/frozen frames, silence, resolution, bitrate, hook and ending, plus a ranked fix list that is then applied. Use when the owner says 'breakdown this', 'is video ko analyse kar', 'har cheez bata', 'isko improve/fix kar', 'why did this go viral', 'kaise bana hai', or drops a video and wants it better."
---

# video-breakdown

Measure first, look second, fix third. Editing itself follows `polyframe-edit` (read its `references/lessons.md`).

## 1. Measure
```
```
Runs every check in parallel. Writes `report.md`, `report.json`, `sheet.jpg` (whole video), `hook.jpg` (first 3 s),
`end.jpg` (last 1.5 s) and `dna/` (cuts and effects, from polyframe-edit's refdna.py).
For a link, download a copy for measuring with yt-dlp first. A failed check is reported as FAILED, never as a pass.

## 2. Look
Open the three sheets and write down what numbers can't say: what the hook is, where the eye goes, text style and
position, transition type, story beats, why someone would rewatch. Say what was measured and what is your judgement.
You cannot hear: never claim something sounds good.

## 3. Fix
- the owner's own or a client's video: work on a COPY, apply the fix list from the top, re-run the script on the result and
  show before/after numbers. Change only what was asked or what the list flags.
- Someone else's video (a reference): copy the craft (timing, camera, pacing, effect sizes), never its footage,
  music, characters, words or logo. Make something new with those numbers.

## 4. Learn
Add any new technique with its numbers to `references/styles.md`, with the source link and date.
