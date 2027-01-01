"""python deliv.py <green|copy> <master.mp4>: sheet of the DELIVERED file (4 frames a shot + last frames) -> <reel>/work/deliv.jpg, jumps inside shots, dark frames"""
import cv2,json,sys,numpy as np
d,f=sys.argv[1:3]; C=json.load(open(f'{ROOT}/ae-mcp/block-reels/{d}/work/cuts.json')); cuts={c['a'] for c in C}; n=C[-1]['b']; W=[c['a']+int((c['b']-c['a']-1)*k) for c in C for k in (0,.35,.7,1)]+[n-6,n-3]
v=cv2.VideoCapture(f); p=None; i=0; r=[]; L=[]; K=[]; T={}
while 1:
    ok,x=v.read()
    if not ok: break
    if i in W: t=cv2.resize(x,(216,384),interpolation=cv2.INTER_AREA); cv2.putText(t,str(i),(4,14),0,.45,(0,255,255),1); T[i]=t
    g=cv2.resize(x,(135,240),interpolation=cv2.INTER_AREA).astype(float); L.append(g.mean()); m=(g[...,0]>195)&(g[...,1]<75)&(g[...,2]>195); K.append(float(m.mean()))
    if p is not None and i not in cuts: r.append((round(float(np.abs(g-p).mean()),1),i))
    p=g; i+=1
print('frames',i,'of',n,'dark',sum(q<6 for q in L),'luma',round(np.mean(L)/255,2),'median jump',np.median([q[0] for q in r]),'largest',sorted(r,reverse=True)[:8])
bad=[k for k,q in enumerate(K) if q>.003]; print('PINK (picture missing) frames:',len(bad),bad[:1],bad[-1:])
I=[T[w] for w in W if w in T]; k=12; I+=[np.zeros_like(I[0])]*(-len(I)%k); cv2.imwrite(f'{ROOT}/ae-mcp/block-reels/{d}/work/deliv.jpg',np.vstack([np.hstack(I[a:a+k]) for a in range(0,len(I),k)]),[1,88])
