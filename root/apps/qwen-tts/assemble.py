"""python assemble.py <dir ek|cb> picks.json: narrator segments of episode ek from the cloned takes -> story-reels-dec/vo/ek_seg + scripts/ek.dir.json, then run direct.py build ek
picks = {"c10":0,...}. Speech is never cut, only pauses are shortened."""
import sys,json,re,os,shutil,numpy as np,soundfile as sf
R='{ROOT}/ae-mcp/story-reels-dec/'; G=R+'vo/ek_seg/'; src=sys.argv[1]; P=json.load(open(sys.argv[2])); nz=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
if not os.path.exists(R+'vo/ek_seg_old'): shutil.copytree(R+'vo/ek_seg',R+'vo/ek_seg_old'); shutil.copyfile(R+'scripts/ek.dir.json',R+'scripts/ek.dir.oldvoice.json')
D=json.load(open(R+'scripts/ek.dir.oldvoice.json',encoding='utf-8')); C=json.load(open('ek/chunks.json')) if os.path.exists('ek/chunks.json') else {}
S={'open':('samples/A_sam_1.wav',[(t,a,b) for t,a,b,c in json.load(open('ek/open_words.json'))])}
for c,k in P.items():
    j=json.load(open(f'{src}/{c}_{k}.chk.json')); S[c]=(f'{src}/{c}_{k}.wav',[(t,a,b) for t,(a,b,_) in zip(C[c].split(),j['words'])])
A={n:sf.read(f) for n,(f,_) in S.items()}; order=['open']+sorted(P); TEMPO=float(os.environ.get('TEMPO','1.1')); CAP=float(os.environ.get('CAP','.26'))
def find(ws):
    ws=[nz(x) for x in ws]
    for n in order:
        W=[nz(x[0]) for x in S[n][1]]
        for a in range(len(W)-len(ws)+1):
            if W[a:a+len(ws)]==ws and (n,a) not in used: return n,a
used=set(); last=None
for i,d in enumerate(D):
    for j,s in enumerate(d['segs']):
        if s['v']!='n': last=None; continue
        r=find(s['t'].split()); assert r,(i,j,s['t']); n,a=r; used.add(r); w=S[n][1]; y,sr=A[n]; m=len(s['t'].split()); b=a+m-1
        lo=(w[a-1][2]+w[a][1])/2 if a else max(0,w[a][1]-.2); hi=(w[b][2]+w[b+1][1])/2 if b+1<len(w) else min(len(y)/sr,w[b][2]+.5)
        lo=max(lo,w[a][1]-.10); hi=min(hi,w[b][2]+.22); out=[];t=[];pos=lo;off=0.
        for q in range(a,b+1):
            t.append([w[q][1]-lo-off,w[q][2]-lo-off])
            if q<b:
                g=w[q+1][1]-w[q][2]
                if g>CAP+.06: c0=w[q][2]+CAP*.6; c1=w[q+1][1]-CAP*.4; out.append(y[int(pos*sr):int(c0*sr)]); pos=c1; off+=c1-c0
        out.append(y[int(pos*sr):int(hi*sr)]); f=int(.006*sr)
        for x in range(len(out)):
            out[x]=out[x].copy(); out[x][:f]*=np.linspace(0,1,f); out[x][-f:]*=np.linspace(1,0,f)
        z=np.concatenate(out); sf.write(G+f'{i}_{j}.wav',z,sr,subtype='FLOAT'); json.dump(t,open(G+f'{i}_{j}.json','w')); s['tempo']=TEMPO; s['db']=0
        if last and last[0]==n and last[1]+1==a:
            g=min(.34,max(.0,(w[a][1]-w[a-1][2])*.45-.2))
            if j: d['segs'][j-1]['gap']=max(round(g,3),min(d['segs'][j-1].get('gap',.1),.3))
            else: d['pre']=max(round(g,3),d['pre'])
        last=(n,b)
json.dump(D,open(R+'scripts/ek.dir.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); print('narrator segments placed',len(used))
