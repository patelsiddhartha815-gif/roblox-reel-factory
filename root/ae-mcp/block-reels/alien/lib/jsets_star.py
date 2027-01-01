import numpy as np, kit as K
from math import sin,cos,pi
def heart():
    e=K.empty('PROP_ht'); t=np.linspace(0,2*pi,40,endpoint=False); P=[(16*sin(a)**3/34,(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))/34) for a in t]; n=len(P); K.new('h',[(x,-.09,z) for x,z in P]+[(x,.09,z) for x,z in P],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],K.mat('glow_ht',(255,24,84),.3,coat=.4,emit=.22),e,smooth=False); return e
def star():
    e=K.empty('PROP_star'); m=K.mat('glow_star4',(255,255,250),emit=3.2); [K.new('s',[(-a,0,0),(0,0,-b),(a,0,0),(0,0,b)],[(0,1,2,3)],m,e,smooth=False) for a,b in((.62,.09),(.09,.62))]; K.ball('c',(.10,.04,.10),m,e); return e
