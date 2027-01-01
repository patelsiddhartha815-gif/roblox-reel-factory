"""{BRAND} 1 Jan 2027: effects for aura reels, all as props: aura flames, shock ring, dome, ground cracks, rocks, bolts, glass, dust, sparks, speed streaks"""
import math,numpy as np
from math import sin,cos,pi
try: import bpy,kit as K
except ImportError: bpy=K=None      # plain python only reads the shot list
def see(name,col,a,e):
    """glowing and see-through"""
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; N.clear(); o=N.new('ShaderNodeOutputMaterial'); mx=N.new('ShaderNodeMixShader'); t=N.new('ShaderNodeBsdfTransparent'); em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=K.lin(col); em.inputs[1].default_value=e; mx.inputs[0].default_value=a; nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'; return m
V1,V2,V3=(150,90,255),(90,190,255),(255,255,255)
def flame(i):
    def f():
        e=K.empty(f'PROP_a{i}'); n=14
        for w,h,c,a,y in((.42,2.3,V1,.55,0),(.24,1.5,V2,.75,-.03),(.10,.8,V3,.9,-.06)):
            L=[(-w*sin(pi*min(1,(t/n)*1.0)**.62)*(1-(t/n)*.15)+.10*sin(t*.9+i),y,h*t/n) for t in range(n+1)]; R=[(w*sin(pi*min(1,(t/n)*1.0)**.62)*(1-(t/n)*.15)+.10*sin(t*.9+i),y,h*t/n) for t in range(n+1)]; P=L+R[::-1]; o=K.new('fl',P,[(t,t+1,2*n+1-t-1,2*n+1-t) for t in range(n)],see('glow_fl%d'%int(w*100),c,a,2.6),e,smooth=False); o.visible_shadow=False
        return e
    return f
def ring(name,r,w,h,col,a,e_):
    def f():
        e=K.empty('PROP_'+name); n=72; P=[((r+dr)*cos(2*pi*i/n),(r+dr)*sin(2*pi*i/n),z) for dr,z in((-w,0),(0,h),(w*.5,0)) for i in range(n)]; o=K.new('rg',P,[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in(0,1) for i in range(n)],see('glow_'+name,col,a,e_),e); o.visible_shadow=False; return e
    return f
def dome():
    e=K.empty('PROP_dome'); m=see('glow_dome',(170,140,255),.10,1.6); m2=see('glow_dome2',(220,240,255),.09,2.2); [setattr(K.ball('d',(s,)*3,q,e),'visible_shadow',False) for s,q in((1,m),(.93,m2))]; return e
def crack():
    """glowing cracks from the middle, flat on the ground, radius 1"""
    e=K.empty('PROP_crack'); q=np.random.default_rng(5); g=K.mat('glow_crk',(190,150,255),emit=5.0); d=K.mat('crkd',(20,12,34),.9)
    def go(x,y,a,L,w,dep):
        P=[(x,y)]; n=5
        for _ in range(n): a+=q.uniform(-.55,.55); x+=cos(a)*L/n; y+=sin(a)*L/n; P.append((x,y))
        for (x0,y0),(x1,y1),k in zip(P,P[1:],range(n)):
            ww=w*(1-.8*k/n); dx,dy=x1-x0,y1-y0; l=math.hypot(dx,dy); nx,ny=-dy/l,dx/l; w2=w*(1-.8*(k+1)/n)
            for m,f,z in((d,2.3,.004),(g,1,.009)): K.new('ck',[(x0+nx*ww*f,y0+ny*ww*f,z),(x0-nx*ww*f,y0-ny*ww*f,z),(x1-nx*w2*f,y1-ny*w2*f,z),(x1+nx*w2*f,y1+ny*w2*f,z)],[(0,1,2,3)],m,e,smooth=False).visible_shadow=False
            if dep and q.random()<.55: go(x1,y1,a+q.choice([-1,1])*q.uniform(.5,1.0),L*.42,ww*.6,dep-1)
    for i in range(11): go(0,0,2*pi*i/11+q.uniform(-.2,.2),q.uniform(.75,1.05),.020,2)
    return e
def rock(i):
    def f():
        e=K.empty(f'PROP_r{i}'); q=np.random.default_rng(i+20); o=K.ball('rk',(1,1,1),K.mat('rock',(126,112,138),.95),e); me=o.data
        for v in me.vertices: v.co*=.80+.16*sin(v.co.x*2.1+i)+.14*cos(v.co.z*2.4+i*2)
        o.scale=(q.uniform(.22,.5),q.uniform(.22,.45),q.uniform(.18,.4)); me.polygons.foreach_set('use_smooth',[False]*len(me.polygons)); return e
    return f
def bolt(i):
    def f():
        e=K.empty(f'PROP_b{i}'); q=np.random.default_rng(i+3); m=K.mat('glow_bolt',(215,200,255),emit=6.0); P=[(0,0,0)]
        for k in range(8): P.append((P[-1][0]+q.uniform(-.34,.34),0,-(k+1)*.5))
        K.roll('bt',P,.045,.045,m,e,n=9*2,k=5).visible_shadow=False; j=3; K.roll('bt2',[P[j],(P[j][0]+.5,0,P[j][2]-.4),(P[j][0]+.7,0,P[j][2]-1.0)],.026,.026,m,e,n=8,k=5).visible_shadow=False; return e
    return f
def glass(i):
    def f():
        e=K.empty(f'PROP_g{i}'); q=np.random.default_rng(i); a=sorted(q.uniform(0,6.28,4)); s=q.uniform(.14,.34); K.new('gs',[(s*cos(t),0,s*sin(t)) for t in a],[(0,1,2,3)],see('glow_gs',(200,240,255),.72,1.5),e,smooth=False); return e
    return f
def dust(i):
    def f(): e=K.empty(f'PROP_d{i}'); K.ball('ds',(.5,.4,.44),K.mat('dust',(226,206,214),.98,emit=.06),e); return e
    return f
def spark(i):
    def f(): e=K.empty(f'PROP_k{i}'); K.ball('sp',(.05,.05,.13),K.mat('glow_sp%d'%(i%2),(V1,V2)[i%2],emit=4.5),e).visible_shadow=False; return e
    return f
def streak(i):
    def f(): e=K.empty(f'PROP_t{i}'); K.box('st',(.03,.03,3.2),see('glow_st',(235,225,255),.5,2.4),e,bev=.005,seg=1).visible_shadow=False; return e
    return f
PROPS={**{f'a{i}':flame(i) for i in range(12)},**{f'r{i}':rock(i) for i in range(14)},**{f'b{i}':bolt(i) for i in range(5)},**{f'g{i}':glass(i) for i in range(20)},**{f'd{i}':dust(i) for i in range(14)},**{f'k{i}':spark(i) for i in range(18)},**{f't{i}':streak(i) for i in range(12)},'sring':ring('sring',1,.16,.10,(215,200,255),.75,4.0),'sring2':ring('sring2',1,.07,.03,(120,200,255),.6,3.4),'dome':dome,'crack':crack}
# ---- how a shot uses them (s = the shot)
sn=math.sin
def aura(s,n,k=1.0,h=1.0,w=1.0,z=0,front=True):
    """flames that lick up round the body, sparks rising"""
    if k<.02: return
    p=s.poses[n]; c=p.loc; b=s.poses[n].b.scale
    for i in range(12):
        a=2*pi*i/12 if front else .12+(pi-.24)*i/11; t=(s.sec*1.5+i*.37)%1; g=sn(pi*t); s.place(f'a{i}',(c.x+1.18*w*b*cos(a),c.y+.62*w*b*sin(a)+.1,c.z+z-.1+1.1*t*b),(0,10*sn(s.sec*5+i),0),(k*b*(.75+.5*g)*w,1,k*b*h*(.35+1.0*g)+.01))
    for i in range(18): t=(s.sec*.75+i*.139)%1; a=i*2.4; s.place(f'k{i}',(c.x+(1.1+.9*((i*7)%5)/5)*w*cos(a+t),c.y-.4+.9*sin(a+t),c.z+z+5.6*t*h*b),(0,0,0),k*1.3*min(1,(1-t)*3,t*8)+.01)
def boom(s,t0,x,y,z=.06,R=14,d=.9,dome=True):
    """shock wave at second t0"""
    t=(s.sec-t0)/d
    if 0<=t<1: e=1-(1-t)**3; f=max(.01,(1-t)); s.place('sring',(x,y,z),(0,0,0),(R*e+.01,R*e+.01,3.2*f)); s.place('sring2',(x,y,z+.5),(0,0,0),(R*1.25*e+.01,R*1.25*e+.01,2*f)); dome and s.place('dome',(x,y,z),(0,0,0),R*.62*e+.01)
def debris(s,t0,x,y,n=14,v=7.0,g=12.0,r=1.0,slow=1.0,k=1.0):
    for i in range(n):
        t=(s.sec-t0)*slow
        if t>=0: a=i*2.399; u=v*(.55+.45*((i*5)%7)/7); q=(.45+.55*((i*3)%5)/5); z=.3+u*t-g*t*t/2; z=abs(z) if z<0 else z; z=min(z,.3) if t>2*u/g else z; s.place(f'r{i}',(x+cos(a)*(r+q*v*.55*t),y+sin(a)*(r+q*v*.45*t),z),(t*300+i*40,t*210,i*30),k)
def floaters(s,x,y,t0=0,n=14,k=1.0,h=4.5,R=3.6):
    """stones lift off the ground and hang in the air"""
    for i in range(n):
        t=max(0,s.sec-t0-.05*i)
        if t>0: a=i*2.399; q=1-math.exp(-t*1.1); s.place(f'r{i}',(x+R*(.55+.45*((i*3)%5)/5)*cos(a),y+R*.8*(.5+.5*((i*3)%5)/5)*sin(a),(.4+h*((i*5)%7)/7)*q+.12*sn(s.sec*2+i)),(t*40+i*40,t*26,i*30),k)
def puffs(s,t0,x,y,R=4.5,d=1.1,k=1.6,n=14):
    for i in range(n):
        t=(s.sec-t0)/d
        if 0<=t<1: a=2*pi*i/n; e=1-(1-t)**2.4; s.place(f'd{i}',(x+R*e*cos(a),y+R*.7*e*sin(a),.3+1.1*e*((i%3)+1)/3),(0,0,i*30),k*(.5+1.1*e)*(1-t)**.7+.01)
def bolts(s,x,y,z,R=3.0,k=1.0,every=3,n=5):
    f=s.f//every; r=np.random.default_rng(f*13+7)
    for i in range(n):
        if r.random()<.62: a=r.uniform(0,6.28); s.place(f'b{i}',(x+R*cos(a),y+.6*R*sin(a),z+r.uniform(-.4,1.2)),(r.uniform(-20,20),r.uniform(-50,50),0),k*r.uniform(.6,1.1))
