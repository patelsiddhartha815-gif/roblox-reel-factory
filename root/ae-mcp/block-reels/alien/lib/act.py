"""Turns the notes a shot leaves (which face, on which frame) into a face that keeps moving:
eased expressions, sliding blinks, steady pupils, and a mouth driven by the recorded voice."""
import json,os,wave,numpy as np
import faceart as F
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NOTES={}
KEYS=tuple(F.REST); EYE=[KEYS.index(q) for q in('o','gx','gz','iris','wide','tilt')]; MOUTH=[KEYS.index(q) for q in('mo','w','r','cat')]
def note(name,frame,shot,face,blink):
    """{BRAND}: face may be ('burn',{'o':.6}); blink may be a number = the second it happens (True = automatic)"""
    NOTES.setdefault(name,{})[frame]=(shot,face,blink)
def loudness():
    """one value per frame, about 0..1.2"""
    w=wave.open(ROOT+'/sound/speech.wav'); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float); h=w.getframerate()//30; m=len(a)//h; e=np.sqrt((a[:m*h].reshape(m,h)**2).mean(1)); return np.clip(e/np.percentile(e[e>e.max()*.05],80),0,1.25)
# letter -> (mouth opening, half width, roundness)
VIS={'a':(1.0,.100,0),**{k:(.55,.118,0) for k in 'eiy'},'o':(.70,.085,.75),**{k:(.42,.070,.9) for k in 'uwq'},**{k:(.0,.082,0) for k in 'mbp'},**{k:(.14,.095,0) for k in 'fv'}}
def solve(name,cuts):
    """-> {frame: face numbers + how much to push the cheek, jaw and squash shape keys}"""
    env=loudness(); out={}; shots={}
    for f,(sh,_,_) in sorted(NOTES[name].items()): shots.setdefault(sh,[]).append(f)
    for sh,frames in shots.items():
        c=cuts[sh-1]; dur=len(frames); talking=c['who']==name; blink_at=int(dur*(.27 if sh%2 else .66)); X=V=held=None; prev=None; kick=sq=sv=0.
        for n,f in enumerate(frames):
            _,face,blink=NOTES[name][f]; face,over=face if isinstance(face,tuple) else (face,{}); T={**F.REST,**F.E[face],**over}; blink_at=int(dur*(.27 if sh%2 else .66)) if blink is True or not blink else int(blink*30); T['gx']=0.; T['gz']*=.55          # pupils stay put, the head does the looking
            if talking:
                t=(f-1-c['a'])/30; hit=next((w for w in c['words'] if w[1]-.03<=t<=w[1]+w[2]+.03),None)
                if hit:
                    L=[ch for ch in hit[0].lower() if ch.isalpha()] or ['a']; ch=L[min(len(L)-1,int(max(0,(t-hit[1])/max(hit[2],.01))*len(L)))]; op,w,r=VIS.get(ch,(.34,.092,0)); e=env[min(f-1,len(env)-1)]
                    T.update(mo=op*min(1,.35+.75*e)*(1.1 if face in('mad','shock') else 1),w=w*(1.15 if face=='mad' else 1),r=r,cat=0,c=T['c']*.5+.1); T['by']+=.012*e
            y=np.array([T[k] for k in KEYS],float)
            if X is None: X=y.copy(); V=np.zeros_like(y); held=y.copy()
            if prev is not None and face!=prev: kick=.85                                           # a change of mind squashes the head for a moment
            prev=face; k=np.full(len(KEYS),.42); k[MOUTH]=.78; V=V*.36+(y-X)*k*.95; X=X+V            # brows and mouth overshoot a little
            for q in EYE: X[q]=held[q]+(y[q]-held[q])*.42                                         # eyes ease in and never spring past
            held=X.copy(); P=dict(zip(KEYS,map(float,X))); P['mo']=max(0,P['mo']); P['gr']=float(T['gr']); P['nm']=float(T['nm']); P['gn']=float(T['gn']); P['gw']=float(T['gw']); b=0
            if blink: b=dict(zip(range(-2,6),(.35,.85,1,1,.72,.38,.14,.03))).get(n-blink_at,0)
            if P['happy']<.3: P['o']*=1-b; P['by']-=.012*b
            sv+=-kick*.35-sq*.35-sv*.38; sq+=sv; kick*=.35
            P.update(cheek=float(np.clip(.55*b+.75*P['happy']+.35*max(0,P['c']-.4),0,1.3)),jaw=float(np.clip(P['mo'],0,1.1)),squash=float(np.clip(-sq*.55+.10*b,-.5,.7))); out[f]=P
    return out
def finish(heads,setname,cuts):
    """write the numbers for faces.py and key the head's shape keys"""
    all_={}
    for n,head in heads.items():
        if n not in NOTES: continue
        P=all_[n]=solve(n,cuts); kb=head.data.shape_keys.key_blocks
        for f,p in P.items():
            for k in('cheek','jaw','squash'): kb[k].value=p[k]; kb[k].keyframe_insert('value',frame=f)
    os.makedirs(ROOT+'/work/notes',exist_ok=True); json.dump(all_,open(f'{ROOT}/work/notes/{setname}.json','w',encoding='utf-8'))
