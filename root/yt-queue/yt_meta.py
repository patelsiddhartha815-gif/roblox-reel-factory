"""yt_meta.py: builds YouTube Shorts title / long description / tags for a {BRAND} reel.
Limits (YouTube): title 100 chars, description 5000 bytes (no < >), tags 500 chars total,
more than 60 hashtags = YouTube ignores all of them, first 3 hashtags show above the title.
The description is real content (hook, CTA, full story, series info, episode list, FAQ, credits),
not a raw keyword list, so it stays within YouTube's spam/keyword-stuffing rules."""
import os,re
SCR=r'{ROOT}\ae-mcp\story-reels-dec\scripts'
MAP={'block_flat':'fp','block_glow':'gl','block_chair':'cq','block_smile':'sg','block_hide':'hi','block_midnight':'ny','block_words':'wd','block_box':'bx','block_cloud':'cl','block_fear':'fr','block_dream':'dd','block_jealous':'jg','block_copy':'cp','sky-rope':'rp','block_stare':'bk','broken-promise':'cr','minute-late':'lt','white-hill':'wh','roblox_hug':'hg','minecraft_smaller':'gw','worry-hair':'wy','guilty-heavy':'gy','bump-heads':'bu','hold-breath':'br','laugh-younger':'lg','turn-into-food':'et','one-more-sneeze':'sz','long-arm':'am','christmas-present':'xm','big-head':'bh','stone':'st','fall-up':'fu','eleven-chairs':'ec','every-lie':'rb1','goodbye':'rb2','streetlight':'rb3','the-number':'nu','tomorrows-mail':'ml',
     'the-balloon':'bl','birthday-candles':'cd','the-shadow':'sd','kindness-flowers':'fl','the-moon':'mo',
     'ice-cream':'ic','mirror-twin':'mr','phone-box':'ph','noon-freeze':'nn','first-snow':'sn',
     'gray-block-part-2':'mc1','biscuit':'mc2','villager-name':'mc3','hardcore':'mc4',
     'tooth-wish':'tw','gold-window':'wn','rain-prints':'rn','door-name':'dr','three-knocks':'kn',
     'times-zero':'zr','goldfish-no':'fi','population-sign':'ps','argument':'ar','one-minute':'dg','second-zero':'zs','the-photo':'pt'}
DESC_MAX=4900; TAGS_MAX=490
def script_id(master):
    b=os.path.basename(master).lower()
    for k,v in MAP.items():
        if k in b: return v
def story(master):
    sid=script_id(master)
    p=os.path.join(SCR,f'{sid}.txt') if sid else None
    return [l.strip() for l in open(p,encoding='utf-8')] if p and os.path.exists(p) else []
def episodes(exclude):
    out=[]
    for f in sorted(os.listdir(SCR)):
        if not f.endswith('.txt') or f[:-4]==exclude: continue
        l=open(os.path.join(SCR,f),encoding='utf-8').readline().strip()
        if l: out.append(l)
    return out
def _clean(s): return s.replace('<','').replace('>','')
def build(master,caption_path):
    cap=[l.rstrip() for l in open(caption_path,encoding='utf-8').read().strip().splitlines()]
    mc='minecraft' in os.path.basename(master).lower()
    game='Minecraft' if mc else 'Roblox'
    hook=cap[0].strip()
    title=hook if len(hook)<=91 else hook[:88].rstrip()+'...'
    title=title+' #Shorts'
    body=[l for l in cap[1:] if l.strip() and '?' not in l and not l.strip().startswith('#') and not l.lower().startswith('song:')]
    lines=story(master); sid=script_id(master)
    own=next((l for l in cap if l.startswith('🎵') and 'Kevin MacLeod' in l),None); body=[l for l in body if l!=own]      # 1 Jan 2027: a reel with its own song keeps that song's credit (CC BY needs it)
    if mc:
        tags_base=['minecraft','minecraft story','minecraft horror','minecraft creepypasta','minecraft animation','minecraft shorts',
                   'scary minecraft','minecraft myth','creepypasta','horror story','scary story','plot twist','gaming story',
                   'minecraft lore','animated story','short horror','shorts','minecraft scary','creepy','storytime']
        hs=['#shorts','#minecraft','#minecraftstory','#minecrafthorror','#creepypasta','#minecraftanimation','#scarystories',
            '#horrorstory','#plottwist','#minecraftshorts','#gaming','#storytime','#creepy','#minecraftmyth','#animation','#viral','#fyp','#trending']
        series=("This is a Minecraft horror story told in under a minute: a voxel creepypasta about a world that should be "
                "empty, and the things that show up in it anyway. Every episode is animated in a blocky, Minecraft-style world "
                "with an original voice-over, real sound design and one twist you won't see coming.")
    else:
        tags_base=['roblox','roblox story','roblox animation','roblox shorts','in this town','roblox studio','sad roblox story',
                   'roblox plot twist','roblox sad story','roblox edit','plot twist','sad story','emotional story','story time',
                   'animated story','short story','wholesome','creepy story','mini movie','shorts']
        hs=['#shorts','#roblox','#robloxstory','#inthistown','#robloxanimation','#robloxshorts','#plottwist','#sadstory',
            '#storytime','#robloxedit','#robloxstudio','#emotional','#animation','#wholesome','#gaming','#viral','#fyp','#trending']
        series=("\"In this town\" is a Roblox story series. Every episode starts with one strange rule that everybody in the town "
                "lives by, and then that rule turns on someone it shouldn't. Some episodes are sad and wholesome, some are creepy, "
                "and every single one ends on a twist. Everything is animated in Roblox Studio inside our own city, with an "
                "original voice-over, real sound effects and music.")
    if 'block_' in os.path.basename(master).lower():      # 28 Dec 2026: these are made in Blender, not in Roblox Studio: say so
        tags_base=[t for t in tags_base if t!='roblox studio']+['blender animation','staring contest'][:2 if sid=='bk' else 1]; hs=[h if h!='#robloxstudio' else '#blender' for h in hs]
        series=series.replace('is a Roblox story series','is a Roblox style story series').replace('Everything is animated in Roblox Studio inside our own city','This one is animated in Blender with our own characters and sets')
    q=next((l for l in cap if '?' in l),'What would you do? Tell me in the comments.')
    D=[hook,'']+body+['',
       '💬 '+q.strip()+('' if 'comment' in q.lower() else ' Comment your answer.')+' I read every one.',
       '🔔 Subscribe for new short stories every week.','',
       '📖 THE FULL STORY','']+lines+['',
       '🏙️ ABOUT THIS SERIES',series,'',
       'New episodes go up every week. If this one got you, the next one will too: hit subscribe and turn on notifications so you catch the twist first.','',
       f'❓ FAQ',
       f'Is this a real {game} game? No, it is an original animated short story made with {game}-style visuals. The characters and the story are original.',
       'Is there a part 2? Comment "part 2" and the most requested stories get a sequel.',
       f'How is it made? Animated scene by scene, voiced, scored and edited by {BRAND}, a video editing and motion studio.','',
       '👀 WHO THIS IS FOR',
       ("If you love Minecraft horror, creepypasta, scary gaming stories and short mysteries with a twist ending, this channel is for you. "
        "Every story is short enough to watch in one breath, safe to watch, and built around one creepy idea that keeps getting worse." if mc else
        "If you love Roblox stories, sad Roblox stories with a plot twist, emotional short films, wholesome stories and creepy stories that "
        "are still safe to watch, this channel is for you. Every story is short enough to watch in one breath and ends on a twist."),'',
       '📅 UPLOAD SCHEDULE','A new short every two days. Turn on notifications so you never miss the next twist.','',
       '💡 SUGGEST THE NEXT STORY',
       ('Comment the creepiest thing that could happen in a Minecraft world, and the best idea could become the next episode.' if mc else
        'Comment one strange rule for the town, and the best idea could become the next episode.'),'',
       '🤝 SHARE IT','Send this to a friend who needs to see the twist. Sharing is the best way to help a small channel grow.','',
       '🎬 MORE STORIES FROM THE SERIES']
    eps=episodes(sid)
    credits=['',own or '🎵 Song: TEMPOREX - Numbers',f'🎮 Animated by {BRAND} ({IG_HANDLE} on Instagram).',
             f'Not affiliated with or endorsed by {"Mojang or Microsoft" if mc else "Roblox Corporation"}.','',' '.join(hs)]
    base=D; tail=credits
    def size(x): return len(_clean('\n'.join(x)).encode('utf-8'))
    out=list(base)
    for e in eps:                                   # fill the episode list until we reach the limit
        if size(out+['• '+e]+tail)>DESC_MAX: break
        out.append('• '+e)
    desc=_clean('\n'.join(out+tail))
    if len(desc.encode('utf-8'))>5000: desc=desc.encode('utf-8')[:4990].decode('utf-8','ignore')
    tags=[]; n=0
    for t in tags_base+[w.lstrip('#') for w in hs if w.lstrip('#') not in tags_base]:
        c=len(t)+(2 if ' ' in t else 0)+1
        if n+c>TAGS_MAX: break
        if t not in tags: tags.append(t); n+=c
    return title[:100],desc,tags
if __name__=='__main__':
    import sys;sys.stdout.reconfigure(encoding='utf-8')
    t,d,g=build(sys.argv[1],sys.argv[2])
    print('TITLE',len(t),t);print('DESC bytes',len(d.encode('utf-8')),'chars',len(d));print('TAGS',len(g),sum(len(x)+(2 if ' ' in x else 0)+1 for x in g));print('HASHTAGS',d.count('#'));print('-----');print(d[:1800])
