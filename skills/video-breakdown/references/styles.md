# Styles measured so far (newest last)

## 23 Dec 2026: impact-flash velocity edit (youtube v8BwXIdNqZ8, Rethink:cc, 1.2 M views when measured)
- 24.75 s, 63 detected shots, most of them 1-2 frame flashes; the real shots run about 0.55-0.9 s (roughly 1 beat at 75 BPM).
- Quiet 8 s set-up, then everything hits at once. The contrast is the hook.
- Zoom punch on the cut: fitted at the tool's 1.8x ceiling, settling in 0.21-0.40 s. Shake up to 0.12 of the width, 8-13 Hz, gone in 0.05-0.17 s.
- Flash runs of 3-6 single frames right before a cut; blur-in 0.38-0.62 s after it.
- Deep blacks (median luma 0.03), low saturation, one or two neon accents.
- Only one full reference could be measured that day; treat it as one good example, not a law.

## Wavy shake (AM Film tutorial, youtube qnNTPNS08xk)
- About 30 frames: mirrored tile moves down, up, then settles; displacement strong to none; blur 50 to 0 by the middle.

## 23 Dec 2026: glowing word-stack behind the subject (Instagram reels DgA2e15teJi and DfS19jhuUWr, sent by the owner as "make text like these")
- DgA2e15teJi: 32.7 s, 30 fps, 35 detected shots, median 0.73 s, -14.2 LUFS, true peak +0.8. DfS19jhuUWr: 44.5 s, -14.1 LUFS, LRA 9.8 (wide: quiet voice parts, loud hits). refdna's zoom fit crashed on the second one, so its effects were judged by eye.
- Type: every spoken word lands on its own voice timing and stays, building a stack. Huge size contrast (keyword about 3x the small words), heavy rounded lowercase sans mixed with a high-contrast serif italic.
- Ink: white, or orange / cyan / green gradients; **see-through** (footage glows through the letters) with a **neon glow** that flares on landing. Subject cut out and standing in front of the letters.
- Motion: words streak in sideways with motion blur, then the whole stack sways slowly. Key statement: background blurred and darkened.
- Light: blue / purple / orange leaks on keywords, white flash on big cuts, whip-ramped B-roll between lines.
- Our own build: `{ROOT}/ae-mcp/ferrari-edit/src` (`plan.py` lines and shots, `typo.py` glass ink + glow, `engine.py` ramps + tracking, `mask.py` u2net cut-outs, `mix.py`). Values that worked: ink opacity .70 colour / .86 white, fading to the bottom; what shows through is lifted 1.6x and tinted; car kept in the lower part of the frame (ty about .72) so the words stay readable and only the last line tucks behind it.
