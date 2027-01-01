# Making Claude-made motion not look like AI (from 3 YouTube videos, 30 Dec 2026)

Sources: AI LABS `0ewTWJtsKiE` (7 skills), Creative Mind `tsGB-DIwZbo` (AE recipe), kaye.creatives `exDMmwHpd7Q`

## Tells to avoid
Claude's default orange; everything at 60 fps ultra-smooth; flat design with no texture; default paper-cutout or
stickman; big text on a plain ground; an ending that is only a logo; fade between every scene.

## Before building
1. Fix palette, exact duration (measured on the voice/song), aspect and fps first.
2. References: say what to take from EACH one (type from A, transitions from B). Prefer the owner's own past work.
   Borrow the craft, never a copy of someone's edit.
3. Complex motion: a rough paper storyboard photo from the owner beats a paragraph. Ask for one when a move is unclear.
4. Illustrated pieces: make style frames first (same palette + one texture, e.g. halftone; start, broken/changed and
   end states), then animate one scene at a time with those frames attached.
5. Cover-the-logo test (motionmaxxing): if the film would still work for a competitor, find another idea.

## Motion rules for every build
- Start sharp, land softly (ease-out), blur only on the fast part. Never one flat speed.
- Slow push-in + parallax (background slower than foreground) for depth.
- Every word and move lands on the exact spoken word, never late.
- No empty stretch: a plain ground behind a voice needs a real visual. Real footage first for clients.

## Texture pass (graphics only)
`python -X utf8 scripts/deslop.py in.mp4 out.mp4 --fps 15` = Posterize Time 12-18 + living paper grain.
In AE: Posterize Time 12-18 on the graphic; texture layer with Offset (Shift Center To: `wiggle(fps,5000)`), Motion Tile
200/200 + Mirror Edges, Posterize Time 5-8, Multiply, Curves up if dark, low opacity.
Not on real footage or talking heads, and not on a finished beat-cut film (it can shift a cut by 2 frames): apply it
to the graphic layer before cutting it in, then run beatcheck.

## Revision round
List only what to fix, name what is approved and must not change, one focused pass (same as Hard rule 5).

## Installed helper skills
Upstream copies: `{ROOT}\skills-vendor\claude-video-skills\`. Status and Windows fixes: `WINDOWS.md` there.
| Job | Skill |
|---|---|
| Critique or fix a promo / motion graphic; `look.py` + `lint.mjs` checks | `motionmaxxing` |
| Talking-head recording to 9:16 Short | `video-short` |
| 60-75 s topic explainer | `video-explainer` |
| Remotion launch film | `cinetic`, `cinetic-studio` |
| Web app filmed at an angle | `ui-perspective-shots` |
| Was a shot filmed, AI or coded, and how to remake it | `rea-video` (numbers still come from refdna.py) |
Their defaults lose to the owner's rules: music only from the owner, real recorded SFX only (video-explainer's `synth:` music and any
generated SFX are off), real footage for client reels.
