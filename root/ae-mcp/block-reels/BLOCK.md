# Blender block reels (since 28 Dec 2026)
the owner, 28 Dec 20:05, with blender-block-animation.zip: **"from now onwards use this skill for making videos"**. Skill: `blender-block-animation` (installed in ~/.claude/skills, original in {ROOT}\skills-vendor\blockanim_in). This replaces Roblox Studio for the Roblox-style reels. No Studio window, the screen may be locked.

## New reel, step by step (template = `blink/`, the first one, "The stare")
1. Copy `blink/` to `<name>/` WITHOUT work/ sound/ out/. Story rules, hook gate, Sam's voice and slow speed stay as in roblox-city/DAILY.md. Kids' faces are the strength: write stories with close-ups, looks, two people. One rule, one clue on screen, one twist.
2. Voice (GPU, nothing else on the GPU): scripts/<id>.txt in story-reels-dec, `sam.py gen <id>` then `pick <id>` ({ROOT}\apps\qwen-tts). Girl voice = sis_bk.py (own designed voice, ref sam/ref_girl.wav). `prep.py` cuts it per shot into sound/in/NN.wav + .json (each LINES entry has src=(line, first word, last word)); check the ids inside prep.py. Then `python run.py voice`. The kit's online voice is switched off on purpose.
3. story.py: CAST, one function per shot, LINES with pads (tension = longer pad). `python run.py scene` (~3 min: sets, poses, faces) and WAIT for "used" + CHECK lines before `still`, or the faces are purple.
4. `python run.py still <frames>` and LOOK. Then `render 1`, `finish`, `tl.py`, mix_<id>.py.
5. finish.py makes the picture with captions; its sound is only a draft. Final = out/film.mp4 picture + mix_<id>.py (-11 LUFS).

## This laptop (measured)
- Blender = {HOME}\Blender\blender-5.3.0-windows-x64 (the "Blender 5.1" folder in Program Files is an empty leftover). run.py knows it.
- Plain Blender takes the INTEL chip (NVIDIA's Vulkan driver is not registered). run.py starts it with `--gpu-backend opengl` + SHIM_MCCOMPAT=0x800000001 = the RTX 3050. First run after a material change compiles shaders for up to 4 min, then they are cached.
- render.py (ours): bakes modifiers and renders runs of frames as one animation: 1.4 s a frame at 1080x1920 instead of 10 s. ONE Blender only; two fill the 6 GB and are slower.
- Hidden background jobs run in Windows power saving, 2-3x slower: `{ROOT}/tools/fullspeed.py` (on() inside the job, or by pid) fixes it for that job.
- faces.py (ours): equal faces are drawn once, 4 workers.
## Framing at 9:16
A body with arms is 4 studs wide. Two people side by side: camera y about -11, lens 44-50, x = +-1.15. Single close-up: y -4.7..-5, lens 50, push <= .2, target z 0.2-0.3 under the head centre. Table in the kitchen stands at x +-1.95, y 0.75..2.65: people stand at y <= 0.2 or y >= 3.1.
Sets: kitchen, kitchen_dark (lib/kitchen.py). Make a NEW set for most stories (street, classroom, bedroom, shop): PolyTown look = warm, storybook.
Our kit additions: face may be ('burn',{'o':.6}); blink=<second> places one blink; faces stare, burn, creep; props tear; extra 'icing'.

## First full reel (28 Dec, "The Stare", id bk, master 50)
754 frames in about 17 min; captions 1-5 min (finish.py now asks for full speed itself). Then `bash pack.sh` (picture + mix -> `story-reels-dec/renders/bk_m.mp4`).
Checks used: `run.py sheet`, slowcheck.py, loudness, neighbour-frame jumps (`work/jump.py`), last frames. Result: -11.3 LUFS, -1.4 dB peak, all words heard, 143 wpm.
the owner said 'yt and insta pe yeh sample daal do' (28 Dec 21:35): YouTube YaGJdFaUIY0, Instagram queue name block-stare. The rule 'blink first' is used.
A new reel = copy the `blink` folder, new id, new story.py; next master number 51. Name the master `NN_block_<word>_SAM.mp4`: yt_meta.py then says Blender, not Roblox Studio (add the word to its MAP). Caption: 'Roblox style … animated in Blender'.

## Since 29 Dec (green = jg 51, copy = cp 52): copy `green/` or `copy/` for a new reel, not `blink/`
- `python run.py prev 3 7` = two frames of the named shots in about 20-60 s (poses and draws only those frames). Use it while writing; `draft.py` makes a fake timing before the voice exists. After `prev` a full `scene` is needed before `render`.
- Sets are built 3 at a time; put yours in `lib/sets.py`, shared bits (text, sky, clouds, wall with a hole, planks, flowers, night light, drops) are in `lib/common.py`.
- `s.w('word')` = second a word starts inside the shot: tie every change to it. `s.green('Sam', face, R=, L=)` BEFORE act: skin turns to CAST `turn` colour, hands on their own. Characters with `turn` are reset to normal in every shot that does not call it (a missing reset gave Mia a green hand from second 0: the full still sheet found it, the shot previews did not).
- Swap of clothes / hair / face in one shot = several cast members with the same place, show one per frame (Leo, Leo1, Leo2, Leo3).
- Line with `girl='jg_girl'` = takes from sam/jg_girl; ids are now in prep.py, tl.py, pack.sh. Never let a raised arm cross the other person's face in frame 0.
- run.py scene: 4-5 min for 4 sets and 1,166 frames. `still` with two frames per shot (36 frames) = 40 s.
- 29 Dec, what cost time: the laptop ran on battery (render 5x slower, then it switched off, posts of 12:00 and 14:00 missed). Before a render check the charger (GetSystemPowerStatus, AC must be 1). Frames survive: `run.py render 1` goes on, delete 0-byte PNGs first. Do not run `finish` beside a render on battery.
- After a reboot the Windows task "{BRAND} reel queue" can hang for many minutes before its first log line (tasks start with low disk priority). Look for "start" in ig-queue/log.txt; if it is missing, end that pythonw and start `pythonw {ROOT}\ig-queue\ig_queue.py` by Start-Process (only when no item is in state "publishing").
- `python deliv.py green <master>` (block-reels) = sheet of the delivered file + jumps + dark frames in 15 s.
- Caption colours: never red on a red jumper (white, yellow or blue always read); captions off props with a face (the puppy) too.

## Since 29 Dec evening (cloud = cl 54, fear = fr 55, dream = dd 56): copy `fear/` for a new reel
- Order that takes no GPU while the voice is being made: `python pre.py <reel> [shots]` (build + pose two frames of each shot), `python st.py <reel>` (stills on the Intel chip, 40 %), `python sh.py <reel>` (sheet work/prev.jpg). Then `full.cmd <reel>` (whole scene + checks, ~2.5 min) and `rn.cmd <reel>` (render + captions), all started with tools/detach.ps1.
- `lib/rooms.py` = shared rooms (classroom, living, house, desk, chair, shelf, clock, bunting). `lib/scene.py` new: `s.size(name,k)` before act (giant or tiny person), `s.off(name,x,y,z)` head leaves the body, `s.fly(name,pos,...)` head only, `s.line(prop,a,b)` string, `s.sit(name)`, `s.neck`, `s.chin`. `prep.py`: `st=` pitch per line (girl 1.5, monster 3.5, Dad -3.5).
- `prep.py 1.0` (natural speed) gave 171 words a minute; the default 1.05 gave 177, too fast for the owner's rule.
- Arms are stiff: `s.reach` sets the direction, not the distance. For two hands that meet, stand the people 2.7 apart and aim forward (y -2.9), or the hands go through each other.
- `sky()` now goes on above its edge (a grey strip showed over the yard). A night version of a day room must swap the sky too (kit_dark), or the window stays bright blue.
- `sam.py pick` = ~5 s a take, 15 takes ~ 2-4 min on the CPU: start it detached (`pick3.cmd <id>`), never inside a call with a time limit (it was cut off twice and leaves no picks.json).
- Tremble: `.035*sin(f*1.05)` on a close-up monster = 50 px every frame, unwatchable. Use .013 and look at `deliv.py`'s "largest jumps" (above ~20 inside a shot = look).
- One shot again: move its frames (a+1..b) out of work/frames, `fix.cmd <reel> <set>` (rebuild set, render only missing frames, captions). Only captions changed: `fin.cmd <reel>` (~2 min, detached, never in a call with a time limit). Then `post3.sh <reel> <id> <master>` = mix + master + all checks. `chain.py <running reel> <next> ..` renders one after another.
- A caption colour in HIGHLIGHT near the clothes' colour vanishes (red STRING on a red jumper): check the delivered sheet for it. Loud hits exactly on a key word hide the word ("snapped", "bumped"): put the hit .3 s after the word start, in the mix AND in story.py. Test the mix on a blank video before the render.

## Since 30 Dec (midnight = ny 57, words = wd 58, box = bx 59)
- `sam.py` now asks Windows for full speed itself (hidden jobs ran at 5 steps a second, with it 17).
- `words/`: face option `nm=1` = face without a mouth (only words/lib has it), `num(s,name,number,colour)` = number over a head (props a/r/g + slot + digit). Number height 3.82 and .5 in front of the head, or the hair eats it.
- `box/`: `hugd()` = hug where both faces stay visible: the big one stands .38 to the side and .42 higher, the small one at size .92.
- Do all previews on the Intel chip first; common faults: arm of one person over the neighbour's face, people cut at the frame edge, smoke balls too big, fireworks hidden behind the tower.
- `tail -1 a b` with two files is an error in Git Bash and marks a finished job as "failed": use `tail -n 1` one by one.
- **Pink heads (30 Dec):** `run.scene(.., only=[set])` (sc.cmd, fix.cmd) deleted the faces of all OTHER sets; midnight was rendered with bright pink heads in the street and the class. Fixed in run.py (fear, words, midnight, box): the notes of other sets stay. After `pre.py`/`prev` (few frames only) always run `full.cmd` once before a render. Look at the delivered sheet, no number shows this.
- Copy `box/` for a new reel. A number over a head must not stand in front of board text.
- One word alone ("Run.") = mumbling from the voice. Put it at the end of a sentence, cut it out by its word time, test it alone with whisper (`apps/qwen-tts/run_word.py`). New sound in an already rendered shot: keep the frames with `lead=` on the line and its PADS value, then compare the new work/cuts.json with the old one (a, b must be equal).
- `deliv.py` now counts PINK frames (missing face picture): must be 0. `go.py <wait> <reel> ..` renders in a row after each FULL END. `allst.sh <reel> [shots]` = stills at the real timing. A background job in the chat stops after 30 minutes unless it gets a longer timeout; the detached render goes on.
- Fresh takes: one 20-word paragraph varies from 165 to 240 words a minute, so make 6 takes when the lines are short.

## Since 31 Dec (chair = cq 60, smile = sg 61, hide = hi 62): copy `smile/` or `hide/` for a new reel
- `lib/faceart.py` + `lib/act.py`: face options `gn` (0..1 toothy stuck grin) and `gw` (extra wide). `lib/helpers.py`: facep (point on a face), tears, notes, sing, talk, seat, prone (lying on the belly, head to the camera; arms at R/L=(-4,0,0) or they cover the neighbour's face).
- Dark scenes: the light has to come FROM the thing the shot is about (gap under the door 1500 W), window panes that should be dark need a dark `pane` in lib/rooms.py. Half-closed eyes (o about .4) look angry, not ill: closed or .85.
- **NEVER rebuild a set (`setd.cmd`, `fix.cmd`, `sc.cmd`) while the same reel is rendering:** faces.py deletes and redraws ALL face pictures, the running render then gets pink heads (31 Dec: smile had to be stopped and started again). Look at the `allst.sh` stills BEFORE the render starts, or wait for the render to end.
- One set that fails to build = no faces drawn for any set (all pink). Read work/log/scene_<set>.txt first. `bush()` seeds must be >= 0. Every prop must be in PROPS.
- New helpers: `pvd.cmd <reel>` / `pvq.cmd <wait> <reel>` (preview detached), `full3.cmd <reel> ..` (full scene + stills in a row), `again.cmd <wait> <reel>`, `setd.cmd <reel> <set>` (one set, no render). In a detached cmd plain `bash` is WSL: use "C:\Program Files\Git\bin\bash.exe".
- Voice when a game holds the card: `apps/qwen-tts/two_pass.py` (all tokens first, then all wavs), about 17 s a clip. The mix can be tested on a black video before the render (`renders/<id>_v.mp4`, right number of frames).

## 31 Dec: trend / beat-edit reel (jacket = lj 63), copy `jacket/` for a reel on a trend sound
- the owner sends a trend link = same sound and format, OWN characters, story, shots and gags ("ekdam hi copy mat karna"): never their signature gag either. Instagram only (song is not free on YouTube): name goes into SKIP in yt-queue/yt_daily.py.
- `tm.py` (instead of voice/prep/run voice): shots end on the beat grid of the trend sound (PLAN in story.py: seconds of the trend sound, `b_(k)` = k beats after the drop), T0 = where Sam's line ends. `sound/sam.json` = his word times. Find the clean song with Shazam + cross-correlation (offset must agree at two places), the mix (`mix_lj.py`) crosses from the trend sound to the clean song.
- `lib/finish.py`: `trend()` + `tlabel()` = Hindi lines that build up word by word (CAPS), `fx()` = tint (TINT: bw/red/purple), punch-in, colour split, white flash on every 2nd beat.
- `lib/cloth.py` kind='leather' (black biker jacket), cast extra 'shades' (`shades(s,name,dy,dz,rx)` lifts them), a cast name ending in J = same person in the jacket (strips copied). Props limo, door, carpet, roller, cam, hearts, stars. Red carpet needs no sheen or it turns pink. Crossed arms look bad on block bodies.
- `cloth.py`: painted strips are kept between runs; `REPAINT=1` paints all again.

## 31 Dec night: dj (67) and lightning (68)
- **A voice id must be free before you write `story-reels-dec/scripts/<id>.txt`** (look in scripts/, qwen-tts/sam/ and here): `lt` belonged to minute-late and its text was overwritten (rebuilt from lt.dir.orig.json, same words as picks.json).
- `dj/tmap.py` = one clock for picture AND song: tape stop, freeze, scratch, back again; `lib/sets.py` party_dark = stage, deck, speakers, beams, light floor. Crowd in two rows, DJ on a 2.8 high stage, else nobody sees the DJ.
- `lightning/lib/cast.py` hair 'zap' (`hair_zap`, burnt spikes), storm_dark with bolts, cloud with a face (sad/pink), bulb off/on, umbrella and its skeleton; finish.py fx() = X-ray frames + flash loop. A far bolt needs a small k (.42) or it is a slab.
- Scratch effect in `dj/lib/finish.py`: drag never further than the zoom margin and a colour split of 7 px at most, else mirrored edges and torn faces. `refin.cmd <reel> <id> <master>` = only finish + post3 again, no render.
- Loud SFX hide the words: check with `slowcheck.py` that the line on a hit is heard. mix_zl.py ducks every sound 9 dB while he speaks (76% -> 90% heard).
- Chains, all detached with a .cmd: `pvchain.cmd` (previews), `fullchain.cmd <wait|-> <reel>..` (full scene + real stills), `renderchain.cmd <reel>:<id>:<master> ..` (render + post3 one after the other; each reel waits for its `work/go.ok`, touch it after looking at the stills).

## 1 Jan 2027: flat (fp 69) and glow (gl 70): copy `glow/` (lights, people sitting, bubbles) or `flat/` for a new reel
- `lib/scene.py`: `s.shape(name,x,y,z)` squashes a whole person (y=.045 = flat as paper; turn it past 50 degrees or nobody sees it is flat), `s.handw(name,side)` = hand end in the world also when squashed, `s.glow(name,k)` 0..1.3 BEFORE act = the person shines (CAST needs `turn=(r,g,b), glow=True`): skin, clothes, own lamp, halo. The halo is a card 1.7 behind the person: a bubble or prop at that depth is cut by it, put it in front (y -0.9).
- `flat/lib/sets.py`: emoji hands `ro0 pa0-7 sc0` (put on with `gest()` in story.py, palm to the camera), plaster casts `caR/caL` (`castarms()`), washing line, giant book, door on a hinge. `glow/lib/sets.py`: thought bubbles `bh bp bq`, picture book, pizza, sunglasses, label notes, night street, window from outside.
- Hanging people with raised arms need 3.0 studs each. A wall behind a tall person must go up to z 22 or a strip of sky shows at the top.
- Song of its own: `song27.use(file, D, splice=, last=, gap=)`: the reel ends on the song's real last hit. Measure the last hit first (loudness every .1 s of the last 5 s).
- Speed: voice 12-18 min, two previews per reel 4 min each, full + stills 6 min. Write the sets while the voice runs.

## 1 Jan 2027: old files are deleted by themselves (the owner: "jo ho chuki hai hata diya karo")
- Windows task "{BRAND} clean posted", every day 05:00 = `{ROOT}\tools\clean_posted.py --go` (log: tools/clean_posted.log). Frames go once a reel is uploaded to Instagram or YouTube; master, renders and encodes once it is live everywhere it has to go. Waiting reels and frames younger than 3 h stay. Without `--go` = only a list.
- It finds a reel by `pack.sh` (the id) and the master name `NN_block_<folder>_SAM.mp4`. Other name = add it to NAME in the script, or its frames stay.
- Frames of alien, chair, dadi, dadi2, dj, hide, lightning, midnight, smile, words are gone: changing a shot in these = full render again.

## 1 Jan 2027: full towns and a real school (the owner: "ek ghar nahi, poora ghar bhar do, khali na lage"; "school ko real school jaisa bada banao")
- Import `world` before `common` in scripts that run on a finished .blend.
- A reel whose sets were rebuilt one by one can miss faces (fear, words): count them first (pink heads), `full.cmd <reel>` brings them back.
- 16:9: finished scenes open up without changes: `wchain.py`, `wr.py`, `wf.py`.
- **60 pictures a second (the owner, 1 Jan 2027, for the 17-rules film: "Render it at 60 fps"):** scenes stay at 30, `tween.py` makes the picture in between by optical flow (error 1.1 against a real middle picture), used in wf.py / wlink.py. Never across a cut.
- Wide check list: sky wide enough (dress() scales it), walls that end at the edge (crop 3 %), every field filled.
