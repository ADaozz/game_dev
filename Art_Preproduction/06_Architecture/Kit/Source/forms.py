"""Copper, stone, cold iron. Native SVG primitives for the twenty-nine architectural bays."""
from atelier import *
import random,hashlib
from functools import lru_cache
from math import pi,atan2,hypot
O='#866248';Y='#D8AB73';Q='#E8B47C';C='#7F9696';F='#4C3432';J='#444648';H='#A8A798';T='#586661'
PAL={
'1':['#121A20','#53616A','#939B9D','#E4E1D8','#B09672','#597982'],
'2':['#161C20','#514E49','#87827A','#CBC4B6','#AE9060','#667F79'],
'3':['#141D22','#4B4B48','#7D6F62','#B8AC98','#BE9160','#738480'],
'4':['#121B24','#464E56','#716B5D','#B3AED1','#B58458','#668582'],
'5':['#101D21','#374E50','#6C827E','#C1CCBA','#967245','#6E9891'],
'6':['#171A1D','#463D37','#686059','#B6A28D','#A7724D','#68777B'],
'7':['#10171A','#39393A','#6C625C','#BBB1A3','#A07B5D','#98BDBC']}
def rng(*args):
 return random.Random(str(args))
def mix(s,t,a):
 return '#'+''.join('%02x'%max(0,min(255,round(int(s[i:i+2],16)*(1-a)+int(t[i:i+2],16)*a))) for i in (1,3,5))
def polyline(points,c=P,w=1.2):return p('M'+' '.join(q(x)+','+q(y) for x,y in points),N,c,w)
def markplate(x,y,k=1,c=B,back=K):
 return g(p('M-10 -29V-4H-6V-29 M-2 -36V-4H2V-36 M6 -29V-4H10V-29 M-14 0H14L8 9H-8Z',back,N)+p('M-6 -28V-3H-10 M2 -35V-3H-2 M10 -28V-3H6 M-13 1L-8 10H8L14 0',N,c,.82),x,y,k)
def make_defs(z):
 global dark,base,skin,lip,ore,stain
 dark,base,skin,lip,ore,stain=PAL[z]
 s=gradient('sky',[mix(base,dark,.36),mix(skin,dark,.55),dark])+gradient('rubble',[base,mix(base,dark,.45),dark])+gradient('light',[lip,skin,mix(base,dark,.12)])+gradient('block',[mix(skin,lip,.36),skin,mix(base,dark,.24)])+gradient('masonry',[base,mix(base,skin,.42),dark],False)+gradient('plate',[mix(base,lip,.38),mix(base,dark,.14),mix(base,dark,.5)])+gradient('rail',[mix(base,dark,.2),mix(lip,base,.36),base,dark,mix(base,dark,.32)],False)+gradient('bark',[O,'#6B5647','#392F29','#201D1B'])+gradient('tin',[K,mix(ore,dark,.46),mix(ore,lip,.24),mix(ore,dark,.31),SK,mix(ore,dark,.23)],False)+gradient('glass',[mix(stain,dark,.32),dark,SK])+gradient('candles',['#96826B','#926C4A','#E0AB6A'])+gradient('sleeve',[mix(skin,dark,.17),mix(base,dark,.52),dark])+gradient('rock',[mix(lip,base,.25),mix(skin,base,.74),mix(dark,base,.32)])+gradient('bone',[mix(lip,skin,.28),mix(skin,lip,.19),mix(base,skin,.44)])+gradient('roofs',[mix(base,dark,.44),mix(base,stain,.32),dark])+gradient('glass2',[mix(stain,lip,.54),stain,base])
 # Hand-engraved fills. Do not use filters so the plates also export as vectors.
 for n,(w,h,c,count,th) in enumerate([(106,83,SK,148,.77),(72,33,lip,58,.6),(125,113,SK,38,.9),(171,76,lip,20,.8)]):
  rr=rng(n,z)
  d=''
  for t in range(count):
   a=rr.randrange(w);b=rr.randrange(h);l=rr.uniform(1.5,7)
   dx,dy=(l*.6,-l*.87) if n==0 else ((l,-.8) if n==1 else ((rr.uniform(-1.2,1),l*2.7) if n==2 else (l*3,.6)))
   d+=f'M{a} {b}l{q(dx)} {q(dy)}'
  s+=f'<pattern id="tone{n}" patternUnits="userSpaceOnUse" width="{w}" height="{h}">'+p(d,N,c,th)+'</pattern>'
 # Short-bond stone, longer true granite, hand-fired tile and banked slate courses.
 for style,(w,h,shade) in enumerate([(31,15,skin),(48,22,base),(21,9,'#664537'),(15,12,stain),(46,28,skin),(29,12,base)]):
  rr=rng(style,z);a=4*w;b=6*h;s+=f'<pattern id="bond{style}" patternUnits="userSpaceOnUse" width="{a}" height="{b}">'
  for r in range(6):
   for m in range(-1,4):
    x=w*(m+.5*(r%2));y=r*h;col=mix(shade,lip if rr.random()<.45 else dark,rr.uniform(.02,.32));d=rr.uniform(.9,3)
    if style==3:col=mix(stain,P,rr.uniform(.07,.37))
    if style==5:col=mix(K,stain,rr.uniform(.18,.47))
    s+=box(x,y,w,h,col,mix(dark,base,.28),.93)+p(f'M{x+1} {y+h-2}V{y+qfloat(d)}H{x+w-rr.randint(1,5)}',N,mix(col,lip,.49),.8)
    if style==5:s+=p(f'M{x} {y+h-3}l6 3h{w-12}l6 -2',N,K,2)
    if rr.random()<.4:s+=p(f'M{x+w-9} {y+h-1}l4 -1 3 -2 -1 3Z',mix(dark,base,.65),N)
    if rr.random()<.45:s+=ln(x+4,y+h-3,x+rr.randint(6,w-3),y+h-3,mix(col,dark,.21),.74)
  s+='</pattern>'
 s+='<g id="stud">'+ci(0,1,3.9,SK,N)+ci(0,0,3.05,'@brass',K,.72)+p('M-1.8 1L1 -1M-1.6 -1.6Q0 -3 1.1 -2',N,P,.53)+'</g>'
 s+='<g id="tooth">'+p('M-6 6L-4 -4L1 -9L5 -4L7 6Z','@iron',SK,1)+ln(-3,-4,1,-8,P,.68)+'</g>'
 s+='<g id="link">'+box(-5.8,0,11.6,20,'@rail',SK,1.4,4)+box(-2.9,3,5.8,13,K,ore,.7,3)+box(-1.97,14,3.94,19,'@tin',K,1,1.8)+p('M-5 7V3L-2 1H2',N,H,.85)+'</g>'
 s+='<g id="flake">'+p('M-30 -5L-13 -11L0 -8L12 -14L34 -4L21 3L7 13L-16 7Z','@rock',SK,.82)+p('M-28 -5L-13 -10L0 -7L12 -12L31 -5L0 -1L4 8Z','@tone0',N)+'</g>'
 s+='<g id="lamp">'+p('M-7 -17L-14 -8L-11 9L0 15L11 9L14 -8L7 -17Z','@candles',K,1.8)+p('M-11 -7L11 -7M-5 -7L-4 10M6 -7L5 10',N,'#564337',1.2)+p('M-16 -9L0 -22L16 -9Z M-13 10L13 10L0 18Z','@tin',K,1.4)+ci(0,-23,4,N,B,1.3)+'</g>'
 return '<defs>'+s+'</defs>'
def qfloat(x):return round(x,2)
def use(id,x,y,k=1,a=0):return f'<use xlink:href="#{id}" transform="translate({q(x)} {q(y)}) rotate({q(a)}) scale({k})"/>'
def stud(x,y,r=3):return use('stud',x,y,q(r/3))
def shade_box(x,y,w,h,op=.23,tex=0):return g(box(x,y,w,h,'@tone'+str(tex),N),0,0,1,0,op)
def wear(x,y,w,h,n=11,c=None,seed=0):
 rr=rng(x,y,w,h,seed)
 d=''
 for z in range(n):
  x1=x+rr.uniform(0,w);y1=y+rr.uniform(0,h*.18);l=h*rr.uniform(.16,.93);a=rr.uniform(.48,3.2)
  d+=f'M{q(x1)} {q(y1)}l{q(a)} 0 {q(-a*.4)} {q(l*.6)} {q(a*.21)} {q(l*.38)} {q(-a*.97)} {q(-l*.68)}Z'
 return g(p(d,c or dark,N),0,0,1,0,.48)
def stones(x,y,w,h,style=0,top=True,stainage=0):
 s=box(x,y,w,h,'@bond'+str(style),SK,1.8)+shade_box(x,y,w,h,.24)+shade_box(x,y,w,h,.28,1)
 if top:s+=ln(x+1,y+.86,x+w-1,y+.86,lip,1.1)
 if stainage:s+=wear(x,y,w,h*.7,stainage)
 return s
def rough(x,y,w,h,n=9,tint='@rubble',seed=0):
 rr=rng(seed,x,y,w)
 pts=[(x+i*w/n,y+rr.uniform(-.17,.16)*h) for i in range(n+1)]
 s=poly(pts+[(x+w,y+h),(x,y+h)],tint,SK,1)+polyline(pts,mix(lip,dark,.41),1.7)
 for i in range(n):
  a,b=pts[i];d,e=pts[i+1];j=(d+a)/2
  s+=poly([(a,b),(d,e),(j+rr.uniform(-6,10),y+rr.uniform(.39,.95)*h),(a+rr.uniform(-5,9),y+h)],'@tone0' if i%3 else mix(skin,dark,.46),N)
  s+=p(f'M{a} {b}l{rr.randint(-12,11)} {q(h*.32)} {rr.randint(-11,18)} {q(h*.43)}',N,dark,1.5)
 return s
def arch(w,h,tall=.38):
 r=min(w*tall,h*.73)
 return f'M0 {h}V{r}Q0 {q(r*.36)} {w/2} 0Q{w} {q(r*.36)} {w} {r}V{h}'
def mold(x,y,w,h,f='@plate',n=6,patina=False):
 s=box(x,y,w,h,f,SK,1.3,1)+box(x+1,y+h*.72,w-2,h*.26,'@tone0',N)+ln(x+1,y+1,x+w-1,y+1,mix(lip,ore,.3),1.05)+ln(x+1,y+h-2,x+w-1,y+h-2,dark,1)
 if n>1:s+=rep(lambda i:stud(x+h*.5+(w-h)*i/(n-1),y+h*.49,min(3,h*.24)),n)
 if patina:s+=wear(x,y,w,h,12,stain)
 return s
def beam(x,y,X,Y,h=14,material='@plate',rivets=4):
 d=hypot(X-x,Y-y);a=math.degrees(atan2(Y-y,X-x))
 if d<2:return ''
 return g(mold(0,-h/2,d,h,material,rivets),x,y,1,a)
def studplate(x,y,k=1):
 return g(p('M-21 -16H21L16 9L0 19L-16 9Z','@plate',SK,1.5)+p('M-18 -13H18L13 8L0 16',N,H,.78)+rep(lambda i:stud([-14,14,-10,10][i],[-9,-9,6,6][i],2.6),4)+markplate(0,5,.32,B),x,y,k)
def bracket(x,y,w,h,back=False):
 b=p(f'M0 0H{w}L0 {h}Z',N,SK,7)+beam(0,h,w,0,16)+beam(0,0,0,h,16)+beam(0,0,w,0,14)+beam(w*.43,h*.57,w*.43,0,10,rivets=2)+studplate(0,h,.68)+studplate(w,0,.68)+studplate(w*.43,h*.57,.57)
 return mirror(b,x,y) if back else g(b,x,y)
def truss(x,y,w,h,n=5,deck=True,open=False):
 u=w/n;s=''
 for i in range(n):
  a=x+i*u
  s+=beam(a,y+h,a+u*.5,y,11,rivets=3)+beam(a+u*.5,y,a+u,y+h,11,rivets=3)
  if not open and i%2:s+=beam(a,y,a,y+h,10,rivets=3)
 s+=mold(x-3,y-10,w+6,20,'@plate',2*n+1)+mold(x-3,y+h-8,w+6,16,'@plate',2*n+1)
 for i in range(n+1):
  s+=studplate(x+i*u,y+h,.71)
  if i<n:s+=studplate(x+(i+.5)*u,y,.59)
 if deck:s+=stones(x-4,y-25,w+8,15,0)
 return s
def post(x,y,w,h,f='@rail',bands=3):
 b=box(x-w/2,y,w,h,f,SK,1.7)+shade_box(x-w/2,y,w,h,.28,2)
 b+=rep(lambda j:mold(x-w*.61,y+(h-w*.23)*j/(bands-1),w*1.22,w*.23,'@plate',3),bands)
 return b
def piers(x,y,w,h,stone=1,bands=2):
 b=stones(x-w/2,y,w,h,stone,True,6)+box(x+w*.25,y,w*.25,h,'@masonry',N)+shade_box(x+w*.25,y,w*.25,h,.45)
 b+=rep(lambda j:mold(x-w*.61,y+(h-14)*j/(bands-1),w*1.22,14,'@block',0),bands)
 b+=box(x-w*.44,y+10,w*.09,h-20,'@rail',K,.55)
 return b
def hollow(x,y,w,h,sw=12,glass=SK,split=False):
 r=min(w*.38,h*.73); d=arch(w,h)
 b=p(d+'Z',glass,SK,1)+p(d,N,dark,sw+5)+p(d,N,'@block',sw)+p(d,N,'@tone0',sw-.5)+p(d,N,mix(lip,dark,.37),1.3)
 for u in [-1,1]:
  for f in [.18,.37,.57,.78]:
   dx=u*w/2*(1-(1-f)**2);dy=r*(.72*f+.28*f*f)
   b+=ln(w/2+dx-sw*.3*u,dy+sw*.43,w/2+dx+sw*.3*u,dy-sw*.43,dark,1.45)
 if split:b+=mold(-sw*.8,r-3,sw*1.6,7,'@plate',0)+mold(w-sw*.8,r-3,sw*1.6,7,'@plate',0)
 return g(b,x,y)
def rib(x,y,w,h):
 # Three splayed steel ribs merging into a heel. Heel clamp bears on a real pier.
 b=p(f'M{-w*.5} 0H{w*.5}Q{w*.17} {h*.12} 9 {h}H-9Q{-w*.17} {h*.12} {-w*.5} 0Z','@masonry',SK,1.4)
 for dx in (-1,0,1):
  d=f'M{dx*w*.44} 0Q{dx*w*.124} {h*.24} {dx*6} {h}'
  b+=p(d,N,dark,8)+p(d,N,'@rail',5.6)+p(d,N,H,1.05)
 return g(b+mold(-18,h-5,36,10,'@tin',3)+studplate(0,h+12,.68),x,y)
def rail(x,y,w,h=24,n=5,rope=False):
 b=rep(lambda j:mold(x+w*j/n-3,y-h,6,h,'@rail',0)+stud(x+w*j/n,y-h,3),n+1)
 if rope:b+=rep(lambda j:p(f'M{x+w*j/n} {y-h+1}q{w/(2*n)} {h*.92} {w/n} 0',N,ore,1.8),n)
 else:b+=ln(x-3,y-h,x+w+3,y-h,ore,3)+ln(x-2,y-h*.45,x+w+2,y-h*.45,I,1.7)
 return b
def chain(x,y,h,k=1,a=0):
 return g(rep(lambda j:use('link',0,j*28),max(1,round(h/k/28))),x,y,k,a)
def cord(x,y,X,Y,sag,c=None,w=2):
 return p(f'M{x} {y}Q{q((x+X)/2)} {q((y+Y)/2+sag*2)} {X} {Y}',N,c or B,w)
def glass(x,y,w,h,lit=False,bars=4,arched=False):
 b=hollow(x,y,w,h,6,'@candles' if lit else '@glass',True) if arched else box(x,y,w,h,'@candles' if lit else '@glass',dark,5)
 b+=rep(lambda i:ln(x+w*(i+1)/bars,y+(w*.25 if arched else 0),x+w*(i+1)/bars,y+h,base,2.4),bars-1)
 b+=rep(lambda i:ln(x,y+h*(i+1)/4,x+w,y+h*(i+1)/4,K,1.6),3)+mold(x-5,y+h-1,w+10,6,'@block',0)+shade_box(x+3,y+w*.21,w-6,h-w*.23,.36,2)
 if arched:b+=ci(x+w/2,y+w*.18,w*.09,N,I,2.5)+ln(x+w/2,y+w*.29,x+w/2,y+h,I,4)
 return b
def dial(x,y,r=27,amt=.72):
 b=ci(0,0,39,'@tin',SK,2)+ci(0,0,34,'#C9C1AC',K,2)+rep(lambda i:g(ln(0,-31,0,-24 if i%4==0 else -27,R if i>19 else K,1.4),0,0,1,-130+i*260/24),25)+g(p('M-2 8L0 -27L2 8Z',K,K,1),0,0,1,-130+260*amt)+stud(0,0,4)+markplate(0,17,.32,I)+p('M-24 -16Q-14 -33 14 -27 M-24 -10Q-14 -27 5 -26',N,W,1.4)
 return g(b,x,y,r/39)
def wheel(x,y,r,n=8,tooth=False,c='@tin'):
 b=ci(0,0,r,N,SK,10)+rep(lambda i:g(beam(0,0,0,-r,r*.114,'@plate',2),0,0,1,i*360/n),n)+ci(0,0,r,N,c,r*.146)+ci(0,0,r*.954,N,ore,r*.021)+ci(0,0,r*.25,'@plate',SK,2)+ci(0,0,r*.18,'@tin',K,1.5)+stud(0,0,r*.098)
 if tooth:b+=rep(lambda i:g(box(-r*.045,-r*1.16,r*.09,r*.15,'@plate',SK,1),0,0,1,i*360/(n*3)),n*3)
 return g(b,x,y)
def hook(x,y,k=1):
 return g(studplate(0,0,1.5)+mold(-8,20,16,16,'@rail',2)+ci(0,49,16,N,SK,7)+ci(0,49,16,N,I,5)+p('M-4 62Q0 64 4 62',N,W,1.7),x,y,k)
def hang(x,y,k=1):
 return g(p('M0 0Q-11 21 -36 24H-46L-46 46M-3 2H-30L-36 15L-50 15',N,I,4)+ln(0,0,-46,22,B,1)+use('lamp',-46,72,1),x,y,k)
def flag(x,y,k=1,c='@stone',n=1):
 d='M-27 0H27V129L23 119L18 147L11 128L3 139L-9 151L-16 123L-24 144Z'
 return g(p(d,c,SK,1.7)+p(d,'@tone0',N)+p('M-18 0L-11 64L-13 108M8 3L18 68L14 127',N,base,2)+markplate(0,75,1.17,lip,dark)+mold(-33,-4,66,8,'@rail',4),x,y,k)
def bell(x,y,k=1,c='@tin',cut=False):
 d='M-102 54Q-64 28 -62 -31Q-58 -79 -11 -78H11Q58 -79 62 -31Q64 28 102 54L103 63Q0 83 -103 63Z'
 s=rep(lambda j:box(-36+44*j,-98,26,29,N,K,11,8)+box(-36+44*j,-98,26,29,N,c,8,8),2)+p(d,c,SK,2.5)+g(p(d,'@tone0',N),0,0,1,0,.24)+p('M-72 18Q0 27 72 18M-82 36Q0 45 82 36M-96 49Q0 61 96 49M-60 -50Q0 -39 60 -50M-58 -55Q0 -44 58 -55',N,dark,3)+p('M-71 20Q0 30 71 20M-83 38Q0 47 83 38M-93 51Q0 63 93 51M-57 -48Q0 -37 57 -48',N,ore,2)+el(0,65,102,11,SK,ore,2)+markplate(0,-11,1,ore)+wear(-54,-61,109,98,19,stain)
 if not cut:s+=beam(0,64,0,86,6,'@rail',0)+ci(0,89,9,'@rail',K,1.8)
 return g(s,x,y,k)
def conduit(pts,w=12,kind='@rail',seams=2):
 b=polyline(pts,SK,w+5)+polyline(pts,kind,w)+polyline([(x-w*.2,y-w*.2) for x,y in pts],mix(lip,base,.42),1)
 for (x,y),(X,Y) in zip(pts[:-1],pts[1:]):
  d=hypot(X-x,Y-y);a=math.degrees(atan2(Y-y,X-x))
  if d<w*2:continue
  for j in range(seams):
   f=(j+1)/(seams+1);b+=g(mold(-w*.71,-w*.21,w*1.42,w*.42,'@tin' if kind=='@rail' else '@plate',2),x+(X-x)*f,y+(Y-y)*f,1,a-90)
 return b
def figure(x,y,h,face=1):
 return g(el(0,0,17,1.5,SK,N)+p('M-2 -84Q-12 -90 -4 -98L4 -100L8 -90L6 -86L10 -80L8 -66L12 -49L7 -46L9 -24L10 -3L15 0H5L0 -29L-4 -12L-6 0H-15L-11 -5L-8 -36L-11 -55L-8 -72L-12 -79Z',lip,dark,1)+p('M-8 -79Q-12 -31 -24 -18L-2 -31L2 -60Z',skin,K,1.2),x,y,f'{h*.01*face} {h*.01}')
def levels(y=420):
 return rep(lambda j:ln(15,y-j*30,29 if j%5 else 41,y-j*30,G,1.1),14)
def floor(x,y,w,t=22):
 return stones(x,y,w,t,0,True,9)+mold(x-1,y+t-3,w+2,10,'@plate',max(3,int(w/50)))+ln(x,y,x+w,y,lip,1.6)
