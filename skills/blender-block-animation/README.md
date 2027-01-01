# Blocky character animation in Blender

A skill for Claude Code (or any coding agent) that makes animated 3D shorts with blocky Roblox-style characters. It also works without an agent: edit one Python file and run one command.

`example/film.mp4` is what the kit makes as it comes.

## Install

You need:

- [Blender](https://www.blender.org/download/) 5.x (made and tested on 5.2)
- [ffmpeg](https://ffmpeg.org/download.html), so that typing `ffmpeg` in a terminal works
- Python 3.10 or newer, then: `python -m pip install numpy scipy pillow opencv-python edge-tts`

**With Claude Code:** put this whole folder in your skills folder, so you have

- Windows: `C:\Users\<you>\.claude\skills\blender-block-animation\SKILL.md`
- Mac or Linux: `~/.claude/skills/blender-block-animation/SKILL.md`

Start Claude Code again and ask for something like "make a 20 second Roblox-style short about a kid who sells snow to a penguin".

**Without an agent:** copy the `kit` folder somewhere, open a terminal in it and run

```
python run.py doctor
python run.py all
```

The film lands in `out/film.mp4`. Then open `story.py` and change the lines, the characters and the shots. `SKILL.md` explains how everything works.

## Good to know

- Tested on Windows 11 with an RTX 5060 Ti. Mac and Linux paths are in the code but have not been tried.
- The voices come from Microsoft's online speech service through `edge-tts`, so your lines are sent there. To use your own voice, put recordings in `sound/in/` as `01.wav`, `02.wav` and so on.
- There is no music or sound effects in the kit. Add your own as `sound/music.wav` and `sound/fx.wav`.
- The caption font is Montserrat, under the SIL Open Font License (`kit/assets/Montserrat-OFL.txt`).
- Not affiliated with Roblox.
