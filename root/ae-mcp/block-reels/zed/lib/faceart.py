"""The bending face. Every frame is redrawn from about 16 numbers, so lids slide, mouth corners pull and mouths stretch.
Units are studs on the head surface: x = arc length from the centre line, z = height from the head centre."""
import numpy as np
try: import cv2
except ImportError: cv2=None   # Blender only needs the numbers
P0=640; SS=2; P=P0*SS; XW,ZT,ZB=1.0,.56,-.56          # canvas covers x -1..1, z -.56..+.56
W,H=int(2*XW*P),int((ZT-ZB)*P)
LASH=np.array((34,17,20),float)
def bez(p,n=48):
    p=np.array(p,float); t=np.linspace(0,1,n)[:,None]; return (1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]
def px(q): q=np.asarray(q,float); return np.c_[(q[:,0]+XW)*P,(ZT-q[:,1])*P]
def mask(q,blur=0):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(px(q)*16).astype(np.int32)],255,cv2.LINE_AA,4)
    if blur: k=int(blur*P)|1; m=cv2.GaussianBlur(m,(k,k),0)
    return m
class Art:
    def __init__(s,skin): s.im=np.empty((H,W,3),np.float32); s.im[:]=skin
    def fill(s,m,col,a=1.0):
        ys=np.flatnonzero(m.any(1)); xs=np.flatnonzero(m.any(0))
        if not len(ys): return
        sl=np.s_[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]; k=(m[sl].astype(np.float32)/255*a)[...,None]; c=col[sl] if isinstance(col,np.ndarray) and col.ndim==3 else np.asarray(col,np.float32)
        s.im[sl]=s.im[sl]*(1-k)+c*k
    def poly(s,q,col,a=1,clip=None,blur=0):
        m=mask(q,blur); m=m if clip is None else cv2.min(m,clip); s.fill(m,col,a)
    def ink(s,q,w,col=LASH,a=1,clip=None):
        q=np.asarray(q,float); n=len(q); w=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(w)),w)[:,None]; d=np.gradient(q,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9); nn=np.c_[-d[:,1],d[:,0]]
        s.poly(np.vstack([q+nn*w/2,(q-nn*w/2)[::-1]]),col,a,clip)
    def out(s): return cv2.resize(np.clip(s.im,0,255).astype(np.uint8),(W//SS,H//SS),interpolation=cv2.INTER_AREA)
_b={}
def blush(skin,col,amt):
    k=(tuple(skin),tuple(col),round(amt,2))
    if k not in _b:
        a=Art(skin); z,x=np.mgrid[0:H,0:W].astype(np.float32); x=x/P-XW; z=ZT-z/P
        for sd in(-1,1): g=np.exp(-(((x-sd*.45)/.19)**2+((z+.205)/.085)**2)); a.im+=(np.array(col,np.float32)-a.im)*(g*amt)[...,None]
        a.im+=(np.array(col,np.float32)-a.im)*(np.exp(-((x/.05)**2+((z+.19)/.022)**2))*amt*.22)[...,None]     # hint of a nose
        _b[k]=a.im.copy()
        if len(_b)>4: _b.pop(next(iter(_b)))
    a=Art.__new__(Art); a.im=_b[k].copy(); return a
def spike(a,p,d,l,w,col=LASH):
    d=np.array(d,float); d/=np.linalg.norm(d); n=np.array((-d[1],d[0])); p=np.array(p,float); bend=np.array((d[0]*.35,.35))*l*.35
    a.poly(np.vstack([p-n*w/2,p+d*l*.5-n*w*.24+bend*.3,p+d*l+bend,p+d*l*.45+n*w*.26+bend*.3,p+n*w/2]),col)
def eye(a,sd,c,o,happy,gx,gz,iris,tilt,wide):
    cx,cz=.335,-.045+c.get('ez',0); X=lambda q:np.c_[sd*(cx+np.asarray(q,float)[:,0]),cz+np.asarray(q,float)[:,1]+tilt*np.asarray(q,float)[:,0]]
    s=c.get('es',1.0); fem=c['fem']; o=max(0,o)
    lo=np.array([(-.185,-.060),(-.12,-.128),(.10,-.142),(.215,-.012)])*s+(0,.0)
    lo[1:3,1]+=.10*happy*s+(.030*max(0,.75-o))*s                                   # lower lid lifts in a smile or squint
    arch=lo.copy(); arch[1:3,1]=np.array((.075,.080))*s*happy+(lo[1:3,1]+.012*s)*(1-happy); arch[3,1]+=-.012*happy; arch[0,1]+=-.012*happy
    up=np.array([(-.185,-.060),(-.150,.075*(.75+.25*min(o,1))+.050*wide),(.075,.112+.055*wide),(.215,-.012)])*s
    U=bez(X(arch+(up-arch)*min(o,1.0))); L=bez(X(lo if o>.02 else arch))
    if o>.05:
        hole=mask(np.vstack([U,L[::-1]])); a.fill(hole,(252,247,250)); a.poly(np.vstack([U,(U-(0,.050*s))[::-1]]),(196,176,206),.75,hole,.022)
        ix,iz=cx-.022*s+gx*.075*sd,cz-.018*s+gz*.045; rx,rz=.128*s*iris,.150*s*iris; ix*=sd
        x0,x1=int((ix-rx*1.2+XW)*P),int((ix+rx*1.2+XW)*P); y0,y1=int((ZT-iz-rz*1.2)*P),int((ZT-iz+rz*1.2)*P); yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32); u=((xx/P-XW)-ix)/rx; v=((ZT-yy/P)-iz)/rz; r=np.hypot(u,v); th=np.arctan2(u,-v)
        t=np.clip(.5-v*.62,0,1)[...,None]; C=np.array(c['i0'],np.float32)*(1-t)+np.array(c['i1'],np.float32)*t
        petal=np.exp(-((np.abs(th)-.42)/.13)**2)*.8+np.exp(-((np.abs(th)-1.0)/.12)**2)*.6; C+=(np.array(c['i2'],np.float32)-C)*(petal*np.clip((r-.30)/.3,0,1)*np.clip(1.02-r,0,1)*1.1)[...,None].clip(0,.8)
        glow=np.exp(-((u/.62)**2+((v+.62)/.30)**2)); C+=(np.array(c['i2'],np.float32)-C)*(glow*.62)[...,None]
        ink=np.array(c['ring'],np.float32); aa=lambda e:np.clip(.5+e*rx*P,0,1)[...,None]
        pup=1-np.hypot(u/.30,(v-.02)/.52)**1.35; C+=(ink-C)*aa(pup*.30); bar=np.minimum(.30-np.abs(np.abs(u)-.52),.075-np.abs(v-.36-.10*np.abs(u))); C+=(ink-C)*aa(bar)*.55
        C+=(ink-C)*aa(r-.90); C+=(255-C)*aa(.135-np.hypot(u+.30,(v-.40)*rz/rx)); C+=(255-C)*aa(.060-np.hypot(u-.42,(v+.45)*rz/rx))*.9
        M=np.zeros((H,W),np.uint8); al=(aa(1-r)[...,0]*255).astype(np.uint8); ok=np.s_[max(y0,0):y1,max(x0,0):x1]; M[ok]=np.minimum(al,hole[ok]); k=(M[ok].astype(np.float32)/255)[...,None]; a.im[ok]=a.im[ok]*(1-k)+C*k      # {BRAND}: blend only the iris, not a 44 MB canvas
        a.poly(np.vstack([U,(U-(0,.034*s))[::-1]]),(30,16,30),.42,hole,.012)
    # lower rim, lashes
    n=len(L); warm=(120,48,48); a.ink(L[6:46],[.002,.006,.009,.016],LASH if fem else warm,.95)
    if o>.05:
        for t,l in((.34,.020),(.50,.026),(.66,.024),(.82,.030)) if fem else ((.62,.020),(.80,.022)): spike(a,L[int(t*(n-1))],(sd*(t-.38)*1.3,-1),l*s,.012*s)
        a.ink(L[8:36]-(0,.012),[.002,.010,.002],(226,120,118),.35)
    # upper lid: a thick band that rides on U and swings out into a wing
    th0=c['lash']*s; T=np.linspace(0,1,n); thick=th0*np.interp(T,[0,.14,.45,.8,1],[.16,.55,.86,1.10,1.02])*(1 if o>.3 else .72+.28*o/.3)
    nn=np.gradient(U,axis=0); nn=np.c_[-nn[:,1],nn[:,0]]; nn/=np.linalg.norm(nn,axis=1,keepdims=True); nn*=np.where(nn[:,1:]<0,-1,1); top=U+nn*thick[:,None]
    e=U[-1]; w1=e+np.array((sd*.150,.060-.05*happy))*s; w2=e+np.array((sd*.095,-.006-.02*happy))*s; w3=e+np.array((sd*.030,-.034))*s
    band=np.vstack([U,bez([e,e+(0,-.012*s),w3+(0,.006*s),w3],10),bez([w3,w3+(sd*.03*s,.012*s),w2-(sd*.02*s,.0),w2],10),bez([w2,w2-(sd*.018*s,-.010*s),w1-(sd*.06*s,.028*s),w1],14),bez([w1,w1-(sd*.06*s,-.004*s),top[-1]+(sd*.035*s,.0),top[-1]],14),top[::-1]])
    a.poly(band,LASH); a.poly(np.vstack([U[8:38]+nn[8:38]*thick[8:38,None]*.52,(U[8:38]+nn[8:38]*thick[8:38,None]*.80)[::-1]]),(150,84,74),.55,None,.010)
    for t,l,w,lean in((.18,.050,.022,-.15),(.48,.072,.028,.12),(.80,.084,.034,.55)) if fem else ((.50,.046,.024,.12),(.82,.060,.030,.6)):
        k=int(t*(n-1)); spike(a,top[k]-nn[k]*.006,(nn[k][0]+sd*lean,nn[k][1]),l*s*(.75+.25*min(1,o)),w*s)
    if fem: spike(a,e+(sd*.035*s,.012*s),(sd*1,.95),.060*s,.022*s)
    cr=top+nn*(.020+.018*min(o,1))*s; a.ink(cr[8:42],[.001,.006,.005,.001],(168,92,84),.62)
def brow(a,sd,c,y,slant):
    z=.205+y; q=bez([(.16,z-slant*.55),(.27,z+.030-slant*.1),(.38,z+.032+slant*.3),(.50,z-.012+slant*.62)]); q[:,0]*=sd; b=c['browt']; a.ink(q,[b*.8,b,b*.85,.002],c['brow'])
def mouth(a,m):
    """w half width, c corners up(+)/down(-), cat 0..1, o opening, r roundness, x shift"""
    w,c,cat,o,r,x=m['w'],m['c'],m['cat'],m['o'],m['r'],m['x']; z=-.315; w=w*(1-.45*r)
    t=np.linspace(-1,1,61); base=z+c*.055*(t**2-.35)-cat*.016*np.sin(np.pi*np.abs(t))**1+0*t; Q=np.c_[x+t*w,base]
    if o<.06: a.ink(Q,[.008,.019+.1*o,.019+.1*o,.016+.1*o,.019+.1*o,.019+.1*o,.008],(66,24,28)); return
    e=np.sqrt(np.clip(1-t**2,0,1)); up=base+e*o*.022*(1+1.6*r); dn=base-e**(.9)*o*(.120+.02*r); q=np.vstack([np.c_[x+t*w,up],np.c_[x+t*w,dn][::-1]]); k=mask(q); a.fill(k,(112,30,40))
    a.poly([(x+w*.75*np.cos(s),z-o*.125+.045*np.sin(s)) for s in np.linspace(0,6.283,40)],(232,108,108),1,k)
    if o>.35 and r<.5: a.poly(np.vstack([np.c_[x+t*w,up+.01],np.c_[x+t*w,up-.026*min(1,o)*e][::-1]]),(255,251,248),1,k)
    a.ink(np.vstack([q,q[:1]]),[.010,.012,.010],(66,24,28))
def grin(a,g,wd=0):
    """{BRAND}: the stuck smile: a wide row of teeth. g 0..1 how far it has grown, wd 0..1 extra wide"""
    w=.10+.20*g+.10*wd; t=np.linspace(-1,1,81); lift=(.075+.05*wd)*g; up=-.300+lift*t**2+.004; dn=up-(.045+.105*g+.03*wd)*np.sqrt(np.clip(1-np.abs(t)**2.6,0,1))-.004; q=np.vstack([np.c_[t*w,up],np.c_[t*w,dn][::-1]]); k=mask(q); a.fill(k,(255,252,246))
    a.poly(np.vstack([np.c_[t*w,up],np.c_[t*w,up-.022][::-1]]),(206,190,214),.7,k,.012); mid=(up*.52+dn*.48); a.ink(np.c_[t*w,mid],[.007,.009,.007],(120,84,96),1,k)
    for u in np.linspace(-.84,.84,9): i=int((u+1)*40); a.ink([(t[i]*w,up[i]),(t[i]*w*.985,(up[i]+dn[i])/2),(t[i]*w*.97,dn[i])],[.007,.009,.007],(120,84,96),1,k)
    a.ink(np.vstack([q,q[:1]]),[.016,.020,.016],(66,24,28))
    for sd in(-1,1): a.ink([(sd*(w+.012),up[-1]+.045),(sd*(w+.034),up[-1]+.005),(sd*(w+.016),up[-1]-.036)],[.004,.014,.004],(150,70,70))
# o eyelid opening, happy closed smiling eyes, gx/gz gaze, iris size, wide extra white, by brow height, bs brow slant, tilt eye slant,
# blush, w mouth half width, c corners up or down, cat w-shaped mouth, mo mouth opening, r mouth roundness, x mouth sideways
REST=dict(o=.88,happy=0,gx=0,gz=0,iris=1,wide=0,by=0,bs=0,tilt=0,blush=.42,w=.080,c=.45,cat=1,mo=0,r=0,x=0,gr=0,nm=0,gn=0,gw=0)
def draw(c,p):
    p={**REST,**p}; g=round(max(0,min(1,p['gr']))*20)/20      # {BRAND} gr: 0 own skin .. 1 green (tint colour in CAST 'turn')
    if g: q=c.get('turn',(104,196,72)); c={**c,'skin':tuple(a+(b-a)*g for a,b in zip(c['skin'],q)),'blushc':tuple(a+(b*.72-a)*g for a,b in zip(c['blushc'],q))}
    a=blush(c['skin'],c['blushc'],p['blush'])
    for sd in(-1,1): brow(a,sd,c,p['by'],p['bs']); eye(a,sd,c,p['o'],p['happy'],p['gx']*sd,p['gz'],p['iris'],p['tilt']+c.get('tilt',0),p['wide'])
    if p['gn']>.02: grin(a,p['gn'],p['gw'])
    elif p['nm']<.5: mouth(a,dict(w=p['w'],c=p['c'],cat=p['cat'],o=p['mo'],r=p['r'],x=p['x']))
    return a.out()
def look(c):
    """turn a CAST entry of story.py into drawing settings"""
    fem=c.get('lashes','long')=='long'; d,m,l=c['eyes']
    return dict(turn=c.get('turn',(104,196,72)),fem=fem,skin=c['skin'],blushc=c.get('blush',(238,106,98)),i0=d,i1=m,i2=l,ring=[x*.35+8 for x in d],lash=.060 if fem else .050,es=1.10 if fem else 1.04,brow=c['brow'],browt=.017 if fem else .022,tilt=.10 if fem else .05)
E={ # expressions are numbers, so everything between two of them is a real in-between
 'plain':dict(),
 'smile':dict(o=.84,c=.8,w=.09,by=.005),
 'happy':dict(o=0,happy=1,c=1,w=.115,cat=.4,by=.02,blush=.62),
 'smug':dict(o=.56,c=.85,w=.085,by=-.004,bs=.03),
 'flat':dict(o=.50,c=-.05,cat=0,w=.075,by=-.022,bs=.02,blush=.34),
 'shock':dict(o=1,wide=.75,iris=.70,by=.055,bs=-.03,w=.05,c=0,cat=0,mo=.40,r=.9,blush=.30),
 'down':dict(o=.52,gz=-1.1,c=-.1,cat=.5,w=.07,by=-.005,bs=-.03),
 'soft':dict(o=.66,gz=-.3,c=.55,w=.08,by=.012,bs=-.05,blush=.55),
 'mad':dict(o=.58,by=-.050,bs=.115,c=-.85,cat=0,w=.075,tilt=.07),
 'stare':dict(o=1.0,wide=.30,iris=.86,by=.022,c=-.05,cat=0,w=.066),
 'burn':dict(o=.96,wide=.35,iris=.74,by=.035,bs=-.10,c=-.8,cat=0,w=.095,blush=.95,tilt=-.04),
 'creep':dict(o=1,wide=.62,iris=.58,c=1.1,w=.125,cat=0,by=.012,blush=.12),
 'sad':dict(o=.68,by=.022,bs=-.10,c=-.75,cat=.35,w=.07,tilt=-.07,blush=.5)}
