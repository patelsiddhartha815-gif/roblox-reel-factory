# Kya-kya chahiye

## PC

| Cheez | Kam se kam | Humare paas |
|---|---|---|
| Windows | 10 ya 11 | 11 |
| Graphics card | NVIDIA, 6 GB | RTX 3050 laptop, 6 GB |
| RAM | 16 GB | 16 GB |
| Khaali jagah | 60 GB | Rendered pictures bahut jagah lete hain |

Render ke time laptop **charger pe** rakho. Battery pe 5 guna slow chalta hai. Mac aur Linux pe test nahi kiya hai, aur automation wala hissa sirf Windows ke liye hai.

## Software (sab free)

| Software | Kahan se | Kis liye |
|---|---|---|
| Python 3.12 ya naya | python.org ("Add to PATH" tick karo) | Saare scripts |
| Python 3.11 | python.org | Sirf voice ke liye |
| Blender 5.x | blender.org | Animation |
| ffmpeg | ffmpeg.org | Video aur sound |
| Git | git-scm.com | `.sh` files bhi isi se chalti hain |
| Claude Code | claude.com/claude-code | Poora kaam karne wala |

Check: terminal mein `python --version`, `ffmpeg -version` aur `git --version` teeno jawab dene chahiye.

Blender kisi aur jagah hai? Environment variable `BLENDER` mein `blender.exe` ka poora path daal do.

## Accounts

| Account | Kharcha | Kis liye |
|---|---|---|
| Claude (paid plan) | Paid, price unki site pe dekho | Claude Code chalane ke liye |
| Instagram **Professional** account + Facebook Page | Free | Auto-post |
| Meta Developer account | Free | Instagram token |
| YouTube channel | Free | Shorts |
| Google Cloud project | Free (card nahi chahiye) | YouTube login |

Voice, render aur posting ka alag se koi paisa nahi lagta.

## Install

```
python -m pip install -r requirements.txt
python setup.py
```

`setup.py` folder, brand, Instagram aur YouTube ka naam poochega. Folder ke naam mein **space mat rakhna**. Neeche `D:\reels` likha hai, wahan apna folder samajhna.

## Voice ka setup (ek baar)

Voice ke liye alag Python chahiye, kyunki uske packages purane version maangte hain:

```
cd D:\reels\apps\voice-local
py -3.11 -m venv env
env\Scripts\python -m pip install torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cu124
env\Scripts\python -m pip install -r <repo folder>\requirements-voice.txt
```

Pehli baar chalane pe voice model apne aap download hota hai (kuch GB).

Narrator "Sam" ki awaaz `apps/qwen-tts/cb/ref_tense.wav` mein hai. Yeh AI se banayi hui awaaz hai, kisi asli insaan ki nahi. Apni awaaz chahiye toh apni 12 second ki saaf recording isi naam se rakh do.
