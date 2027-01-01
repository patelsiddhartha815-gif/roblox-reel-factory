"""THREE BELLS: a Blender-kit version of the combined reel. Nia (deadpan) and Kai (loud) in the harbor at night.
Story rules used (docs/STORY_RULES_FULL.md): the rule is said about YOU in line 1, the first frame is already moving, a count goes 2 -> 3 -> 4,
it gets worse every few seconds, the mug is planted early and pays off, the last line opens a question and the film loops back to the bell.
No Blender code at module level: voice.py imports this file outside Blender."""
import math
BELL_AT=(3.4,2.6,8.4)

CAST={
 'Nia':dict(voice='en-US-AvaNeural',rate=-4,pitch=-4,caption='#7FE6FF',
    skin=(246,208,184),lashes='long',eyes=((8,56,84),(34,178,200),(170,250,240)),brow=(60,30,80),
    hair=dict(style='bob',dark=(52,16,76),mid=(118,44,148),light=(196,122,226)),
    top=dict(kind='jacket',colour=(26,128,130),yoke=(22,34,70)),trousers=(38,46,82),boots=(112,66,40),
    extras=['fleece collar','hair clips']),
 'Kai':dict(voice='en-US-GuyNeural',rate=22,pitch=6,caption='#FF9A5B',scale=.86,
    skin=(224,168,136),lashes='short',eyes=((92,42,14),(232,150,30),(255,226,110)),brow=(22,18,34),
    hair=dict(style='messy',dark=(8,8,18),mid=(30,30,58),light=(110,112,170)),
    top=dict(kind='sweater',colour=(196,38,62),stripes=((250,232,196),(250,232,196))),scarf=(236,214,170),trousers=(92,64,50),boots=(58,46,58),soles=(226,110,40),
    extras=['scarf','ear defenders']),
}

def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def swing(s,rings,amp=22,dec=1.5,freq=9.2):
    """bell angle in degrees: every ring is a damped swing"""
    a=0
    for T in rings:
        u=s.sec-T
        if u>0: a+=amp*math.exp(-dec*u)*math.sin(freq*u)
    return a
def bell(s,rings,amp=22,dec=1.5,hush=None,shake=0):
    a=swing(s,rings,amp,dec)
    if hush and s.sec>hush[0]: a*=1-ease((s.sec-hush[0])/(hush[1]-hush[0]))
    s.place('bell',BELL_AT,(a,0,0))
    return a
def gull(s,hop=0,look=0): s.place('gull',(3.4,2.6,9.55+hop),(0,0,look))
def mug(s,name='Nia',side='L',off=(0,0,-.05)):
    h=s.poses[name].hand(side); s.place('mug',(h.x+off[0],h.y+off[1],h.z+off[2]),(0,0,0))
def wave(s,rise,y=14): s.place('wave',(0,y,-46+46*rise),(0,0,0))
def kai_panic(s,at=(-1.6,0),yaw=8,face='shock',k=1.0):
    q=s.pop(.05,.4)
    s.act('Kai',at=at,yaw=yaw,head=(-8+4*math.sin(s.sec*9)*k,4*math.sin(s.sec*7)*k,10),face=face,R=(-150*q,10,14*math.sin(s.sec*8)*k),L=(-150*q,-10,-14*math.sin(s.sec*8.5)*k),lean=5*q)

# ------------------------------------------------------------------ shots (one per spoken line)
def hook(s):
    """1. extreme close on the bell, already swinging when the film starts; the gull is jolted awake. Bell rings at -0.5 s (already moving at frame 0) and 1.7 s"""
    bell(s,[-.5,1.7],amp=24)
    gull(s,hop=max(0,math.sin((s.sec-1.7)*7))*math.exp(-max(0,s.sec-1.7)*3)*.9 if s.sec>1.7 else 0)
    s.camera((-.6,-7.6,6.4),(3.4,2.6,6.6),lens=38,push=.20,roll=3,focus=(3.4,2.6,6.4),blur=1.3)
def two(s):
    """2. Kai panics, Nia stands behind him with the mug (planted)"""
    kai_panic(s,at=(-1.0,0))
    s.act('Nia',at=(2.1,.8),yaw=-14,head=(5,-5,-10),face='flat',R=(-3,3,0),L=(-66,-14,-26)); mug(s)
    bell(s,[-.4],amp=16); gull(s)
    s.camera((.2,-9.6,4.4),(.5,0,3.7),lens=36,push=.10,roll=-2,focus='Kai',blur=1.0)
def dont(s):
    """3. Nia. One look. The mug stays still"""
    s.act('Nia',at=(0,0),yaw=0,head=(8-3*s.ramp(.3,.7),2,-3),face='flat',R=(-3,3,0),L=(-64,-12,-30),lean=1); mug(s)
    s.camera((.4,-7.4,4.7),(0,0,4.0),lens=46,push=.12,roll=2,focus='Nia',blur=.9)
def check(s):
    """4. Kai sneaks a hand to the bell; the third ring lands at 80 % of the shot"""
    T=.8*s.length; q=s.ramp(.1,.55)
    s.act('Kai',at=(.2,.3),yaw=-6+36*q,head=(-4,0,-14*q),face='smug' if s.sec<T else 'shock',R=(-40,3,0),L=(-5,-3,0),lean=4*q)
    s.reach('Kai','R',(3.0,2.3,4.8+.3*q)); 
    s.act('Nia',at=(-3.6,1.0),yaw=10,head=(4,8,10),face='flat',R=(-3,3,0),L=(-66,-14,-26)); mug(s)
    bell(s,[T],amp=30,dec=1.2); gull(s,hop=max(0,math.sin((s.sec-T)*9))*math.exp(-max(0,s.sec-T)*3)*1.2 if s.sec>T else 0)
    u=s.sec-T
    if 0<u<.3: s.place('flash',(3.4,2.2,4.9),(0,0,0),size=.25+.9*ease(u/.3)*(1-ease((u-.15)/.15)))
    s.camera((-1.2,-9.6,3.8),(1.8,1.2,5.0),lens=34,push=.10,roll=-3,focus=(3.0,2.2,4.8),blur=1.0,shake=1.0 if 0<u<.25 else 0)
def three(s):
    """5. THREE. bell fills the picture, flash, ring, the sea begins to rise behind it"""
    bell(s,[0],amp=32,dec=1.0)
    u=s.sec
    s.place('flash',(3.4,3.4,5.6),(0,0,0),size=1.0*(1-ease(u/.35))+.01) if u<.35 else None
    if u<1.0: s.place('ring',(3.4,1.4,5.6),(0,0,0),size=.5+16*ease(u))
    wave(s,.10*ease(s.t)); gull(s,hop=max(0,.7-u)*.4)
    s.camera((1.6,-4.6,5.6),(3.4,2.6,5.8),lens=36,push=.14,roll=-4,focus=(3.4,2.6,5.6),blur=1.2,shake=1.3*math.exp(-u*6))
def mm(s):
    """6. Nia opens her eyes in slow motion: only her face"""
    o=s.ramp(.2,.9)
    s.act('Nia',at=(0,0),yaw=0,head=(10-12*o,0,-2+2*o),face='down' if s.sec<.25 else 'plain',R=(-3,3,0),L=(-64,-12,-30)); mug(s)
    wave(s,.12+.10*s.t,y=24)
    s.camera((.15,-6.6,4.7),(0,0,4.2),lens=48,push=.08,roll=0,focus='Nia',blur=.8)
def stands(s):
    """7. the sea stood up: low from the dock, their backs to us, the wave behind"""
    wave(s,.10+.90*ease(s.t),y=15)
    kai_panic(s,at=(-1.4,-1.0),yaw=180,face='shock',k=1.4)
    s.act('Nia',at=(1.3,-.6),yaw=176,head=(-4,0,4),face='flat',R=(-3,3,0),L=(-64,-12,-30)); mug(s)
    s.camera((.2,-8.5,1.3),(.3,8,11.5),lens=24,push=.12,roll=2,focus=(0,-1,4),blur=1.6,shake=.3)
def shh(s):
    """8. the tiny move: Nia puts one finger on the bell. It goes silent; the wave holds"""
    c=.30*s.length
    s.act('Nia',at=(1.8,.2),yaw=150,head=(3,0,10),face='flat',R=(-3,3,0),L=(-5,-3,0),lean=2*s.ramp(0,c)); s.reach('Nia','R',(3.3,2.2,4.55))
    bell(s,[-.55],amp=26,dec=1.0,hush=(c-.06,c+.10)); wave(s,1.0,y=14+.4*math.sin(s.sec*3)); gull(s)
    u=s.sec-c
    if 0<u<.5: s.place('ring',(3.4,1.7,4.6),(0,0,0),size=.3+10*ease(u/.5))
    s.camera((10.2,-7.6,5.2),(2.6,1.5,4.6),lens=34,push=.10,roll=2,focus=(3.3,2.2,4.55),blur=.9)
def bowed(s):
    """9. the wave bows and sinks; wide and high over the harbor"""
    wave(s,1-ease(s.t),y=14)
    s.act('Kai',at=(-1.6,-.6),yaw=172,head=(-3,0,0),face='shock',R=(-8,5,0),L=(-8,-5,0)); s.act('Nia',at=(1.4,-.6),yaw=172,head=(0,0,3),face='flat',R=(-3,3,0),L=(-64,-12,-30)); mug(s)
    bell(s,[-9],amp=0); gull(s)
    s.camera((0,-13.0,8.8),(0,3.5,6.4),lens=34,push=.10,roll=1,focus=(0,0,4),blur=1.0)
def sorry(s):
    """10. Kai, small"""
    s.act('Kai',at=(0,0),yaw=0,head=(16*s.ramp(.1,.4),0,0),face='sad',R=(-10,4,0),L=(-10,-4,0),lean=4)
    s.camera((-.5,-7.2,3.9),(0,0,3.2),lens=44,push=.14,roll=-2,focus='Kai',blur=.9)
def tea(s):
    """11. 'Tea?' the mug goes from hand to hand: payoff of the planted mug"""
    e=s.pop(.05,.4)
    s.act('Nia',at=(1.1,0),yaw=-10,head=(0,-4,-6),face='smug' if s.sec>.3 else 'flat',R=(-84*e-3*(1-e),-3,0),L=(-5,-3,0),lean=2); h=s.poses['Nia'].hand('R'); s.place('mug',(h.x,h.y-.05,h.z-.05),(0,0,0))
    s.act('Kai',at=(-1.3,.3),yaw=16,head=(6,-4,8),face='shock',R=(-8,4,0),L=(-8,-4,0))
    s.camera((1.1,-8.6,4.5),(.2,0,3.7),lens=38,push=.10,roll=2,focus='Nia',blur=1.0)
def four(s):
    """12. nobody near the bell and it rings a fourth time. The camera eases back to where shot 1 starts, and the bell is in the same swing as shot 1 at frame 0"""
    L=s.length; bell(s,[L-.5],amp=24); gull(s)
    a=(-.6,-7.6,6.4); t=(3.4,2.6,6.6); b=(a[0]+(t[0]-a[0])*.22,a[1]+(t[1]-a[1])*.22,a[2]+(t[2]-a[2])*.22); k=ease(s.t); p=tuple(b[i]+(a[i]-b[i])*k for i in range(3))
    s.camera(p,t,lens=38,push=0,roll=3,focus=(3.4,2.6,6.4),blur=1.3)

LINES=[
 dict(who='Narrator',say="If you hear the bell three times, the sea comes to look at you.",shot=hook,set='harbor',lead=.05,pad=.35,y=.70),
 dict(who='Kai',say="That was two!",shot=two,set='harbor',pad=.30,y=.70),
 dict(who='Nia',say="Kai. Don't.",shot=dont,set='harbor',pad=.35,y=.70),
 dict(who='Kai',say="I'm just checking!",shot=check,set='harbor',pad=.55,y=.70),
 dict(who='Narrator',say="Three.",shot=three,set='harbor',lead=.30,pad=.55,y=.70),
 dict(who='Nia',say="Mm.",shot=mm,set='harbor',lead=.85,pad=.75,y=.12),
 dict(who='Narrator',say="The sea stood up.",shot=stands,set='harbor',pad=.55,y=.20),
 dict(who='Nia',say="Shh.",shot=shh,set='harbor',lead=.55,pad=.75,y=.70),
 dict(who='Narrator',say="It bowed.",shot=bowed,set='harbor',lead=.30,pad=.80,y=.18),
 dict(who='Kai',say="Sorry.",shot=sorry,set='harbor',lead=.2,pad=.55,y=.70),
 dict(who='Nia',say="Tea?",shot=tea,set='harbor',lead=.25,pad=.65,y=.70),
 dict(who='Narrator',say="Then who rang four?",shot=four,set='harbor',lead=.05,pad=1.0,y=.30),
]
NARRATOR=dict(voice='en-US-ChristopherNeural',rate=6,pitch=-4,caption='white')
HIGHLIGHT={'BELL':'#FFDC55','THREE':'#FF6671','TWO':'#FF6671','FOUR':'#FF6671','SEA':'#7FE6FF'}
WIDTH,HEIGHT,SAMPLES=1080,1920,20
