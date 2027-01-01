# Automation lagana

**Pehle ek reel haath se post karke dekho.** Woh sahi gayi tabhi yeh karo.

## Kya-kya apne aap chalta hai

| Windows task | Kab | Kya karta hai |
|---|---|---|
| reel queue | Har 15 minute | `ig-queue/queue.json` ki reels ko time pe Instagram pe daalta hai |
| YT daily | Raat 23:30 | Agle din ke 2 Shorts upload karta hai (13:00 aur 19:30) |

On karne ke liye:

```
python setup.py --root D:/reels --brand "TUMHARA BRAND" --ig @tumhara_naam --yt "Tumhara Channel" --tasks
```

Files dobara nahi likhi jaati, sirf tasks bante hain. Dekhne ya band karne ke liye Windows ka **Task Scheduler** kholo.

## Instagram queue mein reel daalna

```
cd D:\reels\ig-queue
python add.py meri-reel D:/reels/video.mp4 D:/reels/caption.txt 1500 "2027-01-20 12:00"
```

- `1500` = cover picture kis time se lena hai (millisecond).
- Time sirf 12:00, 14:00 ya 19:00. Din mein 3 reels max.
- Caption mein **exactly 5 hashtags**.
- Har reel sirf ek baar post hoti hai, PC restart ho jaaye tab bhi.

Turant rokna ho: `ig-queue` folder mein `STOP` naam ki khaali file bana do.

## YouTube kaise chunta hai

`yt_daily.py` Instagram pe jo reels achhi chali, unhe YouTube pe daalta hai.

- Naam `trend-` se shuru hota hai toh YouTube pe **nahi** jaati (trending gaano pe copyright claim aata hai).
- Sirf YouTube wali story: `yt-queue/stories.json` mein `[{"name": "...", "master": "...", "caption": "..."}]`.
- Pehle dekhna ho: `python yt_daily.py --dry` (kuch upload nahi hota).

Apni reels ke naam `yt_meta.py` ke `MAP` mein add karo, warna description mein story nahi aayegi.

## Roz nayi reel banwana

Posting Python karta hai. **Nayi reel banana Claude ka kaam hai.** Claude Code mein roz yeh bolo, ya scheduled task bana do:

> `block-reels/BLOCK.md` aur `docs/STORY_RULES_FULL.md` padho. Ek nayi story banao, render karo, check karo aur mujhe dikhao. Mere haan bolne ke baad queue mein daalo.

## PC on rehna chahiye

PC band ya sleep mein hoga toh post nahi hogi. Jagaye rakhne ke liye:

```
python D:\reels\tools\keepawake.py "2027-02-28 23:59"
```

## Jagah khaali karna

`python D:\reels\tools\clean_posted.py` un files ki list deta hai jo post ho chuki hain. `--go` lagane pe **hamesha ke liye delete** karta hai, toh pehle list dekho.
