# Instagram ka token

Yeh Meta ka official tareeka hai. Password kahin nahi dena padta. 20-30 minute lagte hain, aur sirf ek baar karna hai.

Meta apne menu ke naam badalta rehta hai. Button ka naam thoda alag ho toh milta-julta dhoondo.

## Step 1: Account taiyaar karo

1. Instagram app > Settings > Account type > **Professional account** (Creator ya Business).
2. Ek Facebook Page banao.
3. Page ki settings mein us Page ko apne Instagram se jodo.

## Step 2: Meta app banao

1. https://developers.facebook.com/apps kholo > **Create app**.
2. Use case mein Instagram wala chuno: **"Manage messaging & content on Instagram"**.
3. Apna business portfolio chuno (nahi hai toh wahin ban jaata hai).
4. Yeh permissions add karo:
   - `instagram_basic`
   - `instagram_content_publish` (post karne ke liye)
   - `instagram_manage_insights` (views dekhne ke liye)
   - `instagram_manage_comments` (comments padhne ke liye)
   - `pages_show_list`, `pages_read_engagement`, `business_management`

## Step 3: Kabhi expire na hone wala token

Normal token kuch time baad band ho jaata hai. Isliye **System user** ka token lo:

1. https://business.facebook.com/settings > **Users > System users** > Add (role: Admin).
2. **Assign assets**: apna app, Facebook Page aur Instagram account, teeno do.
3. **Generate token** > apna app chuno > expiry **Never** > upar wali permissions tick karo.
4. Token copy karo. Yeh dobara nahi dikhta.

## Step 4: Instagram user ID

https://developers.facebook.com/tools/explorer mein apna token daal ke yeh chalao:

```
me/accounts?fields=name,instagram_business_account
```

`instagram_business_account` ke andar jo `id` hai, woh tumhara `ig_user_id` hai.

## Step 5: File mein rakho

`config/ig.example.json` ko copy karke yahan rakho: `C:\Users\<tumhara naam>\.polyframe\ig.json`

```json
{"token": "TUMHARA_TOKEN", "ig_user_id": "TUMHARI_ID", "host": "graph.facebook.com"}
```

**Yeh token password jaisa hai.** Kisi ko mat bhejo, GitHub pe mat daalo, screenshot mein mat dikhao.

## Step 6: Check

```
cd C:\Users\<tumhara naam>\.claude\skills\polyframe-social\scripts
python ig_api.py whoami
python ig_api.py limit
```

Tumhara naam aur followers dikhe toh ho gaya.
