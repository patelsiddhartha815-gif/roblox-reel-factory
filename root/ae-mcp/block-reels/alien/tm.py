"""voice-local python tm.py [tempo]: Sam's takes cut into the shots -> speech.wav, voice.npy, cuts.json; the landing line starts after the fall"""
import json,os,sys,subprocess,wave,numpy as np,story
Q='{ROOT}/apps/qwen-tts/'; T=float(sys.argv[1]) if len(sys.argv)>1 else 1.0; tx=open('{ROOT}/ae-mcp/story-reels-dec/scripts/al.txt',encoding='utf-8').read().split(); SR=48000; pk=Q+'sam/al/picks.json'; C=[];a=0;n=0;V=[]; LEAD={0:.10,3:.50}
have=os.path.exists(pk)
if have: import soundfile as sf; pc=json.load(open(pk)); fl=[(p,i) for p in range(len(pc)) for i in range(len(pc[str(p)]['w']))]; assert len(fl)==len(tx)
for k,((f,st,m,pad),L) in enumerate(zip(story.TALK,story.LINES)):
    ld=LEAD.get(k,0); u=None
    if have:
        p,i=fl[n]; e=fl[n+m-1][1]; q=pc[str(p)]; y,sr=sf.read(Q+q['f']); w=q['w']; lo=max((w[i-1][2]+w[i][1])/2 if i else 0,w[i][1]-.10); hi=min((w[e][2]+w[e+1][1])/2 if e+1<len(w) else len(y)/sr,w[e][2]+.22); z=y[int(lo*sr):int(hi*sr)].copy(); j=int(.006*sr); z[:j]*=np.linspace(0,1,j); z[-j:]*=np.linspace(1,0,j); t=max(.84,min(T,200/(60*m/(w[e][2]-w[i][1])))); sf.write('sound/_t.wav',z,sr,subtype='FLOAT'); subprocess.run(['ffmpeg','-v','error','-y','-i','sound/_t.wav','-af',f'aresample=48000,rubberband=tempo={t}:pitchq=quality:transients=crisp','-c:a','pcm_f32le','sound/_u.wav'],check=True); u=sf.read('sound/_u.wav')[0]; W=[[x,(b-lo)/t+ld,(c-b)/t] for x,b,c in w[i:e+1]]
    else: W=[[x,.08+ld+j*.33,.28] for j,x in enumerate(tx[n:n+m])]
    n+=m; V.append((a/30+ld,u)); b=a+round((W[-1][1]+W[-1][2]+pad)*30); C.append(dict(i=k+1,a=a,b=b,who=L['who'],set=st,words=[[q[0],round(q[1],3),round(q[2],3)] for q in W],text=' '.join(q[0] for q in W))); a=b
os.makedirs('work',exist_ok=True); json.dump(C,open('work/cuts.json','w'),indent=1); json.dump(dict(T0=0),open('work/t0.json','w')); y=np.zeros(a*1600)
for t,u in V:
    if u is not None: i=int(t*SR); y[i:i+len(u)]+=u[:len(y)-i]
np.save('sound/voice.npy',y); f=wave.open('sound/speech.wav','w'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y*.8,-1,1)*32767+np.random.default_rng(1).normal(0,3,len(y))).astype('<i2').tobytes()); f.close(); print(a,'frames',round(a/30,2),'s',[(c['a'],round(60*len(c['words'])/(c['words'][-1][1]+c['words'][-1][2]-c['words'][0][1]))) for c in C])
