"""Characters: block body, wrapped head, ribbon hair, painted clothes, bare block hands. Settings come from CAST in story.py."""
import bpy,math,os,numpy as np
from math import sin,cos,pi,radians as rad
from mathutils import Vector as V
import kit as K
from rig import Body
HA,HB,HC=.64,.61,.56; NH,NV=3.3,6.0      # head half sizes; how square the vertical corners and the top and bottom rims are
def sec(a): return (abs(sin(a)/HA)**NH+abs(cos(a)/HB)**NH)**(-1/NH)      # outline seen from above, a=0 is the front
_a=np.linspace(0,pi,721); _r=np.array([sec(a) for a in _a]); _x=_r*np.sin(_a); _y=-_r*np.cos(_a); ARC=np.r_[0,np.cumsum(np.hypot(np.diff(_x),np.diff(_y)))]
def head(name,parent,col):
    """flat sides, round vertical corners, flat jaw. The face is laid on by arc length, so eyes and lashes wrap round the corner."""
    N,Z=96,26; vs=[];uv=[];fs=[]
    zs=[]                                             # profile: flat sides, rounded rims
    for t in np.linspace(-pi/2,pi/2,Z+1): zs.append((np.sign(sin(t))*abs(sin(t))**(2/NV),abs(cos(t))**(2/NV)))
    for z,s in zs:
        for j in range(N):
            a=2*pi*j/N-pi; q=sec(a)*max(s,.001); vs.append((q*sin(a),-q*cos(a),z*HC)); uv.append((np.sign(a)*np.interp(abs(a),_a,ARC)/2+.5,z/2+.5))
    vs+=[(0,0,-HC),(0,0,HC)]; uv+=[(.5,0),(.5,1)]
    for i in range(Z):
        for j in range(N-1): a=i*N+j; fs.append((a,a+1,a+N+1,a+N))
        a=i*N+N-1; fs.append((a,i*N,i*N+N,a+N))
    m=bpy.data.materials.new('head_'+name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.extension='EXTEND'
    t.image=K.image(os.path.join(K.WORK,'faces',name,'0001.png'),sequence=True); iu=t.image_user; iu.frame_duration=9999; iu.frame_start=1; iu.frame_offset=0; iu.use_auto_refresh=True
    nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.60; b.inputs['Specular IOR Level'].default_value=.22; K.selflit(m)
    o=K.new('head_'+name,vs,fs,m,parent,uv,col=col); P=np.array(vs); o.shape_key_add(name='Basis')
    x,y,z=P.T; front=np.clip((-y-.1)/.3,0,1)
    def key(n,dx=0,dy=0,dz=0):
        k=o.shape_key_add(name=n); q=P+np.c_[np.zeros(len(P))+dx,np.zeros(len(P))+dy,np.zeros(len(P))+dz]; k.data.foreach_set('co',q.astype(np.float32).ravel()); k.slider_min=-2; k.slider_max=2; return k
    low=np.clip((.05-z)/.5,0,1); ch=np.exp(-(((np.abs(x)-.44)/.22)**2+((z+.22)/.16)**2))
    key('cheek',np.sign(x)*ch*.045,-ch*front*.05,ch*.035)                       # smile / blink pushes the cheeks out and up
    key('jaw',x*low*-.045,-low*front*.012,-low**1.4*.075)                         # speech drops the jaw
    key('squash',x*.055,y*.055,z*-.085); return o
# ---------- hair: broad flat ribbons from one crown point ----------
class Rib:
    def __init__(s,seed,crown=(0,.10,.74),ax=(.80,.80,.84),front=.70): s.r=np.random.default_rng(seed); s.V=[];s.F=[];s.U=[];s.T=[]; s.c=V(crown); s.ax=ax; s.fr=front
    def shell(s,az,ph,off=0):
        """ph 0 = top, 1 = equator (head centre height), >1 hangs. az 0 = front, + = +x"""
        k=min(ph,1)*pi/2; a,b,c=s.ax; f=max(0,cos(az))**2; b=b*(1-f)+s.fr*f; p=V((a*sin(k)*sin(az),-b*sin(k)*cos(az),c*cos(k)))
        n=V((p.x/a**2,p.y/b**2,p.z/c**2)).normalized()
        if ph>1: p.z-=(ph-1)*1.0
        return p+n*off
    def ribbon(s,P,w,tone,th=.030,peak=.38,root=.40,power=1.5,cup=.35,hint=None):
        n=len(P); i0=len(s.V); u=s.r.random(); T=np.linspace(0,1,n); wd=[]
        for q in T: wd.append((root+(1-root)*sin(min(q/peak,1)*pi/2)) if q<peak else max(.015,1-((q-peak)/(1-peak))**power))
        for i,p in enumerate(P):
            t=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); out=V((p.x,p.y,p.z*.8)) if hint is None else V(hint); out=(out-t*out.dot(t)).normalized(); sd=t.cross(out).normalized(); W=w*wd[i]; h=th*(.35+.65*wd[i])
            for a,b in((-1,-cup),(-.55,.30),(0,.85),(.55,.30),(1,-cup),(0,-.9)): s.V.append(p+sd*a*W+out*b*h); s.U.append((u+a*W*.42,1-T[i])); s.T.append(tone)
        for i in range(n-1):
            for j in range(6): a=i0+i*6+j; b=i0+i*6+(j+1)%6; s.F.append((a,b,b+6,a+6))
        s.F.append(tuple(i0+j for j in range(6))[::-1]); s.F.append(tuple(i0+(n-1)*6+j for j in range(6)))
    def lock(s,az,end,w,tone=None,off=.0,puff=.05,sw=0,flick=0,lift=0,start=.05,n=16,curl=0,**k):
        """crown -> end elevation; sw sideways drift, flick kicks the tip outwards, lift kicks it up"""
        r=s.r; tone=r.uniform(.50,1.18) if tone is None else tone; P=[]; s.k=getattr(s,'k',0)+1; off+=.0016*(s.k%23)
        for i in range(n):
            q=i/(n-1); ph=start+(end-start)*q; a=az+sw*q**1.6+curl*sin(q*pi); p=s.shell(a,ph,off+puff*sin(min(1,q*1.15)*pi)); b=max(0,(q-.55)/.45)**1.8; h=V((sin(a),-cos(a),0)); p+=h*flick*b+V((0,0,lift*b)); P.append(p.lerp(s.c+(p-s.c)*.25,max(0,1-q*5)))
        s.ribbon(P,w,tone,**k); return P
    def cap(s,lo_front,lo,off=-.05):
        A,Z=56,16; i0=len(s.V)
        for i in range(Z+1):
            for j in range(A): az=2*pi*j/A; f=.5+.5*cos(az); e=lo*(1-f**2)+lo_front*f**2; s.V.append(s.shell(az,max(.001,e*i/Z),off)); s.U.append((j/A*5,1-.5*i/Z)); s.T.append(.40)
        for i in range(Z):
            for j in range(A): a=i0+i*A+j; b=i0+i*A+(j+1)%A; s.F.append((a,b,b+A,a+A))
    def build(s,name,m,parent,col):
        o=K.new('hair_'+name,s.V,s.F,m,parent,s.U,col=col); at=o.data.attributes.new('tone','FLOAT','POINT'); at.data.foreach_set('value',s.T); o.modifiers.new('e','EDGE_SPLIT').split_angle=rad(75); return o
def hairmat(name,dark,mid,light,glow=.06):
    m=bpy.data.materials.new('hair_'+name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; lk=nt.links.new; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.42; b.inputs['Specular IOR Level'].default_value=.42
    t=N.new('ShaderNodeTexImage'); t.image=K.image(os.path.join(K.ASSETS,'strand.png'),True); at=N.new('ShaderNodeAttribute'); at.attribute_name='tone'
    mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; lk(t.outputs[0],mu.inputs[0]); lk(at.outputs['Fac'],mu.inputs[1]); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.12; e[0].color=K.lin(dark); e[1].position=.86; e[1].color=K.lin(light); e.new(.48).color=K.lin(mid)
    lk(mu.outputs[0],r.inputs[0]); lk(r.outputs[0],b.inputs['Base Color']); return K.selflit(m,glow)
def hair_messy(name,c,parent,col):
    """short and windswept, flicks out at the sides"""
    h=Rib(6,crown=(.02,.06,.94),ax=(.86,.84,.95),front=.72); r=h.r; h.cap(.70,1.32)
    for i in range(30):
        az=2*pi*i/30-pi; f=abs(az)<.95; h.lock(az+r.normal(0,.05),.94 if f else r.uniform(1.25,1.52),.20,off=0,puff=.03,sw=.10,flick=.02 if f else .06,tone=r.uniform(.45,.8))
    for i in range(40):
        az=2*pi*i/40-pi+r.normal(0,.07)
        if abs(az)<.80: continue
        side=abs(abs(az)-pi/2)<.34; h.lock(az,r.uniform(.66,.82) if side else r.uniform(.85,1.42),r.uniform(.11,.19),off=.04,puff=.12,sw=r.uniform(-.40,.40),flick=r.uniform(.20,.50),lift=r.uniform(.04,.32),power=1.15,peak=.32)
    for az,e,w,sw in((-.92,1.14,.14,-.14),(-.70,1.03,.15,.24),(-.46,.97,.16,-.26),(-.22,1.03,.13,.28),(-.02,.95,.16,-.28),(.20,1.04,.13,.26),(.42,.96,.16,-.22),(.64,1.05,.15,.24),(.88,1.15,.14,.14)): h.lock(az,e,w,off=.05,puff=.09,sw=sw,flick=.03,power=1.25,curl=.14*np.sign(sw),tone=r.uniform(.5,1.25))
    for az,e,w,sw in((-.60,.82,.14,.85),(.12,.88,.17,-.95),(.60,.80,.13,-.65),(1.25,.66,.14,.5),(-1.35,.68,.14,-.5),(2.3,.8,.16,.4),(-2.3,.8,.16,-.4),(3.0,.7,.15,.5)): h.lock(az,e,w,off=.11,puff=.17,sw=sw,flick=.12,lift=.04,tone=r.uniform(.8,1.3),power=1.15)
    for az,l,sw,e in((-.9,.34,-.6,.55),(.5,.40,.7,.5),(2.0,.30,.5,.6),(-2.2,.34,-.5,.55),(1.2,.26,.4,.62),(-.2,.30,-.9,.45)): h.lock(az,e,.075,off=.12,puff=.24,sw=sw,flick=.42,lift=l,power=1.1,th=.02)
    return h.build(name,hairmat(name,*c),parent,col)
def hair_bob(name,c,parent,col,tail=False):
    """curtain fringe and long side locks; tail adds a high ponytail"""
    h=Rib(23,crown=(-.10,.10,.93),ax=(.82,.82,.94),front=.71); r=h.r; h.cap(.62,1.25)
    for i in range(34):
        az=2*pi*i/34-pi
        if abs(az)<1.0: h.lock(az,.86,.17,puff=.03,sw=.05*np.sign(az),tone=r.uniform(.5,.8))
        else: h.lock(az,1.28+.10*cos(az*2),.17,puff=.04,sw=r.normal(0,.05),flick=-.08,tone=r.uniform(.5,.95))
    for i in range(26):                                # loose outer layer
        az=2*pi*i/26-pi+r.normal(0,.08)
        if abs(az)<1.2: continue
        h.lock(az,r.uniform(.95,1.5),r.uniform(.10,.17),off=.05,puff=.11,sw=r.uniform(-.25,.25),flick=r.uniform(.05,.26),lift=r.uniform(0,.12),power=1.2)
    for sd in(-1,1):                                   # curtain fringe
        for q,(a,e,w,sw,t) in enumerate(((.06,.93,.13,.30,.70),(.20,.99,.16,.44,1.1),(.40,1.03,.17,.46,.62),(.60,1.10,.17,.40,1.15),(.80,1.22,.15,.30,.8))): h.k=0; h.lock(sd*a-.10,e+r.uniform(-.03,.03),w,n=30,off=.055+.024*(4-q)+.012*(sd>0),puff=.12,sw=sd*sw,flick=.05,power=1.25,curl=-sd*.06,tone=t+r.uniform(-.08,.08))
        for q,(a,e,w,fl,t) in enumerate(((1.00,1.80,.12,.26,1.15),(1.12,2.00,.16,.42,.7),(1.28,1.88,.15,.48,1.05),(1.46,1.66,.15,.46,.6),(1.64,1.5,.14,.40,.95),(.92,1.55,.08,.02,.9))): h.k=0; h.lock(sd*a,e,w,off=.030+.021*(q*2%5),puff=.10,sw=sd*.12,flick=fl,lift=.05,n=24,power=1.2,curl=-sd*.14,tone=t)
    for az,e,sw,w in((-.45,.66,-.7,.13),(.35,.70,.8,.15),(-1.5,.78,-.4,.13),(1.6,.78,.4,.13),(.05,.60,.9,.10)): h.k=0; h.lock(az,e,w,n=26,off=.20,puff=.07,sw=sw,flick=.16,lift=.06,power=1.15)
    for az,l,sw in((.3,.26,.9),(-.5,.22,-.8),(1.0,.24,.6),(-1.4,.2,-.4)): h.lock(az,.50,.055,off=.12,puff=.20,sw=sw,flick=.30,lift=l,power=1.1,th=.018)
    B=V((.16,.62,.80)); q=h.r
    for j in range(30 if tail else 0):
        u=2*pi*j/30; rr=.10+.26*q.random(); P=[]; L=q.uniform(1.4,2.2); sw=q.uniform(-.15,.35)
        for i in range(18):
            t=i/17; g=sin(min(1,t*1.5)*pi/2); P.append(B+V((.10+.60*t+sw*t*t+cos(u)*rr*g*1.35,.10+.62*sin(t*1.7)+sin(u)*rr*g*1.2,.46*sin(min(1,t*2.6)*pi/2)-L*max(0,t-.18)**1.35+sin(u)*rr*g*.5)))
        h.ribbon(P,q.uniform(.11,.20),q.uniform(.5,1.2),th=.035,peak=.40,root=.25,power=1.2,hint=(cos(u)+.3,sin(u)*.6+.2,.4))
    return h.build(name,hairmat(name,*c),parent,col)
# ---------- clothes ----------
def fleece(name,col):
    m=K.mat(name,col,.95,spec=.08,sheen=.25); nt=m.node_tree; N=nt.nodes; v=N.new('ShaderNodeTexVoronoi'); v.feature='SMOOTH_F1'; v.inputs['Smoothness'].default_value=.35; v.inputs['Scale'].default_value=24; tc=N.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],v.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.invert=True; bp.inputs['Strength'].default_value=.42; bp.inputs['Distance'].default_value=.03; nt.links.new(v.outputs['Distance'],bp.inputs['Height']); nt.links.new(bp.outputs[0],N['Principled BSDF'].inputs['Normal'])
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=K.lin(col); r.color_ramp.elements[1].color=K.lin([x*.70 for x in col]); r.color_ramp.elements[0].position=.15; r.color_ramp.elements[1].position=.75; nt.links.new(v.outputs['Distance'],r.inputs[0]); nt.links.new(r.outputs[0],N['Principled BSDF'].inputs['Base Color']); return K.selflit(m,.16)
def cloth(name,part,bump=.5,glow=.10):
    p=lambda k:os.path.join(K.WORK,'cloth',f'{name}_{part}_{k}.png'); m=bpy.data.materials.get(f'cloth_{name}_{part}')
    if m: return m
    m=bpy.data.materials.new(f'cloth_{name}_{part}'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.86; b.inputs['Specular IOR Level'].default_value=.18; b.inputs['Sheen Weight'].default_value=.06
    t=N.new('ShaderNodeTexImage'); t.image=K.image(p('a')); h=N.new('ShaderNodeTexImage'); h.image=K.image(p('h'),True); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02
    nt.links.new(h.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); nt.links.new(t.outputs[0],b.inputs['Base Color']); return K.selflit(m,glow)
def antennas(name,cols,H,k):      # {BRAND} 31 Dec: little aliens
    m=K.mat('ant_'+name,cols[1],.5,coat=.4); g=K.mat('glow_an'+name,cols[2],emit=2.6)
    for sd in(-1,1): K.roll('ant',[(sd*.28,0,.5),(sd*.42,.02,.9),(sd*.62,-.04,1.22)],.045,.045,m,H,k,n=24,k=8); K.ball('antb',(.15,)*3,g,H,(sd*.62,-.04,1.28),col=k)
HAIR={'antennas':antennas,'messy':hair_messy,'bob':hair_bob,'ponytail':lambda *a:hair_bob(*a,tail=True)}
def actor(name,c):
    """build one character from its CAST entry -> Body (with .head for the face)"""
    b=Body(name,HC+.05,c.get('scale',1)); k=b.col; T=b.j['torso']; H=b.j['head']; skin=K.selflit(K.mat('skin_'+name,c['skin'],.62,spec=.22)); extra=c.get('extras',())
    hs={q:K.selflit(K.mat(f'skin_{name}_{q}',c['skin'],.62,spec=.22)) for q in('R','L')}; b.skins=dict(face=skin,**hs); b.tint=(c['skin'],c.get('turn',(104,196,72)))
    b.head=head(name,H,k); HAIR[c['hair']['style']](name,[c['hair'][q] for q in('dark','mid','light')],H,k)
    if c['top']['kind']=='leather':
        for q in('body','arm'): z=cloth(name,q).node_tree.nodes['Principled BSDF']; z.inputs['Roughness'].default_value=.36; z.inputs['Specular IOR Level'].default_value=.62; z.inputs['Coat Weight'].default_value=.35; z.inputs['Coat Roughness'].default_value=.28
    K.garment('body',2.0,1.0,0,2.0,cloth(name,'body'),T,col=k); K.cyl('neck',.40,.20,skin,T,(0,0,2.03),bev=.03,col=k)
    if 'fleece collar' in extra:
        ring=[(-.34,-.60,1.34),(-.46,-.62,1.58),(-.68,-.56,1.80),(-.88,-.30,1.95),(-.86,.10,2.00),(-.62,.46,2.05),(0,.54,2.06),(.62,.46,2.05),(.86,.10,2.00),(.88,-.30,1.95),(.68,-.56,1.80),(.46,-.62,1.58),(.34,-.60,1.34)]
        K.roll('collar',ring,.15,.20,fleece('fleece_'+name,c.get('fleece',(250,236,212))),T,k,lump=.050,n=260,k=44)
    if 'hair clips' in extra:
        for j in range(2): K.box('clip',(.30,.05,.055),K.mat('clip',(255,206,92),.3,spec=.6),H,(-.72,-.66,.30-j*.10),(.0,-.30,-.70),bev=.02,col=k)
    if 'icing' in extra:      # {BRAND}: the clue on the sister's cheek
        im=K.mat('icing_face',(255,150,180),.35,coat=.4)
        for x,z,s in((.335,-.33,.055),(.39,-.29,.04),(.30,-.37,.032)): K.ball('icing',(s,.022,s*.8),im,H,(x,-.585,z),col=k)
    if 'medal' in extra:      # {BRAND}: gold medal on a red ribbon
        rd=K.mat('medal_red',(226,40,56),.5); [K.box('ribbon',(.16,.03,1.15),rd,T,(sd*.27,-.535,1.50),(0,sd*.48,0),bev=.01,col=k) for sd in(-1,1)]
        K.cyl('medal',.34,.09,K.mat('medal_gold',(255,196,50),.25,coat=.6,spec=.6),T,(0,-.58,.92),(pi/2,0,0),bev=.03,col=k); K.cyl('medal_in',.24,.04,K.mat('medal_in',(255,226,120),.3,coat=.5),T,(0,-.635,.92),(pi/2,0,0),bev=.01,col=k)
    if 'shades' in extra:      # {BRAND} 31 Dec: dark glasses, they ride on an empty so a shot can lift them
        e=b.shades=K.empty(name+'_shades',H,(0,0,0),k); e.rotation_mode='QUATERNION'; gm=K.mat('shades',(12,12,18),.10,spec=.8,coat=1); fr=K.mat('shades_f',(22,22,30),.25,coat=.8); gl=K.mat('glow_glint',(255,255,255),.3,emit=1.3)
        for sd in(-1,1):
            K.box('lens',(.54,.07,.33),gm,e,(sd*.32,-.70,-.02),(0,sd*.05,sd*.06),bev=.05,seg=4,col=k); K.box('arm',(.05,.72,.07),fr,e,(sd*.655,-.36,.08),bev=.015,col=k); K.box('temple',(.10,.08,.09),fr,e,(sd*.62,-.69,.08),bev=.02,col=k); K.box('glint',(.045,.02,.20),gl,e,(sd*.32-.10,-.742,.0),(0,.55,sd*.06),bev=.005,col=k)
        K.box('brow',(1.22,.06,.07),fr,e,(0,-.705,.135),bev=.02,col=k)
    if 'glasses' in extra:
        gm=K.mat('glasses',(60,40,70),.3,coat=.5)
        for sd in(-1,1): K.roll('rim',[(sd*.31+.22*cos(t),-.665,-.03+.19*sin(t)) for t in np.linspace(0,6.283,40)],.022,.022,gm,H,k,n=60,k=8)
        K.box('bridge',(.18,.03,.035),gm,H,(0,-.67,.0),bev=.01,col=k)
    if 'scarf' in extra:
        sc=cloth(name,'scarf',.8,.14)
        for z,w in((1.88,.17),(2.02,.14)): f=1.02 if z<2 else .97; K.roll('scarf',[(.74*sin(t)*f,-.62*cos(t)*f,z+.05*sin(t*2+z*9)-(.16 if z<2 else .13)*max(0,cos(t))) for t in np.linspace(-pi*1.02,pi*1.02,60)],w*.95,w,sc,T,k,lump=.02,n=160,uv=(2.2,1.2))
        K.roll('scarf_tail',[(-.34,-.74,1.74),(-.36,-.72,1.5),(-.38,-.66,1.2),(-.40,-.64,.78)],.055,.22,sc,T,k,lump=.012,n=40,uv=(1.1,1.0))
        for j in range(7): K.box('fringe',(.04,.04,.17),sc,T,(-.58+.06*j,-.645,.70-.02*(j%2)),(0,.06*(j-3),0),bev=.012,col=k)
    if 'ear defenders' in extra:
        for sd in(-1,1):
            for x,r,h,m in((.98,.34,.16,K.mat('ear1',(28,46,70),.6)),(1.07,.27,.10,K.mat('ear2',(255,128,46),.5)),(1.13,.15,.06,K.mat('ear3',(255,238,206),.5))): K.cyl('ear',r,h,m,H,(x*sd,0,-.02),(0,pi/2,0),bev=.045,seg=40,col=k)
        K.roll('band',[(1.03*sin(t),.0,1.04*cos(t)) for t in np.linspace(-pi*.44,pi*.44,40)],.05,.10,K.mat('ear2',(255,128,46),.5),H,k,n=60)
    boot=K.selflit(K.mat('boot_'+name,c['boots'],.62,spec=.3),.05); sole=K.mat('sole_'+name,c.get('soles',(232,214,184)),.8)
    for s in('R','L'):
        K.garment('sleeve',1.0,1.0,-1.15,.45,cloth(name,'arm'),b.j[s],col=k); K.box('hand',(.89,.91,.62),hs[s],b.j[s],(0,0,-1.27),bev=.07,seg=4,col=k); leg=b.j['L'+s]
        K.garment('leg',.985,.985,-1.62,.0,cloth(name,'legs'),leg,bev=.03,col=k); K.box('boot',(.99,1.06,.42),boot,leg,(0,0,-1.70),bev=.09,seg=4,col=k); K.box('sole',(1.0,1.12,.13),sole,leg,(0,0,-1.935),bev=.035,col=k)
    return b
