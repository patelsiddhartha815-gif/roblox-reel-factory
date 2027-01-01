---
name: blender-block-animation
description: Make animated 3D story shorts in Blender with blocky Roblox-style characters - faces that bend on every frame, ribbon hair, painted clothes, lip movement from the voice, planted feet, warm dense sets, captions and sound. Everything is built and rendered by Python, no Roblox Studio and no hand animation. Use for "Roblox animation", "Roblox short", "blocky 3D character video", or "animate this story in Blender".
---

# Blocky character animation in Blender

You write a story as Python: who the characters are, what they say, and one small function per shot. The kit records the voice, builds the characters and the set, acts every frame, renders and edits.

![the demo film](references/demo.jpg)

## Start

```bash
cp -r <this skill>/kit <project> && cd <project>
python run.py doctor      # finds Blender, ffmpeg, Python packages and says what is missing
python run.py all         # makes the demo film: out/film.mp4
```

Needs Blender 5.x (made on 5.2), ffmpeg, Python 3.10+ with `numpy scipy pillow opencv-python`, and `edge-tts` for the online voice. If Blender is somewhere unusual, set the `BLENDER` environment variable to the program file.

`edge-tts` sends the spoken lines to Microsoft's online speech service. Tell the user before using it for anything private. Without it, put recordings in `sound/in/01.wav`, `02.wav` and so on, or work with the hummed placeholder.

## How to work

1. Write `CAST` and `LINES` in `story.py`. Run `python run.py voice`. The voice sets every shot's length, so it always comes first.
2. Design the characters. `python run.py faces` draws every expression on one sheet. Look at it.
3. Write one function per shot. Run `python run.py scene`, then `python run.py still`. That gives start, middle and end of each shot in seconds. **Open `work/still.jpg` and look.**
4. Fix what is wrong and repeat. Expect several rounds. `python run.py still 40 44 48` shows single frames, for example around a hand touching something.
5. `python run.py clean`, `python run.py render`, `python run.py finish`.
6. `python run.py sheet` shows ten frames of each shot. Look at all of them, then watch the film before you show it.

Do not render the whole film until the stills are good. Never say it is checked if you only read the numbers.

| File in `kit/` | Job |
|---|---|
| `story.py` | **the one you edit**: cast, lines, shots, caption colours, size |
| `run.py` | every step, `python run.py` lists them |
| `lib/world.py` | sets, props, light. Add your own to `SETS` and `PROPS` |
| `lib/cast.py`, `lib/cloth.py` | head, ribbon hair, extras; painted clothes |
| `lib/faceart.py`, `lib/act.py`, `lib/faces.py` | how a face is drawn; how it moves; one picture per frame |
| `lib/rig.py` | body maths: arms, hands, walking with planted feet |
| `lib/scene.py`, `lib/render.py`, `lib/check.py` | the parts that run inside Blender |
| `lib/voice.py`, `lib/finish.py` | speech and timing; captions, glow, sound |

## Writing a shot

```python
def bite(s):
    s.act('Rue', head=(16-14*s.ramp(.35,.6), -2, 10), face='down' if s.sec<.32 else 'flat', lean=3)
    s.camera((.5,-5.6,4.75), (0,-.2,4.15), lens=48, push=.14, roll=2, focus='Rue')
```

The function runs once per frame. `s.sec` is seconds into the shot and `s.t` runs 0 to 1.

| Call | Meaning |
|---|---|
| `s.ramp(a,b)` | smooth 0 to 1 between seconds a and b |
| `s.pop(a,b)` | the same with a small overshoot. Use it for gestures |
| `s.arc(a,b)`, `s.sway(speed)` | up and down again, for a hop; slow idle movement |
| `s.act(name, at, yaw, head, face, R, L, lean, roll, up)` | stand and act |
| `s.walk(name, start, yaw, distance, done)` | walk; move `done` from 0 to 1 with `s.ease` |
| `s.reach(name, side, target)` | point an arm at a place in the world. Call it after `act` |
| `s.hold(name, side, prop)` | put a prop on the end of the hand. Call it after `act` |
| `s.place(prop, at, rot)` | put a prop somewhere else |
| `s.camera(pos, target, lens, push, roll, focus, blur, shake)` | needed in every shot |

- One unit is one stud. A character is about 5.2 high, stands on z=0 and faces -Y. The camera is on the -Y side and +X is screen right.
- `head=(down, tilt, right)`. Arms are `(swing, out, across)` in degrees: `(-90,0,0)` points at the camera, `(-150,0,0)` is up. *Out* works on a hanging arm (+ for R, - for L). *Across* works on a raised arm (+ is screen right).
- `R` is on screen left when the character faces the camera.
- Someone not mentioned in a shot is not in it.

## What makes it look good

In order of how much each one matters:

### 1. The face bends. It never swaps pictures.

![one blink, frame by frame](references/blink.jpg)

- The face is redrawn for every frame from about 16 numbers: lid, brow, mouth width, opening, corners and so on. An expression is only a set of numbers (`E` in `faceart.py`), so everything between two expressions is a real in-between.
- Brows and mouth overshoot a little when the mood changes. Lids and pupils ease in and never overshoot.
- **Keep the pupils still.** The head does the looking. Wandering pupils were the first thing a viewer complained about.
- One blink per shot, about 8 frames, lids sliding.
- The mouth opens from the word timing, the letters and the loudness of the voice.
- Three shape keys move the head itself: cheeks push up in a smile or blink, the jaw drops in speech, the whole head squashes for a moment on a change of mind.
- The picture is wrapped on the head by arc length, so eyes and lashes go round the corner. Projected flat from the front, it looks like a sticker.

### 2. Eyes, skin and head

- Wide half-lidded eyes, a heavy dark upper lid, a pointed outer wing, a few lash spikes, the iris cut off by the lid. Round staring eyes look like a doll. Keep them for real shock.
- The head stays blocky: flat sides, round vertical corners, flat jaw. A round head loses the style.
- Skin is clean and bright with a little self light. No subsurface scattering, it adds grain. For dark skin set `blush=(r,g,b)` in `CAST` closer to the skin colour, or the default pink is too strong.

### 3. Hair is broad ribbons

Flat ribbons from one crown point, about 1.7 times as wide as the head, fringe down to the lashes, flicked tips, a different tone per lock. Many small even spikes look like clay. Crossing locks need their own height (`off`), or they cut into each other with jagged edges. Styles: `messy`, `bob`, `ponytail`. Write a new one beside them in `cast.py`.

### 4. Clothes are painted

Folds, wear, seams and stitches are painted on plain blocks. Moulded pockets and zips look like plastic toys. Only soft things are modelled: a fleece collar, a scarf, ear defenders. Nothing round the neck may cover the mouth when the head tips down, so test the lowest nod.

### 5. Acting

- One clear gesture per phrase, starting just before the word it belongs to. Small preparation, move, contact, settle.
- Let the head, then the arm, then the lean arrive at slightly different times.
- The listener acts too. A cut to a flat face is often the joke.
- Planted feet stay planted. `s.walk` rolls each sole over a fixed spot. To turn on the spot, use a small hop with `up=`, as in the first demo shot.
- A held thing is solved to the hand on every frame, never animated beside it. Do not hide a broken pose with a cut.

### 6. Camera and cutting

- Cut when the intent changes, about every 1 to 2 seconds. Hold longer only on a consequence.
- Eye level, eyes about 35 to 50% down the frame. Lens 38 to 50. A slow push in every shot and a few degrees of roll. Alternate wide and close.
- Show what the line says while it is said.

### 7. Sets and light

- Build only what the camera sees, but fill it. Bevel every edge. Give every plank and stone its own size, offset and tone.
- Low warm sun, cool sky light, warm lamps in the picture, a warm rim behind the head, and a soft fill without shadows so the face always reads.
- Break up every flat colour (`world.worn()`), or it looks like plastic.
- Snow is thick rounded slabs on every ledge. Far mountains are half haze colour.

### 8. Sound and captions

- Lines about 3 to 4 words per second with almost no gaps. Give every character a clearly different voice.
- Captions are one or two words at a time, capitals, black outline, one colour per speaker. Keep them off faces: set `y` per line.
- Put music in `sound/music.wav` and effects in `sound/fx.wav`, each starting at the film's first frame. `finish` mixes them under the voice to about -14.5 LUFS. The kit does not make music. Use only sound you have the right to use.

## Adding things

- **Character:** a new entry in `CAST`. Change skin, eyes, hair, `top` (`jacket` or `sweater`), trousers, boots, `scale` and `extras` (`fleece collar`, `hair clips`, `scarf`, `ear defenders`). `python run.py scene` repaints clothes when the cast changed.
- **Expression:** a new line in `E` in `faceart.py`.
- **Prop:** a function in `world.py` that returns one empty with the parts under it, added to `PROPS`. Its front looks along local +Z.
- **Set:** a function that builds it with the floor at z=0, added to `SETS`. Name it in `LINES` with `set='...'`. Each set becomes its own Blender file.
- Characters you make are "Roblox-style". Do not copy other creators' models, textures, characters or videos, and do not call yours official Roblox assets.

## Check before you show it

`python run.py scene` measures the lowest sole, how far a planted foot slides, heads out of frame and captions over faces. The slide should be under about 0.01. That does not replace looking:

1. Hands and props at the frame of contact, and just before and after it.
2. Hair and collars through faces, arms through the body, anything floating.
3. The lowest nod and the widest turn of each head.
4. Empty corners and edges where the set ends.
5. The finished film with sound. If you cannot hear it, say so.

## Problems

- **A change does not show:** frames already on disk are skipped. Run `python run.py clean`.
- **Blender stopped with an error:** the end of the log is printed; all of it is in `work/log/`.
- **Out of video memory:** `python run.py render 1`. Two Blenders at once is the default, three is fine on a card with 16 GB.
- **"Shadow buffer full":** fewer lamps with shadows in `world.studio`.
- **Linux without a screen:** EEVEE needs a display or a working EGL driver.
- **Your own Blender code:** keys are held per frame on purpose (`kit.hold_keys`). `Action.fcurves` is gone in Blender 5, use `kit.fcurves`. Give Blender absolute paths.
