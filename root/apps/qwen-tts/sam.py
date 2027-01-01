"""sam.py gen <id>.. | pick <id> | fit <id> [tempo]  (voice-local env). Sam's voice for a normal reel (the owner, 27 Dec 2026: "Sam sahi hai").
gen (GPU, never beside a Studio render): scripts/<id>.txt in paragraphs, whole paragraphs in one go -> sam/<id>/p<k>_<take>.wav
pick (CPU): words heard, pitch life, word times -> sam/<id>/picks.json.  fit: cuts the narrator lines into vo/<id>_seg + scripts/<id>.dir.json (old ones kept as *_old), then run direct.py build <id>. Other characters keep their own takes."""
import sys,os,re,json,time,glob,shutil; sys.path.append('{ROOT}/tools'); import fullspeed; fullspeed.on(); mode=sys.argv[1]; R='{ROOT}/ae-mcp/story-reels-dec/'
GROUPS={'br':[[0,1],[2,3],[4,5],[6,7,8],[9,10,11],[12,13,14]],'gw':[[0,1],[2,3,4],[5,6],[7,8,9],[10,11,12],[13,14]],'hg':[[0,1],[2,3],[4],[5,6],[7,8,9],[10,11,12],[13,14]]}
STYLE={'br':[.75,.7,.7,.6,.75,.65],'gw':[.75,.7,.7,.7,.75,.65],'hg':[.85,.8,.8,.7,.7,.65,.85]}      # exaggeration per paragraph
def paras(k):
    L=[l.strip() for l in open(R+f'scripts/{k}.txt',encoding='utf-8') if l.strip()]; G=GROUPS.get(k)
    if not G:
        G=[];n=0
        for i,l in enumerate(L):
            if not G or n+len(l.split())>26: G.append([]); n=0
            G[-1].append(i); n+=len(l.split())
    assert sum(G,[])==list(range(len(L))); return [' '.join(L[i] for i in g) for g in G]
if mode=='gen':
    os.environ['HF_HOME']=os.environ['TORCH_HOME']='{ROOT}/apps/voice-local/hf'
    import torch,soundfile as sf; from chatterbox.tts import ChatterboxTTS
    import lowv; m=lowv.load(); print('loaded',flush=True)
    for k in range(int(os.environ.get('TAKES','2'))):
        for id_ in sys.argv[2:]:
            os.makedirs(f'sam/{id_}',exist_ok=True)
            for i,t in enumerate(paras(id_)):
                f=f'sam/{id_}/p{i}_{k}.wav'
                if os.path.exists(f): continue
                ex=(STYLE.get(id_) or [.72]*99)[i]; m.prepare_conditionals('cb/ref_tense.wav',exaggeration=ex); torch.manual_seed(31+100*k+i); a=time.time()
                w=m.generate(t.replace('"','').replace('...',','),exaggeration=ex,cfg_weight=.35 if k%2 else .4,temperature=.8).cpu().numpy()[0]; sf.write(f,w,m.sr); print(f,round(len(w)/m.sr,1),'s in',round(time.time()-a),flush=True)
    print('SAM GEN END'); sys.exit()
import numpy as np,soundfile as sf
id_=sys.argv[2]; P=paras(id_); nz=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
if mode=='pick':
    from alignlib import *; out={}
    for i,t in enumerate(P):
        best=None
        for f in sorted(glob.glob(f'sam/{id_}/p{i}_*.wav')):
            y,sr=sf.read(f); bad=check(y,sr,t.replace('"','')); w=align(y,sr,t.split()); z=librosa.resample(y.astype('float32'),orig_sr=sr,target_sr=16000); p=librosa.yin(z,fmin=65,fmax=400,sr=16000,frame_length=1024); r=librosa.feature.rms(y=z,frame_length=1024,hop_length=256)[0]; n=min(len(p),len(r)); q=12*np.log2(p[:n][r[:n]>r.max()*.12]); sp=float(np.percentile(q,90)-np.percentile(q,10)); sc=float(np.mean([x[2] for x in w])); low=[a for a,x in zip(t.split(),w) if x[2]<.3]
            print(os.path.basename(f),'%.1f s spread %.1f align %.2f'%(len(y)/sr,sp,sc),'diffs',bad,'low',low,flush=True); key=(len(bad),-(sp/8+sc*2))
            if best is None or key<best[0]: best=(key,f,w)
        out[i]=dict(f=best[1],w=[[a,x[0],x[1]] for a,x in zip(t.split(),best[2])]); print('  ->',os.path.basename(best[1]),flush=True)
    json.dump(out,open(f'sam/{id_}/picks.json','w')); sys.exit()
T=float(sys.argv[3]) if len(sys.argv)>3 else 1.0; G=R+f'vo/{id_}_seg/'; dj=R+f'scripts/{id_}.dir.json'
if not os.path.exists(R+f'vo/{id_}_seg_old'):
    shutil.copytree(G,R+f'vo/{id_}_seg_old'); shutil.copyfile(dj,R+f'scripts/{id_}.dir.old.json')
    for f in (f'assets/{id_}_vo_n.wav',f'analysis/tl_{id_}.json',f'assets/{id_}_mix2.wav'):
        if os.path.exists(R+f): shutil.copyfile(R+f,R+f+'.old')
D=json.load(open(R+f'scripts/{id_}.dir.old.json',encoding='utf-8')); K=json.load(open(f'sam/{id_}/picks.json')); A=[(K[str(i)],*sf.read(K[str(i)]['f'])) for i in range(len(P))]
seq=[(p,a) for p in range(len(P)) for a in range(len(A[p][0]['w']))]; pos=0; last=None
for i,d in enumerate(D):
    for j,s in enumerate(d['segs']):
        ws=s['t'].split(); at=seq[pos:pos+len(ws)]; pos+=len(ws); assert [nz(A[p][0]['w'][a][0]) for p,a in at]==[nz(x) for x in ws],(i,j,s['t'])
        if s['v']!='n': s['tempo']=round(min(s.get('tempo',1),1.0),3); last=None; continue
        p,a=at[0]; b=at[-1][1]; assert all(q[0]==p for q in at); w=A[p][0]['w']; y,sr=A[p][1:]
        lo=max((w[a-1][2]+w[a][1])/2 if a else 0,w[a][1]-.10); hi=min((w[b][2]+w[b+1][1])/2 if b+1<len(w) else len(y)/sr,w[b][2]+.25); z=y[int(lo*sr):int(hi*sr)].copy(); f=int(.006*sr); z[:f]*=np.linspace(0,1,f); z[-f:]*=np.linspace(1,0,f)
        z*=.07/np.sqrt((z**2)[np.abs(z)>.01].mean()); sf.write(G+f'{i}_{j}.wav',z,sr,subtype='FLOAT'); json.dump([[max(0,q[1]-lo),q[2]-lo] for q in w[a:b+1]],open(G+f'{i}_{j}.json','w')); s['tempo']=T
        nat=min(.45,max(0,w[a][1]-w[a-1][2]-.2)) if last==(p,a-1) else 0
        if j: d['segs'][j-1]['gap']=round(max(nat,d['segs'][j-1].get('gap') or .1),3)
        elif i: d['pre']=round(max(nat,d['pre']*1.25,.15),3)
        last=(p,b)
json.dump(D,open(dj,'w',encoding='utf-8'),ensure_ascii=False,indent=1); print(id_,'fitted, tempo',T)
