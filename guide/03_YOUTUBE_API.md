# YouTube ka login

20 minute, ek baar. Card nahi chahiye.

## Step 1: Google Cloud project

1. https://console.cloud.google.com kholo, usi Google account se jiska YouTube channel hai.
2. Upar **New project** > koi bhi naam.
3. **APIs & Services > Library** mein yeh do on karo:
   - **YouTube Data API v3** (upload)
   - **YouTube Analytics API** (kaun dekh raha hai)

## Step 2: Consent screen

1. **Google Auth Platform** (ya "OAuth consent screen") > app ka naam aur apna email.
2. Audience: **External**.
3. **Test users** mein apna hi Gmail daalo.

## Step 3: Client file

1. **Clients > Create client** > type **Desktop app**.
2. JSON download karo.
3. Naam badal ke yahan rakho: `D:\reels\yt-queue\client_secret.json`

## Step 4: Sign in

```
cd D:\reels\yt-queue
python yt_oauth.py
```

Browser khulega. Sign in karo, permissions allow karo. "Google hasn't verified this app" aaye toh **Advanced > Go to (app)**. Yeh tumhara apna app hai.

Login `C:\Users\<tumhara naam>\.polyframe\yt.json` mein save hota hai. Isko bhi kisi ko mat bhejo.

## Yeh 3 baatein yaad rakho

- **7 din wali dikkat:** app "Testing" mode mein hai toh login 7 din mein expire hota hai, phir `yt_oauth.py` dobara chalao. Audience page pe **Publish app** karne se yeh 7 din ki limit hat jaati hai.
- **Video private reh jaaye:** Google naye projects ke upload ko kabhi-kabhi private pe lock karta hai jab tak unka audit form na bharo. Isliye pehla video upload karke zaroor check karo ki public hua.
- **Limit:** roz 10,000 units free milte hain. Do Shorts ke liye kaafi hai.

## Check

```
python chan.py
python views.py
```
