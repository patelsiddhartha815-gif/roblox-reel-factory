# Yahan se shuru karo

Yeh system Roblox-style story reels banata hai aur Instagram + YouTube pe khud post karta hai.

**Kaam ka flow:**

1. **Story:** hook aur story rules ke hisaab se script.
2. **Voice:** AI narrator, tumhare PC pe hi banta hai (free).
3. **Blender:** characters, town, camera, sab Python code se. Haath se animate nahi karna.
4. **Sound:** music + sound effects + voice ka mix.
5. **Post:** Instagram aur YouTube pe set time pe.

Kaam Claude Code karta hai. Tum usko bolte ho "ek nayi reel banao", woh in skills ko padh ke banata hai.

## Is order mein padho

| File | Kya milega | Zaroori? |
|---|---|---|
| [01_REQUIREMENTS.md](01_REQUIREMENTS.md) | PC, software, accounts, kharcha | Haan |
| [02_INSTAGRAM_API.md](02_INSTAGRAM_API.md) | Instagram ka token | Auto-post ke liye |
| [03_YOUTUBE_API.md](03_YOUTUBE_API.md) | YouTube ka login | Auto-upload ke liye |
| [04_AUTOMATION.md](04_AUTOMATION.md) | Roz apne aap post karna | Sabse last mein |
| [05_MUSIC_AND_SFX.md](05_MUSIC_AND_SFX.md) | Gaane aur sound effects | Haan |
| [06_FIRST_REEL.md](06_FIRST_REEL.md) | Pehli reel step by step | Haan |
| [07_PROBLEMS.md](07_PROBLEMS.md) | Jo cheezein atakti hain | Jab atko |

## Sabse aasaan shuruaat

Keys mat banao abhi. Pehle dekho ki tumhare PC pe ek video ban jaata hai ya nahi:

```
cd skills/blender-block-animation/kit
python run.py doctor
python run.py all
```

Video `out/film.mp4` mein milega. Yeh chal gaya, toh baaki sab bhi chalega.

Kahin samajh na aaye: is folder mein Claude Code kholo aur likho **"guide folder padho aur mujhe step by step setup karwao"**.
