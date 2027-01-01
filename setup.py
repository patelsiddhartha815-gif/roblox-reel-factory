"""setup.py: puts everything in place on a new Windows PC.
  python setup.py                                       asks for the folder and your names
  python setup.py --root D:/reels --brand "MY BRAND" --ig @myname --yt "My Channel"
  python setup.py ... --tasks                           also makes the Windows tasks (automatic posting). Do this LAST, when one manual post has worked.
  python setup.py ... --skills C:/some/folder           other folder for the Claude Code skills (default: ~/.claude/skills)
Files that are already there are never overwritten (use --force for that)."""
import os,re,sys,shutil,argparse,subprocess
H=os.path.dirname(os.path.abspath(__file__)); TXT=('.py','.md','.cmd','.ps1','.sh','.json','.txt','.csv','.mjs')
p=argparse.ArgumentParser()
for a in('root','brand','ig','yt'): p.add_argument('--'+a)
p.add_argument('--skills',default=os.path.join(os.path.expanduser('~'),'.claude','skills')); p.add_argument('--tasks',action='store_true'); p.add_argument('--force',action='store_true'); a=p.parse_args()
ask=lambda v,q,d:v or input(f'{q} [{d}]: ').strip() or d
root=os.path.abspath(ask(a.root,'Folder for everything (needs about 60 GB free)','D:/reels')); brand=ask(a.brand,'Your brand name','MY BRAND'); ig=ask(a.ig,'Instagram name','@myname'); yt=ask(a.yt,'YouTube channel name','My Channel'); home=os.path.expanduser('~')
ig='@'+ig.lstrip('@')
if ' ' in root: sys.exit('Please take a folder without spaces in its name.')
def fill(t,cmd):
    for k,v in(('ROOT',root),('HOME',home),('PYTHON',sys.executable)):
        b,f=v.replace('/','\\'),v.replace('\\','/')
        t=t.replace('{%s}\\\\'%k,b.replace('\\','\\\\')+'\\\\').replace('{%s}'%k,b if cmd else f)
    return t.replace('{BRAND}',brand).replace('{IG_HANDLE}',ig).replace('{YT_CHANNEL}',yt)
n=s=0
def copy(src,dst):
    global n,s
    for r,_,fs in os.walk(src):
        for f in fs:
            x=os.path.join(r,f); y=os.path.join(dst,os.path.relpath(x,src))
            if os.path.exists(y) and not a.force: s+=1; continue
            os.makedirs(os.path.dirname(y),exist_ok=True); n+=1
            if f.lower().endswith(TXT): t=open(x,encoding='utf-8',newline='').read(); open(y,'w',encoding='utf-8',newline='').write(fill(t,f.endswith(('.cmd','.ps1'))))
            else: shutil.copyfile(x,y)
copy(os.path.join(H,'root'),root); copy(os.path.join(H,'skills'),a.skills)
for d in('refs','story-reels-dec/samples','apps/voice-local/hf','apps/qwen-tts/samples','ae-mcp/story-reels-dec/analysis','ae-mcp/story-reels-dec/renders','ae-mcp/story-reels-dec/vo','ae-mcp/story-reels-dec/assets/sfx/fs'): os.makedirs(os.path.join(root,d),exist_ok=True)
os.makedirs(os.path.join(home,'.polyframe'),exist_ok=True)
print(f'{n} files copied, {s} were there already\nfolder : {root}\nskills : {a.skills}\nkeys   : {os.path.join(home,".polyframe")} (ig.json, yt.json: see guide/02 and 03)')
if a.tasks:
    w=os.path.join(os.path.dirname(sys.executable),'pythonw.exe'); q=lambda f,x='':f'"{w}" -X utf8 "{os.path.join(root,f)}" {x}'.strip()
    for name,c,t in((f'{brand} reel queue',q('ig-queue/ig_queue.py'),['/SC','MINUTE','/MO','15']),(f'{brand} YT daily',q('yt-queue/yt_daily.py'),['/SC','DAILY','/ST','23:30'])):
        r=subprocess.run(['schtasks','/Create','/F','/TN',name,'/TR',c,*t],capture_output=True,text=True); print('task',name,'ok' if r.returncode==0 else r.stderr.strip())
