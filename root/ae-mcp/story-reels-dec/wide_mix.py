"""wide_mix.py: the sound of the finished stories again with free-licence music (Kevin MacLeod, CC BY) for long videos -> assets/<id>_wide.wav; the old mixes stay as they are"""
import json,os,shutil,subprocess,sys; I='{ROOT}/refs/incompetech/'; A='assets/'
S=dict(cp=('Sneaky_Snitch',0),jg=('Scheming_Weasel_faster_version',0),bk=('Investigations',0),dd=('Carefree',0),cl=('Touching_Moments_Two_-_Higher',2),bx=('Heartwarming',0),sg=('Monkeys_Spinning_Monkeys',0),cq=('Carefree',30),fr=('Investigations',20),wd=('Gymnopedie_No_1',2),hi=('At_Rest',5),ny=('Touching_Moments_Two_-_Higher',30))
for k,(f,t) in S.items():
    o=f'{A}{k}_wide.wav'
    if os.path.exists(o): continue
    shutil.copyfile(f'{A}{k}_mix2.wav',f'{A}{k}_keep.wav'); code=f"import sys,json; sys.argv=['mix','audio']; import song27; D=json.load(open('analysis/tl_{k}.json'))['dur']; song27.use('{I}{f}.mp3',D,start={t},dark_start={t+15}); import mix2,mixd; mixd.X2=mix2; _m=mix2.music; mix2.music=lambda *a:_m(*a)*.52; exec(open('mix_{k}.py',encoding='utf-8').read())"
    r=subprocess.run([sys.executable,'-X','utf8','-c',code],capture_output=True,text=True,encoding='utf-8'); print(k,f,r.stdout[:110].replace('\n',' '),r.stderr[-160:] if r.returncode else '',flush=True)
    shutil.move(f'{A}{k}_mix2.wav',o) if r.returncode==0 else 0; shutil.move(f'{A}{k}_keep.wav',f'{A}{k}_mix2.wav')
for k in('fp','gl'): os.path.exists(f'{A}{k}_wide.wav') or shutil.copyfile(f'{A}{k}_mix2.wav',f'{A}{k}_wide.wav')
print('WMEND')
