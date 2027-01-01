"""env python direct.py gen|build <id>. Directed voice: scripts/<id>.dir.json = one entry per script line:
[{"pre":gap before (s),"segs":[{"t":text,"v":"n|mum|phone|whisper","ex":,"cfg":,"te":,"tempo":,"gap":}]}]
gen (GPU, voice-local env): best take per segment -> vo/<id>_seg/. build: tempo/pitch/whisper + timed gaps -> assets/<id>_vo_<voice>.wav stems, analysis/tl_<id>.json"""
import os,sys,json,re,subprocess,numpy as np,soundfile as sf
R='{ROOT}/ae-mcp/story-reels-dec/'; mode,k=sys.argv[1:3]; D=json.load(open(R+f'scripts/{k}.dir.json',encoding='utf-8')); L=[l.strip() for l in open(R+f'scripts/{k}.txt',encoding='utf-8') if l.strip()]
assert [' '.join(s['t'] for s in d['segs']) for d in D]==L,'dir.json text differs from script'
G=R+f'vo/{k}_seg/'; os.makedirs(G,exist_ok=True)
if mode=='gen':
    src=open('{ROOT}/apps/voice-local/say.py',encoding='utf-8').read().split('OUT=[]')[0]; exec(src.replace("k=sys.argv[1]; TK=int(sys.argv[2]) if len(sys.argv)>2 else 4;","k=sys.argv[2]; TK=5;"))
    N.update({'30':'thirty','11':'eleven','12':'twelve','13':'thirteen','14':'fourteen','15':'fifteen','16':'sixteen','17':'seventeen','18':'eighteen','19':'nineteen','20':'twenty','50':'fifty','60':'sixty','80':'eighty','0':'zero','1':'one','900':'ninehundred','4000':'fourthousand','1000000':'onemillion','200':'twohundred','201':'twohundredandone','202':'twohundredandtwo','x0':'timeszero','99':'ninetynine','90':'ninety','70':'seventy','40':'forty'})
    only=set(sys.argv[3].split(',')) if len(sys.argv)>3 else None
    for i,d in enumerate(D):
        for j,s in enumerate(d['segs']):
            if only and f'{i}.{j}' not in only: continue
            if os.environ.get('RESUME') and os.path.exists(G+f'{i}_{j}.json'): continue
            t=s['t']; best=None
            for q in range(14):
                if q>=int(os.environ.get('TAKES','6')) and best and best[0][0]==0: break
                torch.manual_seed(1000*i+100*j+q+s.get('seed',11)); y=trim(m.generate(t.replace('"','').replace('...',','),exaggeration=s.get('ex',.7),cfg_weight=s.get('cfg',.35),temperature=s.get('te',.8)).cpu().numpy()[0]); sec=len(y)/SR
                if sec<.3: continue
                ms=misses(t,heard(y))
                try: tm,sc=align(y,t.split())
                except RuntimeError: continue
                v=float(12*np.std(np.log2(librosa.yin(y,fmin=70,fmax=330,sr=SR)))); pace=len(norm(t))/sec; key=(ms,0 if 6<pace<20 else 1,-(v*.45+sc*6))
                if best is None or key<best[0]: best=(key,y,tm)
            key,y,tm=best; sf.write(G+f'{i}_{j}.wav',y*(.07/np.sqrt((y**2)[np.abs(y)>.01].mean())),SR,subtype='FLOAT'); json.dump(tm,open(G+f'{i}_{j}.json','w')); print(i,j,'miss',key[0],'%.1fs score %.1f'%(len(y)/SR,-key[2]),t,flush=True)
    print('GEN DONE'); sys.exit()
from scipy.signal import lfilter; from scipy.linalg import solve_toeplitz
SR=48000
def whisper(y):
    n=1440; h=360; w=np.hanning(n); o=np.zeros(len(y)+n); g=np.random.default_rng(3); p=56
    for a in range(0,len(y)-n,h):
        f=y[a:a+n]*w; r=np.correlate(f,f,'full')[n-1:n+p]
        if r[0]<1e-6: continue
        r[0]*=1.0005; c=solve_toeplitz(r[:p],r[1:p+1]); e=lfilter(np.r_[1,-c],[1],f); x=lfilter([1],np.r_[1,-c],g.normal(size=n)*np.sqrt((e**2).mean())); x*=np.sqrt((f**2).mean()/((x**2).mean()+1e-12)); o[a:a+n]+=x*w
    o=o[:len(y)]; return np.diff(o,prepend=0)*2.2+o*.35
t=D[0].get('pre',.35); stems={}; S=[]; t0=0
for i,d in enumerate(D):
    if i: t+=d.get('pre',.28)
    W=[]
    for j,s in enumerate(d['segs']):
        tp=s.get('tempo',1.1); st={'mum':3.6,'phone':3.6,'whisper':-1.5}.get(s['v'],0)+s.get('st',0); f=G+f'{i}_{j}.wav'; o=G+f'{i}_{j}_p.wav'
        subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-af',f'aresample=48000,rubberband=tempo={tp}:pitch={2**(st/12):.5f}:pitchq=quality:transients=crisp','-c:a','pcm_f32le',o],check=True); y=sf.read(o)[0]
        if s['v']=='whisper': y=whisper(y)
        y=y*(.1/np.sqrt((y**2)[np.abs(y)>.01].mean()))*10**(s.get('db',0)/20); r=240; y[:r]*=np.linspace(0,1,r); y[-r:]*=np.linspace(1,0,r); stems.setdefault(s['v'],[]).append((t,y))
        W+=[{'w':x,'s':round(t+a/tp,3),'e':round(t+b/tp,3)} for x,(a,b) in zip(s['t'].split(),json.load(open(G+f'{i}_{j}.json')))]; t+=len(y)/SR+(s.get('gap',.12) if j<len(d['segs'])-1 else 0)
    S.append({'i':i,'text':L[i],'s':W[0]['s'],'e':W[-1]['e'],'words':W,'pre':d.get('pre',.28)})
T=round(t+D[-1].get('tail',1.6),3)
for i,s in enumerate(S): s['shot_s']=0 if i==0 else round(max(S[i-1]['e']+.02,s['s']-max(.12,s['pre']-.1)),3)
for i,s in enumerate(S): s['shot_e']=S[i+1]['shot_s'] if i+1<len(S) else T
for v,x in stems.items():
    o=np.zeros(int(T*SR)+SR,np.float32)
    for a,y in x: a=int(a*SR); o[a:a+len(y)]+=y
    sf.write(R+f'assets/{k}_vo_{v}.wav',o[:int(T*SR)],SR,subtype='FLOAT')
json.dump({'dur':T,'sentences':S},open(R+f'analysis/tl_{k}.json','w')); print(k,'dur',T,'words',sum(len(s['words']) for s in S)); print(' '.join('%.1f'%s['shot_s'] for s in S))
