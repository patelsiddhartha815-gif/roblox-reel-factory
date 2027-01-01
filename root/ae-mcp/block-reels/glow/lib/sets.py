"""glow: a blue night where people shine gold. Street with a moon (street_dark), the class before the test (class_dark), Sam's room at nine (bed_dark), Grandpa's window from outside (win_dark), Grandpa's room with labels on everything (gramps_dark)"""
import bpy,math,numpy as np
from math import sin,cos,pi
import kit as K,world as W
from common import *; from rooms import *
O=bpy.data.objects
def nightsky(y=70,z1=40,moon=(6.5,26,3.0)):
    sky(y,(92,120,206),(44,58,142),(18,22,72),-6,z1,120); q=np.random.default_rng(4); st=K.mat('glow_star',(255,244,214),emit=2.6)
    [K.ball('star',(r,.05,r),st,loc=(x,y-3,z)) for x,z,r in zip(q.uniform(-26,26,70),q.uniform(9,z1,70),q.uniform(.06,.17,70))]
    if moon: K.ball('moon',(moon[2],.2,moon[2]),K.mat('glow_moon',(255,240,200),emit=1.7),loc=(moon[0],y-4,moon[1])); [cloud(x,y-5,z,s,(96,112,190)) for x,z,s in((-15,19,2.8),(15,17,3.0))]
HS=((-5.9,7,1.0,(150,140,206),'teal'),(6.0,11,1.05,(206,150,176),'pur'),(-6.2,18,1.1,(130,170,206),'red'),(6.3,24,1.2,(206,180,140),'blue'),(-6.6,31,1.2,(190,150,200),'teal'))
def lit(hs,which):
    g=K.mat('glow_win',(255,206,120),emit=2.2); [K.box('w',(1.22*s,.06,1.22*s),g,loc=(x+q*1.95*s,y-2.13*s,2.7*s),bev=.02) for i,(x,y,s,c,r_) in enumerate(hs) for q in(-1,1) if (i,q) in which]
def street():
    m=mats((80,70,104)); nightsky(); K.box('ground',(140,130,.4),K.mat('grass',(70,104,110),.9),loc=(0,34,-.2)); K.box('road',(5.4,130,.06),K.mat('road',(96,98,142),.9),loc=(0,34,.02)); [K.box('ln',(.22,1.4,.02),m['cream'],loc=(0,y,.07)) for y in np.arange(-6,60,3)]; [K.box('kerb',(.35,130,.22),K.mat('kerb',(150,150,190),.8),loc=(q*2.85,34,.08),bev=.04) for q in(-1,1)]
    for x,y,s,c,r_ in HS: house(m,x,y,s,c,r_)
    lit(HS,((0,1),(1,-1),(1,1),(2,1),(3,-1),(4,1))); h=K.mat('hedge',(54,96,104),.9); [bush(x,y,0,1.0,h,int(abs(x*3+y))) for x,y in((-7.6,3.4),(7.4,6),(4.3,6.2),(-4.2,12.8),(4.4,18))]; f=W.timber('fencew',(170,170,220)); [K.box('fp',(.30,.16,1.6),f,loc=(x,3.9,.8),bev=.05) for x in np.arange(-9,9.1,.9) if abs(x)>3.4]; [K.box('fr',(5.6,.10,.18),f,loc=(sd*6.3,4.02,z),bev=.03) for sd in(-1,1) for z in(.5,1.15)]
    for x,y in((-3.5,9.5),(3.6,15)): K.cyl('lp',.10,7.2,m['ink'],loc=(x,y,3.6)); K.ball('lb',(.42,)*3,K.mat('glow_l',(255,226,150),emit=2.6),loc=(x,y,7.4))
    night(190,470,130,.22,.26,(.66,.76,1),(.55,.70,1)); W.area('sk',(0,26,26),(0,8,0),2400,14,(.50,.62,1),False)
def klass():
    m=classroom((82,104,176),(38,52,92),[('TEST',1.35,-1.55,7.0,'chy'),('TODAY!',.55,-1.55,5.9,'chalk')],('red','yel'),flags=False,desks=False); night(190,400,130,.06,.24,(.78,.84,1),(.60,.72,1)); W.area('wl',(0,1.5,9),(0,5.3,6),200,4,(.72,.80,1),False)
def moonwin(x0=-1.75,x1=1.75,z0=3.55,z1=7.35):
    nightsky(40,24,(.55,7.6,.95)); K.box('ground',(90,40,.4),K.mat('grass',(70,104,110),.9),loc=(0,26,-.2)); K.box('mul',(.12,.2,z1-z0),K.mat('trim',(255,240,218),.55),loc=(0,5.3,(z0+z1)/2)); K.box('mul',(x1-x0,.2,.12),K.mat('trim',(255,240,218),.55),loc=(0,5.3,(z0+z1)/2))
def bed():
    m=living((84,100,182),(72,88,166),'yel','blue',win=True,outside=False,furniture=False); moonwin(); clock(m,-3.55,5.0,6.6,-pi/2,0,1.7); bl=K.mat('quilt',(240,110,100),.9,sheen=.2); K.box('bedf',(4.0,4.4,1.1),m['WD'],loc=(4.3,2.6,.75),bev=.1); K.box('matt',(3.7,4.3,.6),m['cream'],loc=(4.3,2.5,1.5),bev=.2,seg=5); K.box('quilt',(3.9,3.0,.5),bl,loc=(4.3,1.7,1.72),bev=.2,seg=5); K.box('pil',(2.4,.9,.5),m['cream'],loc=(4.3,4.1,2.05),rot=(.3,0,0),bev=.2,seg=5); K.box('hb',(4.2,.3,3.2),m['WD'],loc=(4.3,4.85,1.6),bev=.12)
    shelf(m,2.9,4.75,5.4,11,3); frame(4.3,5.0,7.9,1.6,1.3,m['gold'],None,m['pink']); K.box('nst',(1.5,1.2,2.0),m['WD'],loc=(-4.9,4.2,1.0),bev=.08); K.ball('bear',(.5,.42,.5),K.mat('bear',(190,130,84),.95,sheen=.3),loc=(-4.9,4.1,2.45)); K.ball('bearh',(.38,.34,.36),K.mat('bear',(190,130,84),.95,sheen=.3),loc=(-4.9,4.0,3.15)); [K.ball('be',(.14,.1,.14),K.mat('bear',(190,130,84),.95,sheen=.3),loc=(-4.9+a,4.0,3.48)) for a in(-.28,.28)]
    K.box('arms',(3.3,1.9,1.3),m['teal'],loc=(-4.9,1.4,.9),bev=.28,seg=5); K.box('armb',(3.3,.7,3.6),m['teal'],loc=(-4.9,2.2,2.4),bev=.3,seg=5)
    night(170,420,120,.05,.22,(.70,.80,1),(.55,.70,1)); W.area('moonl',(0,7.5,8),(0,0,2),700,2.4,(.66,.78,1),True); W.area('wl',(0,1.6,8.8),(0,5.3,5),170,4,(.70,.78,1),False)
def label(t,x,y,z,rz=0,w=None):
    """a yellow note so that Grandpa knows what it is"""
    w=w or .34*len(t)+.35; K.box('note',(w,.05,.66),K.selflit(K.mat('note',(255,226,96),.9),.16),loc=(x,y,z),rot=(0,rz,0),bev=.01); text(t,.44,K.mat('ink',(34,30,40),.5),(x,y-.045,z-.01),rot=(pi/2,0,0))
def gstuff(m):
    b=K.mat('chairg',(190,86,74),.85,sheen=.3)
    for x in(-1.45,1.45): K.box('se',(2.5,2.0,1.2),b,loc=(x,1.5,.85),bev=.25,seg=5); K.box('bk',(2.5,.7,3.9),b,loc=(x,2.5,2.3),bev=.32,seg=5); [K.box('ar',(.42,1.9,2.0),b,loc=(x+q*1.28,1.4,1.1),bev=.18,seg=5) for q in(-1,1)]
def gramps():
    m=living((126,84,120),(112,72,108),'teal','red',win=True,outside=False,furniture=False); moonwin(); gstuff(m); clock(m,-3.5,5.0,7.2,-pi/2,0,1.5); label('CLOCK',-3.5,4.9,5.75); label('WINDOW',0,4.45,3.25); K.cyl('lf',.5,.1,m['brass'],loc=(3.9,3.4,.05)); K.cyl('lp',.05,4.8,m['brass'],loc=(3.9,3.4,2.4)); K.cyl('sh',.72,.95,K.mat('glow_shade',(255,206,140),emit=1.5),loc=(3.9,3.4,5.0),bev=.08); label('LAMP',3.9,2.62,4.15); shelf(m,3.0,4.75,7.4,9,7)
    K.box('tb',(1.7,1.5,.16),m['WD'],loc=(-3.9,1.6,2.1),bev=.05); [K.box('tl',(.14,.14,2.0),m['WD'],loc=(-3.9+a,1.6+b_,1.0),bev=.03) for a in(-.7,.7) for b_ in(-.6,.6)]; K.cyl('mug',.30,.55,m['teal'],loc=(-3.9,1.5,2.48),bev=.06); label('CUP',-3.9,.82,2.1)
    night(170,400,130,.04,.22,(.80,.80,1),(.60,.70,1)); W.area('wl',(0,1.8,8.8),(0,5.3,5),170,4,(.86,.78,1),False); W.area('lampl',(3.6,1.5,5.0),(0,0,3),120,1.2,(1,.76,.48),False)
def window():
    """from outside: wall at y=1, Grandpa behind the glass"""
    m=mats((90,76,110),(206,170,150)); K.box('ground',(60,40,.4),K.mat('grass',(70,110,112),.9),loc=(0,0,-.2)); b1=K.mat('bd',(146,140,206),.85); hole_wall(-13,13,14,1.2,.5,b1,-2.3,2.3,2.7,7.7)
    for z in np.arange(.3,13.5,.62):
        for a,c in((-13,-2.45),(2.45,13)) if 2.4<z<8 else ((-13,13),): W.beam((a,.90,z),(c,.90,z),.12,.56,b1)
    [K.box('wf',(.34,.8,5.4),m['trim'],loc=(q*2.4,.9,5.2),bev=.05) for q in(-1,1)]; [K.box('wf',(5.2,.8,.34),m['trim'],loc=(0,.9,z),bev=.05) for z in(2.6,7.8)]; K.box('sill',(5.8,1.2,.22),m['trim'],loc=(0,.5,2.45),bev=.05); K.box('mu',(.14,.2,5),m['trim'],loc=(0,1.25,5.2)); [K.cyl('cur',.24,5.0,m['teal'],loc=(sd*(2.0-.34*q),1.75,5.2),bev=.05) for sd in(-1,1) for q in range(2)]
    h=K.mat('hedge',(54,100,104),.9); [bush(x,-.2,0,1.0,h,int(x*3)+40) for x in(-6,-4.3,4.3,6)]; [flower(x,-.3,.2,1.3+.3*(i%2),m[c],.34) for i,(x,c) in enumerate(((-2.9,'red'),(-2.2,'yel'),(2.3,'pink'),(3.0,'yel')))]
    K.box('inw',(14,.3,12),K.mat('wallin',(190,120,110),.85),loc=(0,8.0,5)); K.box('inf',(14,7,.3),m['WD'],loc=(0,4.6,-.1)); ch=K.mat('chairg',(190,86,74),.85,sheen=.3); K.box('bk',(3.2,.7,4.6),ch,loc=(.3,5.0,3.6),bev=.3,seg=5); K.cyl('sh',.72,.95,K.mat('glow_shade',(255,206,140),emit=2.0),loc=(-1.75,5.6,5.9),bev=.08); K.cyl('lp',.05,5.6,m['brass'],loc=(-1.75,5.6,2.8)); frame(1.9,7.8,7.0,1.6,1.3,m['gold'],None,m['blue'])
    night(190,440,130,.18,.26,(.66,.76,1),(.55,.70,1)); W.area('ins',(0,2.6,7.6),(.2,5,4),230,2.6,(1,.78,.52),False)
W.SETS.clear(); W.SETS.update(street_dark=street,class_dark=klass,bed_dark=bed,win_dark=window,gramps_dark=gramps)
# ---------- props ----------
def bubble(kind):
    def f():
        e=K.empty('PROP_'+kind); w=K.mat('glow_bub',(244,248,255),.9,emit=.55); [K.ball('b',(r,.16,r*.9),w,e,(x,.12,z)) for x,z,r in((0,0,.95),(-.75,-.1,.62),(.75,-.05,.66),(-.35,.45,.62),(.40,.48,.62))]; [K.ball('b',(r,.12,r),w,e,(x,.1,z)) for x,z,r in((-.95,-1.10,.22),(-1.25,-1.50,.13))]
        if kind=='bh': r=K.mat('glow_heart',(255,70,100),.5,emit=.5); [K.ball('h',(.30,.14,.30),r,e,(a*.22,-.10,.16)) for a in(-1,1)]; K.box('h',(.43,.22,.43),r,e,(0,-.10,-.05),(0,pi/4,0),bev=.06)
        if kind=='bp': slice_(e,(0,-.12,0),.95)
        if kind=='bq': t=text('?',1.5,K.mat('glow_q',(60,90,200),.5,emit=.3),(0,0,0),depth=.05); t.parent=e; t.location=(0,-.15,0)
        return e
    return f
def slice_(e,p,k=1):
    c=K.mat('glow_chs',(255,206,70),.5,emit=.35); u=K.mat('glow_crs',(214,140,70),.7,emit=.25); r=K.mat('glow_pep',(226,60,50),.5,emit=.35); x,y,z=p; P=[(-.62,.42),(.62,.42),(0,-.72)]; K.new('sl',[(x+a*k,y-.06,z+b*k) for a,b in P]+[(x+a*k,y+.06,z+b*k) for a,b in P],[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],c,e,smooth=False); K.box('cr',(1.4*k,.24,.26*k),u,e,(x,y,z+.50*k),bev=.10*k,seg=5); [K.cyl('pp',.14*k,.06,r,e,(x+a*k,y-.08,z+b*k),(pi/2,0,0),bev=.02) for a,b in((-.24,.20),(.22,.18),(.0,-.18))]
def pizza():
    """a whole pizza on a tray, lying flat"""
    e=K.empty('PROP_pizza'); K.cyl('tr',1.05,.08,K.mat('steel',(150,160,186),.3),e,(0,0,0),bev=.03); K.cyl('cr',.95,.16,K.mat('crs',(214,140,70),.7),e,(0,0,.10),bev=.06); K.cyl('ch',.80,.06,K.mat('chs',(255,206,70),.5,emit=.1),e,(0,0,.20),bev=.02); [K.cyl('pp',.15,.05,K.mat('pep',(226,60,50),.5),e,(.5*cos(a),.5*sin(a),.24),bev=.02) for a in np.linspace(0,5.3,6)]; return e
def shades():
    e=K.empty('PROP_shd'); k=K.mat('shdm',(16,16,24),.12,spec=.8,coat=.8); [K.box('g',(.50,.08,.34),k,e,(a*.31,0,0),bev=.07,seg=4) for a in(-1,1)]; K.box('br',(1.24,.07,.08),k,e,(0,.01,.13),bev=.02); return e
def person(e,x,z,s,skin,hair,top,glas=False):
    y=-.03; B=lambda sz,m,p:K.box('pic',(sz[0]*s,.02,sz[1]*s),m,e,(x+p[0]*s,y-p[2],z+p[1]*s),bev=.012,seg=2); g=lambda n,c:K.mat('glow_'+n,c,.9,emit=.30); B((.52,.50),top,(0,-.42,0)); B((.46,.42),skin,(0,.08,.006)); B((.54,.18),hair,(0,.30,.012)); [B((.10,.24),hair,(q*.25,.16,.012)) for q in(-1,1)]; k=g('pk',(40,34,48)); [B((.06,.08),k,(q*.11,.08,.016)) for q in(-1,1)]; B((.16,.035),k,(0,-.05,.016)); [B((.16,.5),top,(q*.36,-.40,0)) for q in(-1,1)]
    [B((.035,.05),k,(q*.085,-.025,.017)) for q in(-1,1)]
    if glas: B((.46,.025),k,(0,.085,.013)); [B((.15,.15),g('ln',(190,220,250)),(q*.11,.08,.0145)) for q in(-1,1)]
def book():
    """open picture book: pages look along -Y, origin in the fold"""
    e=K.empty('PROP_book'); c=K.mat('cover',(216,62,72),.5,coat=.3); p=K.selflit(K.mat('pages',(255,246,224),.9),.14); g=lambda n,col:K.mat('glow_'+n,col,.9,emit=.30)
    K.box('co',(3.3,.10,2.2),c,e,(0,.10,0),bev=.05); [K.box('pg',(1.52,.10,2.0),p,e,(q*.78,.02,0),bev=.03) for q in(-1,1)]; K.box('grp',(1.36,.02,.34),g('gr',(120,200,110)),e,(.78,-.035,-.62),bev=.01); K.ball('sunp',(.16,.02,.16),g('sn',(255,196,60)),e,(1.28,-.04,.72))
    person(e,.50,-.06,.86,g('sk',(250,212,186)),g('wh',(206,206,220)),g('gn',(90,150,110)),True); person(e,1.12,-.22,.66,g('sk',(250,212,186)),g('bn',(146,88,50)),g('bl',(70,120,226)))
    for t_,z,sz in(('GRANDPA',.52,.25),('+',.16,.34),('SAM',-.28,.46)): t=text(t_,sz,K.mat('glow_tx',(60,60,150),.8,emit=.15),(0,0,0),(pi/2,0,0),.01); t.parent=e; t.location=(-.78,-.045,z)
    return e
def zed():
    e=K.empty('PROP_z'); t=text('Z',.9,K.mat('glow_z',(210,226,255),.6,emit=.7),(0,0,0),depth=.05); t.parent=e; return e
W.PROPS.clear(); W.PROPS.update(bh=bubble('bh'),bp=bubble('bp'),bq=bubble('bq'),pizza=pizza,shd=shades,book=book,z1=zed,z2=zed,z3=zed)
