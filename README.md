# Roblox-style reel factory

Everything used to make and post Roblox-style story reels: the story rules, the Blender engine, the narrator voice, the sound mix, and automatic posting to Instagram and YouTube. It is a set of Claude Code skills plus Python scripts, made and tested on one Windows 11 laptop with an RTX 3050 (6 GB).

**New here? Open [`guide/`](guide/00_START_HERE.md).** It explains, step by step and in Hinglish, what you need, how to get every key, and how to switch the automation on.

## Quick start

```
git clone <this repo>
cd roblox-reel-factory
python -m pip install -r requirements.txt
python setup.py
```

`setup.py` asks for a folder and your brand, Instagram and YouTube names, writes them into all files, and installs the skills for Claude Code. The files in this repo contain placeholders such as `{ROOT}`, so run them from the folder that `setup.py` makes, not from here.

To see one film without any key or voice setup: open `skills/blender-block-animation/kit`, then run `python run.py doctor` and `python run.py all`.

## What is inside

| Folder | What it does |
|---|---|
| `guide/` | Requirements, API keys, automation, first reel, common problems |
| `skills/` | Claude Code skills: Blender animation, code-only aura reels (`aura-reel`, Three.js), editing, Instagram, voiceover, video breakdown |
| `root/ae-mcp/block-reels/` | The Blender engine, `BLOCK.md` (all lessons) and six finished reels as templates: `glow`, `flat` (stories), `zed` (aura and VFX), `dj`, `dadi2` (dance and beat), `alien` (11-second pick-up line) |
| `root/ae-mcp/story-reels-dec/` | Scripts of those reels and the sound mix |
| `root/apps/qwen-tts/` | Narrator voice (an invented AI voice, no real person) |
| `root/ig-queue/` | Posts reels to Instagram at set times, each one exactly once |
| `root/yt-queue/` | Uploads two YouTube Shorts a day with title, description and tags |
| `docs/STORY_RULES_FULL.md` | Hook rules and story rules in full |

## Not inside

- Keys, tokens and logins. You make your own (guide 02 and 03).
- Songs and sound effects. `guide/05_MUSIC_AND_SFX.md` lists where they come from.
- Finished videos.

## Credits

See [`NOTICE.md`](NOTICE.md). Not affiliated with Roblox, Mojang, Instagram or YouTube.
