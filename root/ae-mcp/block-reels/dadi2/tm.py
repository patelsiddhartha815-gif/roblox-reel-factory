"""voice-local python tm.py [tempo]: Sam's takes (sam/dg/picks.json) cut into the shots, dance on the beat -> sound/speech.wav, work/cuts.json, work/k.json (song grid offset), work/t0.json. Without takes: rough times."""
import json,os,sys,subprocess,wave,numpy as np,story
Q='{ROOT}/apps/qwen-tts/'; T0_=float(sys.argv[1]) if len(sys.argv)>1 else 1.0; T=T0_; tx=' '.join(open('{ROOT}/ae-mcp/story-reels-dec/scripts/dg.txt',encoding='utf-8').read().split()).split(); SR=48000; pk=Q+'sam/dg/picks.json'; seg=[]; n=0; N=[t[2] for t in story.TALK+story.TAIL]; assert sum(N)==len(tx),(sum(N),len(tx))
if os.path.exists(pk):
    import soundfile as sf
    pc=json.load(open(pk)); fl=[(p,i) for p in range(len(pc)) for i in range(len(pc[str(p)]['w']))]; assert len(fl)==len(tx)
    for m in N:
        p,i=fl[n]; e=fl[n+m-1][1]; q=pc[str(p)]; y,sr=sf.read(Q+q['f']); w=q['w']; T=max(.84,min(T0_,205/(60*m/(w[e][2]-w[i][1])))); lo=max((w[i-1][2]+w[i][1])/2 if i else 0,w[i][1]-.10); hi=min((w[e][2]+w[e+1][1])/2 if e+1<len(w) else len(y)/sr,w[e][2]+.22); z=y[int(lo*sr):int(hi*sr)].copy(); k=int(.006*sr); z[:k]*=np.linspace(0,1,k); z[-k:]*=np.linspace(1,0,k); sf.write('sound/_t.wav',z,sr,subtype='FLOAT')
        subprocess.run(['ffmpeg','-v','error','-y','-i','sound/_t.wav','-af',f'aresample=48000,rubberband=tempo={T}:pitchq=quality:transients=crisp','-c:a','pcm_f32le','sound/_u.wav'],check=True); u=sf.read('sound/_u.wav')[0]; seg.append((u,[[a,(b-lo)/T,(c-b)/T] for a,b,c in w[i:e+1]])); n+=m
else:
    for m in N: seg.append((None,[[w,.08+j*.33,.28] for j,w in enumerate(tx[n:n+m])])); n+=m
C=[]; a=0; V=[]
def add(st,b,words,text): C.append(dict(i=len(C)+1,a=a,b=b,who='Narrator',set=st,words=words,text=text))
k=0
for f,st,m,pad in story.TALK: u,w=seg[k]; b=a+round((w[-1][1]+w[-1][2]+pad)*30); V.append((a/30,u)); add(st,b,[[q[0],round(q[1],3),round(q[2],3)] for q in w],' '.join(q[0] for q in w)); a=b; k+=1
KF=a-round(8*story.P*30); g=lambda e:KF+round(e*story.P*30)
for f,st,e in story.DANCE: add(st,g(e),[],''); a=g(e)
u,w=seg[k]; V.append((a/30+.25,u)); b=a+round((w[-1][1]+w[-1][2]+.25+.12)*30); add('sq_dark',b,[[q[0],round(q[1]+.25,3),round(q[2],3)] for q in w],' '.join(q[0] for q in w)); a=b; k+=1
u,w=seg[k]; V.append((a/30,u)); end=a/30+w[-1][1]+w[-1][2]; e=int(np.ceil(((end+.35)*30-KF)/30/story.P)); b=g(e)+13; add('sq_dark',b,[[q[0],round(q[1],3),round(q[2],3)] for q in w],' '.join(q[0] for q in w)); a=b
os.makedirs('work',exist_ok=True); json.dump(C,open('work/cuts.json','w'),indent=1); json.dump(dict(K=KF,end=e),open('work/k.json','w')); json.dump(dict(T0=KF/30),open('work/t0.json','w')); y=np.zeros(a*1600)
for t,u in V:
    if u is not None: i=int(t*SR); y[i:i+len(u)]+=u[:len(y)-i]
np.save('sound/voice.npy',y); f=wave.open('sound/speech.wav','w'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y*.8,-1,1)*32767+np.random.default_rng(1).normal(0,3,len(y))).astype('<i2').tobytes()); f.close()
sp=sum(q[2] for c in C for q in c['words']); print(a,'frames',round(a/30,2),'s K',KF,'end beat',e,[(c['i'],c['a']) for c in C]); print('words a minute while speaking',round(60*len(tx)/sum(c['words'][-1][1]+c['words'][-1][2]-c['words'][0][1] for c in C if c['words'])))
