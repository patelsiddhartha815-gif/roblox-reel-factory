# Pehli reel

## Aasaan tareeka: Claude se bolo

`setup.py` ke baad `D:\reels` folder mein Claude Code kholo aur likho:

> `ae-mcp/block-reels/BLOCK.md` padho. `glow` folder ko copy karke ek nayi 40 second ki reel banao: [tumhara idea]. Har step pe mujhe picture dikhao.

## Khud samajhna ho toh

1. **Hook.** Pehli line mein ek ajeeb rule, aur pehle frame mein woh hota hua dikhe. Example: "In this town, your head glows when someone thinks about you."
2. **Hook test.** 5-10 alag pehli lines likho, aur sabse ajeeb aur saaf wali chuno.
3. **Script.** 90-105 words, 11-13 lines, simple English. File: `ae-mcp/story-reels-dec/scripts/<id>.txt`. `<id>` do letters ka naya naam hai.
4. **Voice.** `apps/qwen-tts` mein `sam.py gen <id>`, phir `pick3.cmd <id>`. Speed 165-175 words per minute. Isse tez logon ko samajh nahi aata.
5. **Scene.** Template copy karo, `story.py` badlo: log, jagah, har line ka shot.
6. **Preview.** `python run.py prev 1 5` se do shots ki picture 20-60 second mein.
7. **Render.** `python run.py scene`, `render 1`, `finish`. 40 second ki reel RTX 3050 pe lagbhag 30 minute.
8. **Sound.** `mix_<id>.py`, phir `bash pack.sh`.
9. **Check.** `python deliv.py <folder> <video>`. PINK 0 hona chahiye. Video poora ek baar khud dekho.

## Jo rules sabse zyada kaam aaye

- Pehle 2 second sabse zaroori hain. Kisi insaan ka **body badalna** sabse achha rukta hai.
- Har 4-6 second mein kuch bigadna chahiye.
- Twist pehle half mein chhupa ho, aur end mein saaf shabdon mein bola jaaye.
- Har bahar ka scene poora town ho, khaali maidan nahi.
- Kisi ke characters, story ya jokes copy mat karo.
- Asli log, neta, religion aur brands mat daalo.

Poori list: `docs/STORY_RULES_FULL.md` aur `block-reels/BLOCK.md`.
