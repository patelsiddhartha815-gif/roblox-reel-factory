"""Painted clothes. Flat 2D art with folds, wear, seams and stitches, wrapped round plain blocks. No moulded pockets or zips.
Strip coordinates: u once round the body (0 back centre, .5 front centre), v from top (0) to bottom (1)."""
import os,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter as G
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); sys.path[:0]=[HERE,ROOT]
import story
PX=300; OUT=ROOT+'/work/cloth'
def dk(c,k): return tuple(x*k for x in c)
class Strip:
    def __init__(s,per,h,base,seed=1,weave=.05,fold=.10,kind='weave'):
        s.W,s.H=int(per*PX),int(h*PX); s.per=per; s.h=h; r=np.random.default_rng(seed)
        n=lambda sy,sx:(lambda a:(a-a.mean())/a.std())(G(r.standard_normal((s.H,s.W)),(sy,sx),mode='wrap'))
        y,x=np.mgrid[0:s.H,0:s.W]
        f=n(70,16)*.6+n(26,60)*.4; fine=n(1.0,1.0)
        w={'weave':((x//3+y//3)%2)*2-1,'denim':(((x+y)//3)%3)-1,'knit':np.sin(x*2*np.pi/14)*np.abs(np.sin((y+(x%14)*.6)*np.pi/12))*1.6,'vinyl':np.zeros((s.H,s.W))}[kind]
        L=1+fold*f+weave*w*.8+.03*fine+.03*n(120,120)
        v=y/s.H; L*=1-.18*np.exp(-v/.05)*0-.22*np.exp(-(1-v)/.06)
        s.a=np.clip(np.array(base,float)[None,None]*L[...,None],0,255); s.hgt=.5+f*.10+w*.05+fine*.015
    def _m(s,fn,blur=0):
        m=Image.new('L',(s.W,s.H),0); fn(ImageDraw.Draw(m)); 
        if blur: m=m.filter(ImageFilter.GaussianBlur(blur))
        return np.array(m,float)/255
    def P(s,pts): return [((u)*s.W,(v)*s.H) for u,v in pts]
    def paint(s,m,col,k=1,dh=0):
        tex=s.a.mean(2,keepdims=True)/max(s.a.mean(),1); s.a=s.a*(1-m[...,None]*k)+np.array(col,float)*np.clip(tex,.6,1.3)*m[...,None]*k; s.hgt+=m*dh
    def poly(s,pts,col,dh=.1): 
        sh=s._m(lambda d:d.polygon(s.P(pts),fill=255),9); s.a*=(1-.35*sh[...,None]); s.paint(s._m(lambda d:d.polygon(s.P(pts),fill=255)),col,1,dh)
    def seam(s,pts,stitch=None,w=4,off=9,double=False):
        q=s.P(pts); dk=s._m(lambda d:d.line(q,fill=255,width=w),1.2); s.a*=(1-.5*dk[...,None]); s.hgt-=dk*.35
        ao=s._m(lambda d:d.line(q,fill=255,width=26),10); s.a*=(1-.16*ao[...,None])
        if stitch is None: return
        for o in((off,off+9) if double else (off,)):
            for sg in(1,-1) if not double else (1,):
                def dash(d):
                    for (x0,y0),(x1,y1) in zip(q,q[1:]):
                        L=max(np.hypot(x1-x0,y1-y0),1); tx,ty=(x1-x0)/L,(y1-y0)/L; nx,ny=-ty*sg*o,tx*sg*o; t=4
                        while t<L-4:
                            e=min(t+10,L); d.line([(x0+tx*t+nx,y0+ty*t+ny),(x0+tx*e+nx,y0+ty*e+ny)],fill=255,width=3); t+=17
                m=s._m(dash); s.a*=(1-.25*G(m,2)[...,None]); s.paint(m,stitch,.92,.22)
    def save(s,p):
        Image.fromarray(np.clip(s.a,0,255).astype(np.uint8)).save(p+'_a.png'); Image.fromarray((np.clip(s.hgt,0,1)*65535).astype(np.uint16)).save(p+'_h.png')
def rect(u0,v0,u1,v1): return [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
def nz(s,sy,sx,k): r=np.random.default_rng(k); a=G(r.standard_normal((s.H,s.W)),(sy,sx),mode='wrap'); return (a-a.mean())/a.std()
def wear(s,seed,mott=.07,grain=.045,tint=(1.05,1,.93)):
    m=nz(s,34,34,seed)*.6+nz(s,9,9,seed+1)*.4; g=nz(s,.8,2.2,seed+2)*.5+nz(s,2.2,.8,seed+3)*.5; s.a*=(1+mott*m+grain*g)[...,None]; w=np.clip(nz(s,55,40,seed+4)-.7,0,1.5)[...,None]*.12; s.a=s.a*(1-w)+(s.a*np.array(tint)+18)*w; s.hgt+=g*.03
def fold(s,pts,w=16,k=.34):
    """a painted crease: dark valley with a lit ridge beside it"""
    q=s.P(pts); d=G(s._m(lambda d:d.line(q,fill=255,width=w,joint='curve')),w*.42); l=G(s._m(lambda d:d.line([(x+w*.75,y-w*.75) for x,y in q],fill=255,width=int(w*.8),joint='curve')),w*.42)
    s.a*=(1-k*d)[...,None]; s.a+=(s.a*.9+14)*(k*.62*l)[...,None]; s.hgt+=l*.10-d*.12
def shade(s,top=.20,bot=.20,sides=.10,per=6):
    v=np.linspace(0,1,s.H)[:,None]; u=np.linspace(0,1,s.W)[None]; e=0
    for x in((.333,.667) if per==6 else (.375,.625,.125,.875)): e=e+np.exp(-((u-x)/.012)**2)
    s.a*=(1-top*np.exp(-v/.10)-bot*np.exp(-(1-v)/.10))[...,None]; s.a+=(s.a*.35+10)[...]*(e*sides*2.2)[...,None]
def pocket(s,u0,v0,u1,v1,col,th,flap=.30):
    d=.004; s.poly(rect(u0,v0,u1,v1),col,.12); s.seam([(u0+d,v0),(u0+d,v1-d*2),(u1-d,v1-d*2),(u1-d,v0)],th,w=2,off=5); y=v0+(v1-v0)*flap; m=(u0+u1)/2
    s.poly([(u0-d,v0-.012),(u1+d,v0-.012),(u1+d,y-.02),(m,y+.012),(u0-d,y-.02)],[x*1.10 for x in col],.2); s.seam([(u0,y-.030),(m,y),(u1,y-.030)],th,w=2,off=4)
    s.paint(s._m(lambda q:q.ellipse([m*s.W-9,(y-.022)*s.H-9,m*s.W+9,(y-.022)*s.H+9],fill=255)),(214,160,74),1,.4)
def job(a):
    name,part=a; c=story.CAST[name]; w=c['top']; kind=w['kind']; R=w['colour']; N=w.get('yoke',(38,42,66)); T=w.get('thread',(246,196,164)); S,S2=w.get('stripes',((250,232,196),(240,176,70))); k={'body':'rue_body','arm':'rue_arm','legs':'jean','scarf':'scarf'}[part]
    r=np.random.default_rng(len(k)*7+ord(k[0]))
    if kind=='jacket' and part=='body':
        s=Strip(6,2,R,31,.02,.05,'denim'); s.poly([(0,0),(1,0),(1,.20),(.667,.20),(.5,.255),(.333,.20),(0,.20)],N,.15); wear(s,31)
        for p in([(.345,.36),(.375,.42),(.40,.50)],[(.655,.34),(.622,.42),(.60,.52)],[(.36,.90),(.40,.84),(.45,.82)],[(.64,.92),(.60,.85),(.55,.83)],[(.10,.5),(.18,.58),(.26,.6)],[(.9,.45),(.82,.55),(.74,.58)],[(.345,.60),(.36,.70),(.40,.76)]): fold(s,p,int(r.integers(12,24)),.32)
        s.seam([(0,.20),(.333,.20),(.5,.255),(.667,.20),(1,.20)],T,w=3,off=6,double=True); s.seam([(0,.90),(1,.90)],T,w=3,off=6)
        for u in(.25,.75): s.seam([(u,.2),(u,1)],T,w=3,off=5)
        pocket(s,.366,.60,.452,.84,dk(R,.90),T); pocket(s,.548,.60,.634,.84,dk(R,.90),T)
        s.poly(rect(.487,0,.513,1),dk(R,.78),.15); s.seam([(.487,0),(.487,1)],T,w=2,off=4); s.seam([(.513,0),(.513,1)],T,w=2,off=4); s.poly(rect(.4975,0,.5025,1),(196,150,84),.2)
        for i in range(48): y=i/48; s.paint(s._m(lambda d:d.rectangle([(.4965+.003*(i%2))*s.W,y*s.H,(.4995+.003*(i%2))*s.W,(y+.010)*s.H],fill=255)),(110,74,38),1,.2)
        for j,(w,col) in enumerate(((.030,S),(.040,S2),(.050,S))): s.poly([(.565,.335+j*.030),(.565+w,.318+j*.030),(.565+w+.004,.333+j*.030),(.569,.352+j*.030)],col,.3)
        # open neck: ribbed cream shirt painted straight on the block
        V=[(.452,0),(.548,0),(.532,.115),(.5,.165),(.468,.115)]; s.poly(V,c.get('shirt',(232,212,180)),.0); m=s._m(lambda d:d.polygon(s.P(V),fill=255)); xx=np.arange(s.W)[None]; s.a*=(1-m*.20*(.5+.5*np.cos(xx*2*np.pi/11)))[...,None]; s.seam([(.452,0),(.468,.115),(.5,.165),(.532,.115),(.548,0)],T,w=4,off=7)
        shade(s)
    if kind=='jacket' and part=='arm':
        s=Strip(4,1.6,R,32,.02,.05,'denim'); s.poly(rect(0,.20,1,.27),S,.12); s.poly(rect(0,.30,1,.325),S,.12); wear(s,41)
        for p in([(.38,.56),(.47,.61),(.58,.60)],[(.40,.67),(.50,.70),(.61,.66)],[(.62,.52),(.70,.60),(.80,.61)],[(.12,.55),(.2,.62),(.34,.60)],[(.86,.66),(.94,.70),(1,.67)],[(.42,.44),(.50,.47),(.57,.45)]): fold(s,p,int(r.integers(12,22)),.34)
        s.poly(rect(0,.86,1,1),N,.15); s.seam([(0,.86),(1,.86)],T,w=3,off=5); s.seam([(0,.965),(1,.965)],T,w=2,off=4); s.seam([(.75,0),(.75,.86)],T,w=3,off=5); shade(s,.22,.16,.10,4)
    if kind=='sweater' and part in('body','arm'):
        arm=part=='arm'; s=Strip(4 if arm else 6,1.6 if arm else 2,R,33+arm,0,.05,'vinyl'); y,x=np.mgrid[0:s.H,0:s.W].astype(float); per=s.W/round(s.W/25)
        col=np.floor(x/per); xx=(x%per)/per-.5; cab=(col%6==2)|(col%6==3); yy=((y+(np.abs(xx))*20)%15)/15-.5; st=np.clip(1-(np.abs(xx)*2)**2.2,0,1)*(1-.45*np.exp(-(yy/.16)**2))
        tw=np.sin((y/52+np.where(col%6==2,0,.5))*2*np.pi)*.5+.5; st=np.where(cab,st*(.70+.45*tw),st); s.a*=(.66+.42*st)[...,None]; s.hgt=.25+st*.45; wear(s,51,.05,.03,(.98,1.04,1.03))
        for p in(([(.38,.56),(.48,.61),(.60,.58)],[(.10,.60),(.2,.65),(.34,.62)],[(.64,.50),(.74,.57),(.86,.56)],[(.40,.70),(.5,.73),(.6,.70)]) if arm else ([(.345,.40),(.375,.50),(.41,.56)],[(.655,.42),(.62,.52),(.59,.57)],[(.36,.84),(.42,.78),(.48,.77)],[(.64,.86),(.58,.79),(.53,.78)])): fold(s,p,int(r.integers(16,28)),.24)
        for a,b,cl in(((.24,.30,S),(.315,.345,S2),(.36,.42,S)) if arm else ((.50,.565,S),(.58,.61,S2),(.625,.69,S))): m=np.zeros((s.H,s.W)); m[int(a*s.H):int(b*s.H)]=1; s.a=s.a*(1-m[...,None])+np.array(cl,float)*(.66+.40*st)[...,None]*m[...,None]
        rib=np.zeros((s.H,s.W)); rib[int(.90*s.H):]=1; rr=.60+.45*np.abs(np.sin(x*np.pi/16)); s.a=s.a*(1-rib[...,None])+np.array(dk(R,.68),float)*rr[...,None]*rib[...,None]; s.hgt=s.hgt*(1-rib)+rr*.6*rib; shade(s,.20,.10,.05,4 if arm else 6)
    if kind=='leather' and part in('body','arm'):      # {BRAND} 31 Dec: black biker jacket, open over a white shirt
        arm=part=='arm'; s=Strip(4 if arm else 6,1.6 if arm else 2,R,37+arm,0,.10,'vinyl'); wear(s,81,.10,.03,(1.1,1.1,1.15)); hi=(150,152,170); zp=(206,210,220)
        q=np.random.default_rng(5)
        for _ in range(26 if arm else 40): u,v=q.uniform(0,1),q.uniform(.05,.92); d=q.uniform(.03,.07); fold(s,[(u,v),(u+d*.5,v+q.uniform(-.02,.03)),(u+d,v+q.uniform(-.03,.05))],int(q.integers(9,18)),.55)
        if arm:
            s.seam([(0,.30),(1,.30)],None,w=4); s.seam([(0,.36),(1,.36)],None,w=4); s.seam([(.75,0),(.75,.86)],None,w=4); s.poly(rect(0,.88,1,1),dk(R,.7),.15); s.poly(rect(.44,.70,.46,.90),zp,.2); shade(s,.22,.16,.10,4)
        else:
            V=[(.425,0),(.575,0),(.545,.60),(.538,1),(.462,1),(.455,.60)]; s.poly(V,c.get('shirt',(248,246,240)),0); s.seam([(.462,.0),(.5,.07),(.538,0)],None,w=4)
            for sd in(-1,1):
                X=lambda *a:[(.5+sd*u,v) for u,v in a]; s.poly(X((.050,0),(.128,0),(.140,.16),(.112,.20),(.128,.25),(.052,.60)),[x*1.5+7 for x in R],.3); s.seam(X((.128,0),(.140,.16),(.112,.20),(.128,.25),(.052,.60)),None,w=4); s.poly(X((.044,.60),(.051,.60),(.044,1),(.037,1)),zp,.3); s.poly(X((.085,.66),(.150,.60),(.152,.615),(.087,.675)),zp,.3); m=s._m(lambda d:d.ellipse([(.5+sd*.118)*s.W-8,.225*s.H-8,(.5+sd*.118)*s.W+8,.225*s.H+8],fill=255)); s.paint(m,zp,1,.4)
            s.poly([(0,.90),(.455,.90),(.455,1),(0,1)],dk(R,.72),.15); s.poly([(.545,.90),(1,.90),(1,1),(.545,1)],dk(R,.72),.15); s.seam([(0,.24),(.30,.24)],None,w=4); s.seam([(.70,.24),(1,.24)],None,w=4); shade(s)
    if part=='legs':
        B=c['trousers']; s=Strip(4,1.7,B,35,.05,.08,'denim'); wear(s,61,.10,.06,(1.2,1.2,1.25)); f=np.exp(-(((np.linspace(0,1,s.W)[None]-.5)/.07)**2+((np.linspace(0,1,s.H)[:,None]-.45)/.28)**2)); s.a+=f[...,None]*np.array((34,38,48))
        for p in([(.39,.50),(.48,.54),(.60,.51)],[(.40,.60),(.50,.63),(.61,.59)],[(.40,.84),(.5,.88),(.6,.85)],[(.38,.90),(.5,.94),(.62,.91)],[(.38,.06),(.44,.13),(.5,.15)]): fold(s,p,int(r.integers(10,18)),.36)
        T=(196,158,108); s.seam([(.75,0),(.75,1)],T,w=3,off=5); s.seam([(.25,0),(.25,1)],T,w=3,off=5); shade(s,.25,.25,.08,4)
    if part=='scarf':
        s=Strip(2,2,c.get('scarf',(226,104,34)),36,0,.04,'vinyl'); y,x=np.mgrid[0:s.H,0:s.W].astype(float); p=s.W/20; q=np.abs(((x%p)/p)-.5)*2; yy=((y+q*13)%16)/16; st=np.clip(1-q**2.4,0,1)*(.70+.30*np.sin(yy*np.pi)); s.a*=(.58+.50*st)[...,None]; s.hgt=.2+.6*st; wear(s,71,.05,.03)
    s.save(f'{OUT}/{name}_{part}'); return name+' '+part
if __name__=='__main__':      # a cast name that ends in J wears Sam's leather jacket: its strips are copies, not painted again
    import shutil; os.makedirs(OUT,exist_ok=True); J=[(n,p) for n,c in story.CAST.items() if not n.endswith('J') for p in ['body','arm','legs']]
    J=[j for j in J if not os.path.exists(f'{OUT}/{j[0]}_{j[1]}_h.png') or os.environ.get('REPAINT')]
    with ProcessPoolExecutor(3) as p: print('clothes:',', '.join(p.map(job,J)))
    for n in story.CAST:
        if n.endswith('J'):
            for q in('body','arm','legs'):
                for k in 'ah': shutil.copyfile(f"{OUT}/{n[:-1] if q=='legs' else 'Sam'}_{q}_{k}.png",f'{OUT}/{n}_{q}_{k}.png')
