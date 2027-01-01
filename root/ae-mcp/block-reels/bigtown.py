"""{BRAND} 1 Jan 2027 (the owner: "ek ghar nahi, poora ghar bhar do, khali na lage"): fills an outdoor scene with a whole town. One mesh per colour, so 90 houses cost almost nothing.
fill(dark, gap, rows): gap = how far the middle (the story's own set) stays free on each side; rows further back than `behind` close the horizon too."""
import bpy,math,numpy as np
from math import sin,cos,pi
def lin(c): return tuple(((x/255)/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in c)+(1,)
class MB:
    def __init__(s): s.d={}
    def put(s,m,V,F): v,f=s.d.setdefault(m,([],[])); n=len(v); v+=V; f+=[tuple(i+n for i in q) for q in F]
    def box(s,m,size,loc,rz=0,ry=0,taper=1.0):
        a,b,c=(q/2 for q in size); V=[]
        for z in(-c,c):
            k=taper if z>0 else 1
            for x,y in((-a*k,-b*k),(a*k,-b*k),(a*k,b*k),(-a*k,b*k)):
                X,Z=x*cos(ry)+z*sin(ry),-x*sin(ry)+z*cos(ry); V.append((loc[0]+X*cos(rz)-y*sin(rz),loc[1]+X*sin(rz)+y*cos(rz),loc[2]+Z))
        s.put(m,V,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def roof(s,m,w,d,h,loc,rz=0):
        P=[(-w/2,-d/2,0),(w/2,-d/2,0),(w/2,d/2,0),(-w/2,d/2,0),(0,-d/2,h),(0,d/2,h)]; s.put(m,[(loc[0]+x*cos(rz)-y*sin(rz),loc[1]+x*sin(rz)+y*cos(rz),loc[2]+z) for x,y,z in P],[(0,1,4),(2,3,5),(1,2,5,4),(3,0,4,5),(0,3,2,1)])
    def ball(s,m,r,loc,sq=.9,n=10):
        V=[];F=[]
        for i in range(n//2+1):
            for j in range(n): a=pi*i/(n//2); b=2*pi*j/n; V.append((loc[0]+r*sin(a)*cos(b),loc[1]+r*sin(a)*sin(b),loc[2]+r*sq*cos(a)))
        for i in range(n//2):
            for j in range(n): F.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
        s.put(m,V,F)
    def done(s,mats):
        for m,(V,F) in s.d.items(): me=bpy.data.meshes.new('bt_'+m); me.from_pydata(V,[],F); me.materials.append(mats[m]); me.polygons.foreach_set('use_smooth',[m.startswith(('lf','cl'))]*len(F)); me.update(); bpy.context.scene.collection.objects.link(bpy.data.objects.new('bt_'+m,me))
WALL=dict(w0=(246,206,150),w1=(236,150,120),w2=(160,200,236),w3=(178,220,170),w4=(236,176,206),w5=(206,182,236),w6=(250,226,170),w7=(150,206,206)); ROOF=dict(r0=(206,66,66),r1=(70,110,190),r2=(130,84,170),r3=(56,140,140),r4=(170,96,60),r5=(90,92,120)); OTH=dict(tr=(255,246,226),dk=(120,76,54),lf0=(86,170,84),lf1=(120,196,92),lf2=(60,140,96),fen=(240,222,190),rod=(150,148,160),pat=(226,206,178),st=(90,94,110),re=(226,60,62),bl=(60,120,220),ye=(255,204,70),gl=(160,214,246),rub=(36,36,44))
def mat(n,c,e=0,k=1.0):
    m=bpy.data.materials.new('mount_bt_'+n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; c=tuple(q*k for q in c); b.inputs['Base Color'].default_value=lin(c); b.inputs['Roughness'].default_value=.85; b.inputs['Specular IOR Level'].default_value=.15
    if e: b.inputs['Emission Color'].default_value=lin(c); b.inputs['Emission Strength'].default_value=e
    return m
def house(B,q,x,y,rz=0,big=1.0):
    w=q.uniform(5.2,7.0)*big; d=q.uniform(4.2,5.2)*big; fl=int(q.choice([1,2,2,3])); h=(2.7*fl+.9)*big; W='w%d'%q.integers(8); R='r%d'%q.integers(6); c,s=cos(rz),sin(rz); P=lambda a,b,z:(x+a*c-b*s,y+a*s+b*c,z)
    B.box(W,(w,d,h),P(0,0,h/2),rz); flat=q.random()<.22
    if flat: B.box('tr',(w+.5,d+.5,.45),P(0,0,h+.1),rz); B.box(R,(w*.4,d*.4,.9),P(w*.1,0,h+.6),rz)
    else: B.roof(R,w+1.0,d+.9,q.uniform(2.2,3.4)*big,P(0,0,h-.05),rz); B.box('dk',(.7,.7,2.0),P(w*.26,.3,h+1.5),rz)
    f=-d/2; B.box('dk',(1.25,.16,2.3),P(0,f-.04,1.15),rz); B.box('tr',(1.6,.10,2.6),P(0,f-.01,1.3),rz); n=2 if w<6 else 3
    for k in range(fl):
        for i in range(n):
            u=(i-(n-1)/2)*(w-1.5)/n*1.15
            if k==0 and abs(u)<1.3: continue
            z=1.75*big+2.7*big*k; B.box('tr',(1.35,.12,1.5),P(u,f-.03,z),rz); B.box('win' if q.random()<.62 else 'gl',(1.05,.12,1.2),P(u,f-.08,z),rz); B.box('tr',(1.05,.05,.08),P(u,f-.15,z),rz); B.box('tr',(1.6,.34,.12),P(u,f-.14,z-.82),rz)
    if q.random()<.4:      # a shop: awning in stripes
        for i in range(8): B.box('tr' if i%2 else ('re','bl','ye')[q.integers(3)] if False else ('re' if W in('w2','w3','w7') else 'bl') if i%2==0 else 'tr',(w*.9/8,1.3,.10),P(-w*.45+(i+.5)*w*.9/8,f-.6,2.95),rz)
def tree(B,q,x,y,k=1.0): h=q.uniform(1.6,2.4)*k; B.box('dk',(.36*k,.36*k,h),(x,y,h/2)); l='lf%d'%q.integers(3); [B.ball(l,r_*k,(x+a*k,y+b*k,h+c*k)) for a,b,c,r_ in((0,0,.9,1.35),(-.75,.1,.35,.95),(.8,-.1,.45,1.0),(.1,0,1.8,.9))]
def car(B,q,x,y,rz): c=('re','bl','ye')[q.integers(3)]; C,S=cos(rz),sin(rz); P=lambda a,b,z:(x+a*C-b*S,y+a*S+b*C,z); B.box(c,(3.6,1.7,.85),P(0,0,.85),rz); B.box('gl',(1.9,1.5,.75),P(-.1,0,1.6),rz,taper=.82); [B.box('rub',(.72,.3,.72),P(a,b,.38),rz) for a in(-1.15,1.15) for b in(-.8,.8)]; [B.box('win',(.1,.35,.25),P(1.81,b,.95),rz) for b in(-.55,.55)]
def fill(dark=False,gap=9.5,behind=30,seed=7,ymin=9,xmax=52,z=0,near=True,k=None):
    q=np.random.default_rng(seed); B=MB(); rows=[(ymin+2.5,8.0),(ymin+12.5,8.0),(ymin+22.5,7.8),(ymin+33,7.6),(ymin+45,8.2),(ymin+58,9)]
    for j,(y,st) in enumerate(rows):
        B.box('rod',(2*xmax+30,3.2,.05),(0,y-4.6,.012+z)); x=-xmax+q.uniform(0,3)
        while x<xmax:
            far=y>behind
            if abs(x)>gap+3.2 or far: house(B,q,x,y+q.uniform(-.7,.7),q.uniform(-.06,.06),1.0+.05*j); q.random()<.75 and (abs(x+st/2)>gap or far) and tree(B,q,x+st/2,y-1.6+q.uniform(-.6,.6),q.uniform(.8,1.15))
            x+=st+q.uniform(-.3,.9)
        for x in np.arange(-xmax,xmax,13.0): X=x+q.uniform(-3,3); (abs(X)>gap+2 or y>behind) and q.random()<.7 and car(B,q,X,y-4.6,0 if q.random()<.5 else pi)
        for x in np.arange(-xmax,xmax,1.1): (abs(x)>gap or y>behind) and B.box('fen',(.22,.12,1.0),(x,y-3.0,.5))
        for sd in(-1,1): (gap<xmax) and B.box('fen',(xmax-gap,.10,.12),(sd*(gap+xmax)/2,y-2.93,.72))
        for x in np.arange(-xmax+4,xmax,15.0): (abs(x)>gap+1 or y>behind) and (B.box('st',(.16,.16,4.6),(x,y-3.3,2.3)),B.ball('lamp',.36,(x,y-3.3,4.8),1,8))
    if near:
        for sd in(-1,1):
            for y in(ymin-7,ymin-2.5): tree(B,q,sd*(gap+q.uniform(1,2.5)),y,q.uniform(.8,1.1))
            for _ in range(7): B.ball('lf%d'%q.integers(3),q.uniform(.5,.95),(sd*(gap+q.uniform(-.6,7)),ymin-q.uniform(.6,8),.25),.75)
            house(B,q,sd*(gap+5.0),ymin-5.5,sd*-.35,1.0); house(B,q,sd*(gap+12.5),ymin-4.5,sd*-.25,1.0)
    k=k or (.42 if dark else 1.0); M={n:mat(n,c,0,k) for n,c in {**WALL,**ROOF,**OTH}.items()}; M['win']=mat('win',(255,214,120),2.3 if dark else .30); M['lamp']=mat('lamp',(255,232,170),3.2 if dark else .5)
    if z: [o.__setattr__('location',(0,0,z)) for o in ()]
    B.done(M); return B
def school(x=0,y=19,w=34,dark=False,name='TOWN SCHOOL',font=None):
    """a real school: three floors, long rows of windows, entrance hall with columns and steps, clock, flag, yard with a bus, a hoop and a fence; front faces -Y"""
    import kit as K, world
    B=MB(); d=9; f=y-d/2; h=12.6; BR='brick'; B.box(BR,(w,d,h),(x,y,h/2)); B.box('stone',(w+.5,d+.5,1.0),(x,y,.5)); B.box('stone',(w+.9,d+.9,.7),(x,y,h+.2)); B.box('roofs',(w-1,d-1,.5),(x,y,h+.7))
    for z in(4.75,8.65): B.box('stone',(w+.3,d+.3,.34),(x,y,z))
    q=np.random.default_rng(3)
    for k in range(3):
        for i in range(int((w-9)/2.05)+1):
            u=-w/2+1.5+i*2.05*(w-3)/(2.05*int((w-9)/2.05)) ; z=2.75+3.9*k
            if abs(u)<4.6: continue
            B.box('stone',(1.62,.16,2.45),(x+u,f-.04,z)); B.box('win' if q.random()<(.6 if dark else .3) else 'glass',(1.34,.16,2.15),(x+u,f-.10,z)); B.box('stone',(.09,.06,2.15),(x+u,f-.20,z)); B.box('stone',(1.34,.06,.09),(x+u,f-.20,z+.35)); B.box('stone',(1.85,.42,.16),(x+u,f-.18,z-1.3))
    for _ in range(260): B.box('brick2',(.62,.05,.22),(x+q.uniform(-w/2+.5,w/2-.5),f-.02,q.uniform(1.3,h-.3)))
    # entrance hall
    e=f-1.5; B.box(BR,(9.2,3.6,14.6),(x,f-.1,7.3)); B.roof('stone',10.4,4.4,3.0,(x,f-.1,14.5)); B.roof(BR,8.6,4.5,2.3,(x,f-.1,14.7)); g=f-1.94
    for sd in(-1,1):
        for u in(1.9,3.9): B.box('stone',(.62,.62,5.6),(x+sd*u,g-1.5,3.6)); B.box('stone',(.95,.95,.35),(x+sd*u,g-1.5,6.3)); B.box('stone',(.95,.95,.35),(x+sd*u,g-1.5,.95))
    B.box('stone',(9.6,2.8,.8),(x,g-1.1,6.8)); [B.box('stone',(10.4-.5*i,.9,.28),(x,g-3.6+.75*i,.14+.28*i)) for i in range(4)]; B.box('stone',(9.0,2.6,1.1),(x,g-1.0,.55))
    for sd in(-1,1): B.box('doorc',(1.55,.16,3.5),(x+sd*.82,g-.06,2.85)); B.box('glass',(1.0,.10,1.5),(x+sd*.82,g-.16,3.4)); B.box('gold',(.10,.16,.6),(x+sd*.22,g-.18,2.7))
    for u in(-2.9,2.9): B.box('stone',(1.7,.14,2.6),(x+u,g-.04,3.1)); B.box('win',(1.4,.14,2.3),(x+u,g-.10,3.1))
    for u in(-2.9,0,2.9): B.box('stone',(1.8,.14,2.3),(x+u,g-.04,9.1)); B.box('glass',(1.5,.14,2.0),(x+u,g-.10,9.1)); B.box('stone',(.09,.05,2.0),(x+u,g-.18,9.1))
    B.box('board',(8.4,.22,1.35),(x,g-.12,11.5)); B.box('gold',(8.7,.16,1.65),(x,g-.06,11.5))
    # clock, flag, bell
    B.box('stone',(.9,.9,5.2),(x,f,18.2)) if False else None; B.box('steel',(.16,.16,10.5),(x+13,f-6,5.2)); B.box('red',(2.7,.06,1.6),(x+14.45,f-6,9.5)); B.ball('gold',.22,(x+13,f-6,10.55),1)
    # yard: path, lawn, fence with a gate, trees, bus, hoop, benches
    B.box('path',(7.5,11,.06),(x,g-9.0,.03)); [B.box('fence',(.10,.10,2.2),(x+u,g-14.2,1.1)) for u in np.arange(-w/2-3,w/2+3.1,.62) if abs(u)>4.2]; [B.box('fence',((w/2+3-4.2),.10,.14),(x+sd*((w/2+3+4.2)/2),g-14.2,z)) for sd in(-1,1) for z in(.45,1.9)]; [B.box(BR,(1.0,1.0,2.9),(x+sd*4.2,g-14.2,1.45)) for sd in(-1,1)]; [B.box('stone',(1.3,1.3,.35),(x+sd*4.2,g-14.2,3.0)) for sd in(-1,1)]
    bx,by=x-w/2+5.5,g-7.0; B.box('bus',(8.6,2.6,2.3),(bx,by,2.0)); B.box('bus',(1.5,2.4,1.2),(bx+4.9,by,1.4)); B.box('bus',(8.2,2.4,.4),(bx,by,3.3)); B.box('rub',(8.7,2.66,.16),(bx,by,1.75)); [B.box('glass',(1.05,2.7,.85),(bx-3.4+1.28*i,by,2.55)) for i in range(6)]; [B.box('rub',(1.1,2.8,1.1),(bx+a,by,.6)) for a in(-2.7,3.0)]
    hx=x+w/2-4.5; B.box('steel',(.2,.2,5),(hx,g-6,2.5)); B.box('stone',(2.7,.12,1.8),(hx,g-6.2,5.2)); B.box('red',(.95,.8,.10),(hx,g-6.7,4.6)); [(B.box('dk',(2.4,.7,.14),(x+u,g-6.5,.75)),B.box('dk',(2.4,.12,.6),(x+u,g-6.1,1.15)),B.box('steel',(2.2,.5,.7),(x+u,g-6.4,.36))) for u in(-6.2,6.2)]
    for u in(-w/2-1.5,-w/2+.8 if False else -9.0,9.0,w/2+1.5): tree(B,q,x+u,g-4.6,1.25)
    k=.42 if dark else 1; C=dict(brick=(196,92,70),brick2=(214,116,88),stone=(244,232,208),roofs=(110,100,110),glass=(160,214,246),doorc=(44,96,170),gold=(246,190,70),board=(36,70,120),steel=(176,182,196),red=(226,56,62),path=(226,208,182),fence=(54,62,84),bus=(255,196,40),rub=(36,36,44),dk=(140,92,60),lf0=(86,170,84),lf1=(120,196,92),lf2=(60,140,96)); M={n:mat('s_'+n,c,0,k) for n,c in C.items()}; M['win']=mat('s_win',(255,222,150),2.0 if dark else .35); B.done(M)
    import world; from common import text
    wm=mat('s_txt',(255,246,224),.9 if dark else .25); text(name,1.02,wm,(x,g-.27,11.5),depth=.03); cl=mat('s_clk',(255,250,236),1.2 if dark else .2); ink=mat('s_ink',(40,34,50))
    K.cyl('sck',1.05,.14,mat('s_ckr',(246,190,70)),loc=(x,g-.40,15.35),rot=(pi/2,0,0),seg=40); K.cyl('sck2',.90,.16,cl,loc=(x,g-.43,15.35),rot=(pi/2,0,0),seg=40); K.box('sh1',(.10,.05,.62),ink,loc=(x+.14,g-.54,15.58),rot=(0,.45,0),bev=.01); K.box('sh2',(.08,.05,.80),ink,loc=(x-.28,g-.55,15.12),rot=(0,-2.2 if False else .95,0),bev=.01)
def drop_house(x0,x1,y0,y1):
    """takes the story's small house out (by place)"""
    n=0
    for o in list(bpy.data.objects):
        if o.type=='MESH' and not o.parent and not o.animation_data:
            v=[o.matrix_world@__import__('mathutils').Vector(c) for c in o.bound_box]; c=sum((a for a in v),v[0]*0)/8; s=max(a.x for a in v)-min(a.x for a in v)
            if x0<c.x<x1 and y0<c.y<y1 and s<9 and o.name.split('.')[0] in('house','beam','gable','hdoor','winf','win','chim','sign','text','w','gw'): bpy.data.objects.remove(o); n+=1
    return n
def magic(dark,outdoor=True,seed=3,tall=1):
    """the owner, 1 Jan: "town me aura wale reel se thoda VFX": light bands in the sky, shafts of light over far roofs, glowing dust in the air"""
    import importlib.util as u; sp=u.spec_from_file_location('fvfx','{ROOT}/ae-mcp/block-reels/film1/lib/vfx.py'); X=u.module_from_spec(sp); sp.loader.exec_module(X)
    sk=[o for o in bpy.data.objects if o.name.startswith('sky')]; yy=min([min((o.matrix_world@v.co).y for v in o.data.vertices) for o in sk if o.type=='MESH'] or [70]); w=max([(o.matrix_world@v.co).y for o in sk if o.type=='MESH' for v in o.data.vertices] or [70])
    if outdoor: X.aurora(min(66 if dark else 64,yy-7.5),30 if dark else 34,seed); X.pillars(((-30,44,'gold',56*tall),(28,48,'blue',50*tall),(-50,56,'violet',58*tall),(48,58,'green',48*tall))); X.motes(150,((-14,14),(-7,22),(.3,10)),seed)
    else: X.motes(70,((-9,9),(-5,4.4),(.5,9)),seed)
# what each finished story gets: (dark, free middle) or a function
TOWN={'green:garden':(0,9.5),'midnight:street_dark':(1,12),'hide:street_dark':(1,11),'flat:street_dark':(1,11),'flat:street_day':(0,11),'glow:street_dark':(1,11),'words:garden_day':(0,10),'fear:yard_eve':(1,10),'smile:gym_eve':(0,15),'dadi2:sq_dark':(1,13),'box:pool_day':(0,12),'dj:party_dark':(1,20),'zed:street_dark':None}
def dress(reel,sset):
    k=f'{reel}:{sset}'
    if k=='dream:town_day': drop_house(-16,15.5,8.5,18); school(-.2,22,34); fill(False,19,38); magic(False); return 'school'
    if k=='dream:sky_eve':      # the sea of clouds has to reach the sides of the wide picture too
        import kit as K; m=bpy.data.materials['glow_sea']; q=np.random.default_rng(6)
        for i in range(210): y=q.uniform(-1,52); x=q.choice([-1,1])*q.uniform(3.2+y*.45,15+y*1.6); z_=q.uniform(1.0,2.0)*(1+y*.03); K.ball('sea',(z_*1.7,z_*1.3,z_*.8),m,loc=(float(x),float(y),float(-.7-z_*.35+q.uniform(-.3,.4)))).visible_shadow=False
        for x in np.arange(-11,11.1,.9): K.ball('sea',(1.5,1.3,.85),m,loc=(float(x),float(q.uniform(-1.6,1.2)),float(-2.15+q.uniform(-.25,.2)))).visible_shadow=False
    for o in bpy.data.objects:
        if o.name.split('.')[0] in('sky','sky_top'): o.scale.x*=2.6      # the picture is three times as wide now
    if k=='zed:street_dark': fill(False,14.5,52,ymin=8,xmax=60,near=False,k=.72); magic(True,tall=3); return 'town'
    if k=='zed:moon_dark': return 'moon'
    if k=='dadi2:street_day': fill(False,21,40,ymin=7,xmax=60,near=False); magic(False); return 'town'
    if k.startswith('lightning:'): fill(True,11,22,ymin=8); return 'town'
    t=TOWN.get(k)
    if t: fill(bool(t[0]),t[1]); magic(bool(t[0])); return 'town'
    magic(False,False,sum(map(ord,k))); return 'dust'
