"""THE FILE YOU EDIT. Characters, lines and one small function per shot. No Blender code in here.

Inside a shot function, s is the current frame:
  s.t 0..1 through the shot    s.sec seconds since the shot began    s.ramp(a,b) eased 0..1 between seconds a and b
  s.pop(a,b) like ramp but overshoots a little, for quick gestures    s.sway(speed) slow -1..1 idle movement
  s.arc(a,b) 0..1..0, for a hop
Angles are degrees. head=(nod down+, tilt, turn to screen right+).  Arms R (screen left) and L (screen right) are (swing, out, across):
  (0,0,0) hangs down, (-90,0,0) points at the camera, (-150,0,0) is up in the air. Out works on a hanging arm: + for R, - for L.
  Across works on a raised arm: + moves it to screen right, - to screen left.
Faces: plain smile happy smug flat shock down soft mad sad"""

CAST={
 'Rue':dict(voice='en-US-AvaNeural',rate=18,pitch=2,caption='white',
    skin=(246,205,178),lashes='long',eyes=((8,58,84),(26,170,186),(150,246,232)),brow=(122,48,30),
    hair=dict(style='ponytail',dark=(66,14,14),mid=(170,54,28),light=(240,138,74)),
    top=dict(kind='jacket',colour=(186,32,44),yoke=(38,42,66)),trousers=(46,52,78),boots=(112,66,40),
    extras=['fleece collar','hair clips']),
 'Finn':dict(voice='en-US-AnaNeural',rate=16,pitch=4,caption='#9DFF92',scale=.81,
    skin=(244,200,170),lashes='short',eyes=((92,42,14),(226,132,28),(255,220,96)),brow=(34,24,40),
    hair=dict(style='messy',dark=(9,8,14),mid=(40,34,48),light=(146,128,140)),
    top=dict(kind='sweater',colour=(38,142,136),stripes=((250,226,180),(236,128,44))),scarf=(226,104,34),trousers=(84,60,50),boots=(62,52,60),soles=(226,110,40),
    extras=['scarf','ear defenders']),
}

def offer(s):
    """wide, then he walks in and holds it out"""
    walk=1.15; s.act('Rue',at=(-1.75,.5),yaw=14,head=(6-4*s.ramp(.9,1.3),3,34-10*s.ramp(.8,1.5)),face='plain')
    if s.sec<walk: s.walk('Finn',start=(5.2,0),yaw=-90,distance=3.2,done=s.ease(s.sec/walk),head=(-6,0,-12),face='smile')
    else:
        a=s.pop(walk+.05,walk+.45); hop=.22*s.arc(walk,walk+.3); s.act('Finn',at=(2.0,0),up=hop,yaw=-90+62*s.ramp(walk,walk+.3),head=(-10,-5*a,-26*a),face='smile',R=(-80*a,2,12*a),lean=-3*a); s.hold('Finn','R','cookie')
    s.camera((.3,-14.2,4.3),(.12,0,3.15),lens=37,push=.16,focus='Finn')
def bite(s):
    s.act('Rue',at=(0,0),yaw=0,head=(16-14*s.ramp(.35,.6),-2-5*s.ramp(.9,1.3),10-8*s.ramp(.35,.6)),face='down' if s.sec<.32 else 'flat',lean=3)
    s.camera((.5,-5.6,4.75),(0,-.2,4.15),lens=48,push=.14,roll=2,focus='Rue',blur=.8)
def poison(s):
    q=s.pop(.1,.45); s.act('Finn',at=(0,0),yaw=0,head=(-8+5*s.sway(3.5),-7+13*s.ramp(.8,1.1),-16+24*s.ramp(.7,1.1)),face='smile' if s.sec<1.2 else 'smug',R=(-20-62*q,8+10*q,0),L=(-6,-3,0),lean=2*q)
    s.camera((-.6,-6.4,3.9),(-.1,0,3.15),lens=46,push=.12,roll=-2,focus='Finn')
def verdict(s):
    q=s.pop(.05,.4); s.act('Rue',at=(0,0),yaw=0,head=(4+7*q,8*q,12*q),face='mad',R=(-8,3+10*q,0),L=(-8,-3-10*q,0),lean=2+7*q); s.camera((-1.5,-6.6,4.5),(0,0,3.85),lens=46,push=.18,roll=-3,focus='Rue')
def again(s):
    q=s.pop(.15,.5); s.act('Finn',at=(0,0),yaw=0,head=(-4+9*s.ramp(1.0,1.3),10*s.ramp(1.0,1.3),4),face='soft' if s.sec<1.0 else 'happy',L=(-60-28*q,0,-24*q),lean=-3*s.ramp(1.0,1.3)); s.hold('Finn','L','cookie')
    s.camera((.9,-7.6,3.7),(.36,0,3.0),lens=41,push=.16,roll=2,focus='Finn')

# who speaks: a CAST name (their mouth moves) or 'Narrator'. pad = seconds held after the last word. y = caption height, 0 top to 1 bottom.
LINES=[
 dict(who='Finn',say="Rue! I saved you the last cookie!",shot=offer,set='porch',lead=.75,pad=.15,y=.70),
 dict(who='Rue', say="Finn. It has a bite in it.",shot=bite,set='porch',pad=.35),
 dict(who='Finn',say="I was checking it for poison.",shot=poison,set='porch',pad=.25),
 dict(who='Rue', say="And?",shot=verdict,set='porch',pad=.55),
 dict(who='Finn',say="I'd better check again.",shot=again,set='porch',pad=.75),
]
NARRATOR=dict(voice='en-US-AvaNeural',rate=22,pitch=2,caption='white')
HIGHLIGHT={'COOKIE':'#FFDC55','BITE':'#FF6671','POISON':'#FF6671','AGAIN':'#FFDC55'}      # caption words that get their own colour
WIDTH,HEIGHT,SAMPLES=1080,1920,20
