# Hook rules, story engine, voice and mix (working notes, oldest at the bottom)
## DIRECTED VOICE + SCORED MIX (22 Dec, the owner: "audio aur engaging honi chahiye"). Template = Three Knocks
- Voice: `story-reels-dec/direct.py` instead of say.py + voice_tl.py. scripts/<id>.dir.json = one entry per script line with `pre` (pause before it) and `segs` (text, v = n|mum|phone|whisper, ex = emotion .5-1.0, cfg, tempo, gap). Run `{ROOT}/apps/voice-local/env/Scripts/python -X utf8 direct.py gen <id>` (GPU, Studio must not be rendering), then `python -X utf8 direct.py build <id>` = one stem per voice + analysis/tl_<id>.json. Changing a pause or tempo needs only `build`.
- Mix: copy mix_kn.py. Characters get their own space (behind a door, phone, close whisper in one ear). Music follows the story: bright, dies on the turn, dark, then REAL silence before the biggest hit. Sound effects with a slow start must be gated or they fill that silence (check the "silence before knock" print, about -50).
- Sound on frame 1 (three knocks in the first half second), and the last line's hit cuts straight back to the first frame.

## HOOK RULES (23 Dec, from OUR skip rates on 24 IG reels; the owner sent "Stop Uploading Daily Shorts" and said work accordingly). These come before the STORY ENGINE
1. **Frame 0 = one big strange thing already changing, close.** Low skip: streetlight 23.7 %, times-zero 26.7 % (number racing on the stone), candles 31.6 % (candles multiplying, counter 1 to 90), mirror-twin 32.2 %. High skip: ice-cream 50.7 %, moon 49.8 %, rain-prints 44.9 %, tooth-wish 41.5 %. rain-prints and tooth-wish open on almost the SAME wide street with people standing still.
2. **Never open on a wide street, a house or people standing in a row, and never on the same framing as any of the last 8 reels.** Put the four first frames side by side with the last 8 before rendering; anything similar = new shot.
3. **Say the rule about YOU** ("your candles", "you turn ten"), not about a thing in town ("the truck", "one window"): median skip 34.2 % vs 37.7 %.
4. **Script first, then write 10 different hooks for it, keep the best one.** It must promise only what the story delivers.
6. **Every run, log skip % and avg watch of the last reels in the status notes** (metric reels_skip_rate + ig_reels_avg_watch_time) and say which hook won. Goal: skip under 30 %, watch over 20 s. **YouTube Studio baseline (the owner's screenshot, 23 Dec, last 28 days, whole channel): 57.2 % stayed to watch, 42.8 % swiped away; 96 % of views from the Shorts feed. Target 75 % stayed.** So the hook is the first job: spend the extra time on shot 0, not on more shots.
7. The stories must really differ (place, hero, structure, ending), not one template with a new noun: YouTube's inauthentic-content rule names "templated storylines".

## STORY ENGINE (22 Dec, from research; learn the structure, never copy anyone's story, character or lines)
Sources: transcripts of 7 story Shorts (1.9M-21M views), the view counts of all 30 Shorts on the reference channel, and the reel the owner sent (instagram DhNXMGDROeF, 78 s, 79K likes and 358 comments in 16 h).
1. **Rule + danger in line 1**, and the first frame already shows it happening. No scenic opening.
2. **2-3 fast, funny proofs of the rule**, each a new picture. Specific beats general ("lives on the Roomba now").
3. **By ~10 s the hero breaks the rule or is its exception.** That opens the question the viewer stays for.
4. **Something gets worse every 4-6 s.** Never two calm shots in a row. If a line can be cut without losing the plot, cut it.
5. **A number on screen that changes** (o.tag: x1, x20, 201...) when the story allows it. The sent reel does this from its first frame.
6. **Plant and pay off**: the twist must use something shown in the first half, so people rewatch.
7. **The last line opens a new question or forces a choice.** No calm moral ending ("so now we trace names every night" = the kind to avoid). Part 1 / Part 2 at most once every two days, and only if Part 2 really goes out the next day. Most visible comments on the sent reel were just "Part 2".
8. Picture: a new place or light at least twice per reel, close-up on each reaction, big size contrast (tiny hero, huge thing).
**Length: only tested between 32 and 55 s on our own reels.** 23 Dec: the big "In This Town" Roblox channels run 2:00-2:55 (Kip Stories median 165 s, 576k views; OddlyBlox 144 s; goopie 128 s). A long YouTube episode is proposed to the owner; do not build one until he says yes. Inside 32-55 s length is not the lever: candles 32.7 s held 65 %, ice-cream 32.9 s only 33 %. In 10 Roblox reels length vs views correlated just -0.19, watch seconds vs views +0.67. Small sample, so keep measuring: log avg watch % of every new reel here.

