"""Orthographic axonometrics in H. Projection uses +X east, +Z north and +Y upward."""
from atelier import *
import landmarks as lm
from math import pi,hypot
C1='#CAAC7A';C2='#93B9B2';C3='#89564A';C4='#919490';C5='#64737B';C6='#364248'
def dash(b,w='5 7'):return '<g stroke-dasharray="'+w+'">'+b+'</g>'
def note(x,y,s,c=B,sz=19):return sub(x,y,s,sz,c)
def kn(x,y,k):return mark(x,y,k,13,W)
def arrow(x,y,X,Y,c=L,t=2):
 u=math.degrees(math.atan2(Y-y,X-x))
 return ln(x,y,X,Y,c,t)+g(p('M0 0L-10 -4V4Z',c,c,1),X,Y,1,u)
class Ax:
 def __init__(self,cx,cy,r,a=.46,b=.16,c=.42,d=.9):self.x=cx;self.y=cy;self.r=r;self.a=a;self.b=b;self.c=c;self.d=d
 def xy(self,x,y,z):return self.x+self.r*(x+self.a*z),self.y+self.r*(self.b*x-self.c*z-self.d*y)
 def line(self,pt,end,c=W,w=1):return ln(*self.xy(*pt),*self.xy(*end),c,w)
 def rod(self,pt,end,w,c=C5,bolts=True):
  a,b=self.xy(*pt);x,y=self.xy(*end);length=hypot(a-x,b-y);h=w*self.r
  o=box(-h/2,-h/2,length+h,h,c,SK,1.6,h*.12)+ln(0,-h*.3,length,-h*.3,lm.mix(c,W,.55),1.1)+ln(0,h*.3,length,h*.3,lm.mix(c,SK,.58),1.6)
  if bolts:o+=lm.stud(0,0,max(1.7,h*.2))+lm.stud(length,0,max(1.7,h*.2))
  return g(o,a,b,1,math.degrees(math.atan2(y-b,x-a)))
 def face(self,pts,col,s=K,t=1):return poly([self.xy(*pt) for pt in pts],col,s,t)
 def solid(self,coords,y,h,col,surf=''):
  o=''
  for a,b in zip(coords,coords[1:]+coords[:1]):
   x,z=a;u,v=b
   if (u-x)+self.a*(v-z)<-.001:continue
   f=[(x,y,z),(x,y-h,z),(u,y-h,v),(u,y,v)]
   o+=self.face(f,lm.mix(col,K,.19 if u>x else .53))
   if surf:o+=self.face(f,'@'+surf,N)
  f=[(x,y,z) for x,z in coords]
  o+=self.face(f,col,SK,1.2)
  if surf:o+=self.face(f,'@'+surf,N)
  return o
 def box(self,x,z,w,d,y,h,col=C5,surf=''):
  return self.solid([(x-w/2,z-d/2),(x+w/2,z-d/2),(x+w/2,z+d/2),(x-w/2,z+d/2)],y,h,col,surf)
 def points(self,x,z,r,a=0,b=2*pi,n=34):
  return [(x+r*cos(a+(b-a)*j/n),z+r*sin(a+(b-a)*j/n)) for j in range(n+1)]
 def round(self,x,z,r,y,h,c=C4,surf=''):
  return self.solid(self.points(x,z,r)[:-1],y,h,c,surf)
 def band(self,x,z,r,outer,y,h,c=C4,start=0,end=2*pi,n=28,surf='',joint=.0):
  out=''
  order=list(range(n));order.sort(key=lambda j:-1*sin(start+(end-start)*(j+.5)/n))
  for j in order:
   a=start+(end-start)*j/n+joint/2;b=start+(end-start)*(j+1)/n-joint/2
   shape=self.points(x,z,outer,a,b,2)+self.points(x,z,r,b,a,2)
   out+=self.solid(shape,y,h,c if j%2 else lm.mix(c,K,.13),surf)
  return out
 def truss(self,pt,end,depth,ribs,w,c=C5):
  a,b,d=pt;u,v,z=end
  out=''
  def point(j,l):return (a+(u-a)*j/ribs,b+(v-b)*j/ribs-l*depth,d+(z-d)*j/ribs)
  for j in range(ribs):
   out+=self.rod(point(j,j%2),point(j+1,1-j%2),w*.68,c)
  for level in (0,1):
   out+=self.rod(point(0,level),point(ribs,level),w,c)
   for j in range(ribs+1):out+=lm.stud(*self.xy(*point(j,level)),max(1.7,w*self.r*.21))
  return out
 def chain(self,x,z,y,low,width,c=C1):
  a,b=self.xy(x,y,z);total=(y-low)*self.r*self.d;k=round(total/(width*self.r*1.25));k=max(1,k)
  h=total/k;w=self.r*width
  return g(''.join(box(-w*.37,j*h,w*.74,h*.91,N,c,max(1,w*.19),w*.25)+ln(0,j*h+.58*h,0,(j+1.15)*h,lm.mix(c,K,.2),w*.4) for j in range(k)),a,b)
 def leader(self,pt,end,k,c=W):
  x,y=self.xy(*pt);X,Y=end
  return ln(x,y,X,Y,c,1)+ci(x,y,2.5,K,c,1.1)+kn(X,Y,k)
def sheet(title,symbol,st,foot,tag,z):
 b=lm.register(z)+frame(title,'06     /     AX.'+symbol,st,foot,'SAINT BELL    /    SECTION  '+symbol+'       ·       '+tag,'MECHANICAL  ATLAS')
 return b+bigpanel(48,170,1080,854)+bigpanel(1150,170,602,410)+bigpanel(1150,604,602,420)
def basis(ax,x,y):
 out=''
 for a,b,k in ((1,0,'E'),(0,1,'N')):
  u,v=(a+b*ax.a),a*ax.b-b*ax.c
  l=hypot(u,v);u,v=u/l,v/l
  out+=arrow(x,y,x+u*46,y+v*46,G,1.2)+tx(x+u*61,y+v*61+5,k,14,L,fe,'middle')
 return out+ci(x,y,3,B,SK,1)
def row(x,y,k,title,text,maxcols=22):
 return kn(x+13,y-8,k)+tx(x+36,y,title,18,C1)+para(x+36,y+27,text,maxcols,16,23,P)
def crown():
 b=sheet('高廊　承重与断供','I','D0　·　R1-14 总槽　/　R1-07 悬轿　/　R1-01 南井','标高以 Y 136 H 为零　　·　　总槽在 Z 8 H，南端井口在 Z 0 H　　·　　白色虚线只表示投影关系。','双塔与主槽','1')
 a=Ax(461,864,19.35,.46,.145,.33,.91)
 m=''
 # Two north spines, one four-rail girder. The top anchors lie in the north depth, not at the well mouth.
 for x,z,h in [(-10,20,28),(9,21,22)]:
  m+=a.box(x,z,4.9,4.4,16,21,C6,'tone2')
  for dy in [0,1,8,16]:
   m+=a.box(x,z,5.7,5.1,dy,.6,C5,'tone0')
  for dx in [-1.8,-1,1,1.8]:
   m+=a.rod((x+dx,-3,z-2.25),(x+dx,16,z-2.25),.24,C4,False)
  for dx in [-2.05,2.05]:
   m+=a.face([(x+dx,16,z-2.2),(x,h,z),(x,16,z-2.2)],C4 if dx<0 else C5)
  m+=a.face([(x+2.05,16,z-2.2),(x,h,z),(x+2.05,16,z+2.2)],C6,K,1.8)
  m+=a.rod((x,15,z-2.2),(x,h,z),.26,C1)
  for d in [-1,1]:m+=a.line((x+d*.55,h-1.2,z),(x+d*6.5,16,20),G,1.5)
  X,Y=a.xy(x,h,z);m+=tx(X+12,Y-7,'+'+str(h)+' H',16,W,fe)
 m+=a.truss((-16,16,20),(16,16,20),1.65,16,.47)+a.truss((-16,16,18.5),(16,16,18.5),1.65,16,.47)
 for x in range(-16,17,2):m+=a.rod((x,16,18.5),(x,16,20),.23)
 m+=a.leader((-12,16,18.5),(142,405),'A')
 b+=g(m,name='north-frame')
 m=a.box(17,18,12,3.3,.03,.78,C5,'tone0')+a.truss((11,0,17),(22,0,17),1.9,8,.29)
 m+=a.rod((10,-5,19),(19,-1.6,17),.4)
 for z in [17,18.85]:
  m+=a.rod((14,.36,z),(21,.36,z),.24,C1)+a.rod((21,.36,z),(23.1,1.2,z),.24,C1)+a.rod((23.1,1.2,z),(24.7,1.05,z),.21,C3)
 m+=a.line((22.2,0,16.48),(22,-3.7,16.48),C3,2.5)+a.rod((22,-3.7,16.48),(23.9,-4.6,16.48),.7,C6)
 m+=a.leader((24.5,1.05,17.0),(1064,706),'D')
 b+=g(m,name='east-remains')
 m=a.box(0,11.4,32,6.8,0,.6,C5,'tone0')
 m+=a.truss((-16,-.6,8),(16,-.6,8),1.45,18,.33)
 for s in (-1,1):
  m+=a.box(10*s,6.1,12,4,0,.46,C4,'tone1')+a.truss((4*s,-.46,4.1),(16*s,-.46,4.1),1.15,8,.24)
  m+=a.rod((4*s,-1,4.5),(10*s,-4.6,16),.42)
 m+=a.band(0,0,2.25,4.12,0,.71,C5,0,2*pi,18,'tone0')
 m+=a.band(0,0,2.25,2.56,.12,.24,C1,0,2*pi,20)
 m+=a.leader((0,.1,-2.35),(654,950),'E')
 m+=dash(a.line((0,0,0),(0,0,8),W,1))
 b+=g(m,name='south-receiver')
 m=''
 for j in range(4):
  z=7.3+j*.91;dy=-.94-j*.75;x=-8-j*1.03
  r=a.rod((0,.45,8),(-1.9-j*.69,dy,z),.8,C1,False)+a.rod((-1.9-j*.69,dy,z),(x,dy,z),.8,C1,False)
  r+=a.rod((x,dy,z),(x,-9.45,z),.8,C1,False)+a.box(x,z,1.18,1.25,-6.2,.4,C5)+a.box(x,z,1.16,1.23,-7.66,.41,C5)
  r+=a.box(x,z,1.1,1.3,-6.86,.32,C3)
  m=g(r,name='west-main-'+str(j+1))+m
 m+=a.leader((-11,-6.82,10.03),(212,881),'C')
 b+=g(m,name='blocked-mains')
 m=''
 # 11 H pressure vessel incl. cast lower neck. Valve center at local Y .90 H.
 m+=a.round(0,8,.9,1.8,1.8,C5)+lm.wheel(*a.xy(0,.9,7.03),14,8)
 # Draw the front faces of the stepped taper only. Full ellipses in the middle would slice the vessel into plates.
 def collar(y0,r0,y1,r1,col):
  u=''
  start=pi*.86
  for j in range(18):
   t0=start+pi*j/18;t1=start+pi*(j+1)/18
   def pt(t,r,y):return (r*cos(t),y,8+r*sin(t))
   shade=lm.mix(col,K,min(.65,abs(j-6)*.054))
   u+=a.face([pt(t0,r0,y0),pt(t1,r0,y0),pt(t1,r1,y1),pt(t0,r1,y1)],shade,lm.mix(shade,K,.23),.8)
  return u
 m+=collar(1.8,.9,2.25,1.2,C1)+collar(2.25,1.2,4,2.34,C5)+collar(4,2.34,4.26,2.47,C1)
 m+=collar(4.26,2.47,6.34,3.21,C5)+collar(6.34,3.21,6.6,3.30,C1)+collar(6.6,3.3,8.25,3.4,C5)
 m+=collar(8.25,3.46,8.5,3.46,C1)+collar(8.48,3.4,10.69,3.4,C5)+collar(10.69,3.46,10.92,3.46,C1)
 m+=collar(10.92,3.4,12.5,3.4,C5)+a.round(0,8,3.51,12.8,.32,C1,'tone0')
 for x in [-2.9,-1.95,-1,0,1,1.95,2.9]:
  z=8-sqrt(3.4**2-x**2)
  m+=a.rod((x,12.65,z),(x,7.77,z),.09,C4,False)
 m+=lm.markplate(*a.xy(.22,9.33,4.73),.99,C1)
 b+=g(m,name='casting')
 m=''
 for j,x in enumerate([-2.4,0,2.4]):
  q1=a.truss((x,16,20),(x,16,8),1.65,7,.25)
  q1+=a.chain(x,8,14.35,12.66,.39)
  for s in (-1,1):
   q1+=a.rod((x+s*.91,14.35,8),(x+s*.32,12.66,8),.13,C4)
   q1+=a.box(x+s*.32,8,.17,.45,13.04,.48,C1)
  q1+=a.rod((x-.57,12.86,8),(x+.57,12.86,8),.13,C1)
  m+=g(q1,name='tongue-'+str(j+1))
 m+=a.rod((-3.75,14.35,8),(3.75,14.35,8),.19,C5)
 m+=a.leader((2.4,13.6,8),(761,599),'B')
 b+=g(m,name='south-arms')
 b+=note(74,209,'北墩后退，三道挑梁向南伸出')+basis(a,100,942)
 b+=tx(1105,994,'东侧断臂位于桁架以外。地坪在总槽南面局部剖开。',16,P,fb,'end')
 # Same elevation on each of the three arms. The bronze strand and diagonal ties carry different stresses.
 m=note(1175,212,'B　分叉双耳　/　同构三组')
 for x in [1264,1451,1638]:
  m+=lm.truss(x-85,240,170,40,4,False)+lm.mold(x-24,271,48,13,'@plate',4)
  m+=lm.chain(x,281,121,1.09)+lm.beam(x-62,282,x-21,398,7)+lm.beam(x+62,282,x+21,398,7)
  m+=lm.mold(x-60,423,120,17,'@rail',6)
  for s in [-1,1]:m+=lm.beam(x+s*20,386,x+s*20,421,15,'@tin',2)
  m+=lm.beam(x-30,402,x+30,402,7,'@tin')+lm.stud(x,402,5)
 for j,x in enumerate([1264,1451,1638]):m+=tx(x,472,['−2.40 H','X  0','+2.40 H'][j],16,L,fe,'middle')
 m+=para(1176,516,'一道方环青铜链夹在两片耳板内，两根斜杆收进同组横销。三副承重耳铸在同一顶箍，维修环另有自己的悬点。',32,17,27)
 b+=g(m,name='load-test')
 b+=row(1176,647,'A','主桁宽 32 H','西塔 X−10、Z20。东塔 X9、Z21。主桁上弦 Y152，纵向挑梁底接三组链。',30)
 b+=row(1176,747,'C','旧黄铜总管 × 4','底阀直径 1.8 H。四管向西转入玄武岩墩，冷铁闸板长闭。十年前已断供。',30)
 b+=row(1176,847,'D','悬轿残臂','止于 X25、Z18。卷轨和垂缆保留焦边。三处滑梭泊位另沿外廊分布。',30)
 b+=row(1176,947,'E','回井受台','井口直径 4.5 H，正对秤砣堂动盘。本拍盘仍在下方。',30)
 return svg(b)
def church():
 b=sheet('秤砣堂　离地的一刻','II','SB29　·　R2-01 内盘　/　R2-16 穹顶　/　R5-30 锁座','X 0 · Z 0 共用一根升井轴　　·　　仅内盘和连接件沿 Y 轴上移　　·　　动盘高度取运动中间样本。','动盘与外环','2')
 a=Ax(562,723,45,.45,.16,.41,1)
 m=''
 # Back wall and split ribs terminate on the fixed outer seat.
 for s in [-1,1]:
  x=s*6.2
  m+=a.box(x,2.47,1.28,1.25,6.35,9.54,C6,'tone2')
  m+=a.box(x,2.47,1.71,1.77,6.1,.4,C4,'tone0')+a.box(x,2.47,1.7,1.76,.5,.76,C5)
  m+=a.rod((s*6.25,5.9,2.6),(s*2.58,8.61,2.6),.45,C4)
  m+=a.rod((s*6.25,6.2,2.6),(s*4.85,7.69,2.6),.25,C5)
  for j in range(6):
   X=x-s*(.85+j*.26);h=5.54-j*.57
   m+=a.round(X,2.27,.13,h,h-.6,C1,'tone2')+a.round(X,2.27,.153,h,.1,C5)
  m+=a.box(x-s*1.48,2.27,1.65,.52,.66,.58,C5)
  m+=a.truss((s*2.6,-.28,1.4),(s*7.5,-.28,1.4),1.12,7,.18)
  m+=a.rod((s*3.5,-.8,1.4),(s*5.5,-3.64,1.4),.41,C5)
 b+=g(m,name='flanking-structure')
 # Three truncated strands on the northern rear ledge. Ghost bore projected for the clearance check.
 m=a.box(0,2.9,7.8,.44,8.83,.31,C5)
 for j,(x,y) in enumerate([(-2.1,5.8),(-.4,4.9),(2.2,6.2)]):
  m+=g(a.chain(x,2.86,8.58,y,.205)+a.box(x,2.86,.42,.44,8.79,.32,C1),name='broken-'+str(j+1))
 m+=a.leader((2.2,6.16,2.86),(811,523),'A')
 b+=g(m,name='roof-stubs')
 m=a.band(0,0,2.6,3.76,9,.4,C4,0,pi,16,'tone0',.003)
 m+=a.band(0,0,2.6,2.76,8.64,.19,C1,0,pi,16)
 for s in [-1,1]:
  for j in range(3):
   x=s*(3.79+j*.7)
   m+=a.box(x,1.08+j*.3,.8,2.21,8.9-j*.32,.5,C4,'tone0')
  m+=a.rod((s*6.18,6.03,2.26),(s*4.89,7.94,.91),.28)
 b+=g(m,name='roof-arc')
 m=''
 for x in [-1.4,0,1.4]:
  m+=a.rod((x,-3.64,3.38),(x,7.97,3.38),.12,C5)+a.box(x,3.38,.26,.4,-.22,2.62,C6)
 for x,z in [(-1.12,-.69),(1.12,-.69),(0,1.25)]:
  m+=a.round(x,z,.28,-.7,2.7,C5)+a.round(x,z,.36,-1.04,.23,C1)
 m+=a.band(0,0,2.25,4.14,0,.59,C4,0,2*pi,28,'tone0',.004)+a.band(0,0,2.26,2.45,.025,.15,C1,0,2*pi,28)
 # West and east stone wings. West bowl, flip gate and east valve are never parented to the pan.
 for s in [-1,1]:
  m+=a.box(s*6.15,0,4.81,3.12,0,.58,C4,'tone0')
  m+=a.truss((s*3.82,-.55,-1.34),(s*8.17,-.55,-1.34),.87,6,.17)
  for x in [4.38,7.98]:m+=a.rod((s*x,-.4,-1.34),(s*x,-3.57,-1.34),.29,C5)
  m+=a.rod((s*4.28,-1.31,-1.34),(s*6.28,-3.18,-1.34),.27,C5)
 m+=a.box(-3.15,0,1.03,1.52,.03,.06,K)
 # The western flap has been opened from below on this branch.
 m+=a.box(-3.61,0,.13,1.47,.02,1.04,C5)
 for j in range(6):m+=a.rod((-3.6,-.05,-.63+j*.25),(-3.6,-.93,-.63+j*.25),.042,C1)
 for j in range(3):
  m+=a.round(-4.6,0,.07,.058+j*.035,.057,W)
 m+=a.round(2.8,0,.25,.44,.52,C5)+a.round(2.8,0,.29,.14,.08,C1)
 m+=lm.wheel(*a.xy(2.8,.51,0),12,6)+lm.markplate(*a.xy(2.91,.39,-.18),.16,C1)
 m+=a.leader((-4.6,.1,0),(275,620),'B')+a.leader((-3.16,-.15,0),(327,794),'C')+a.leader((2.8,.37,0),(815,723),'D')
 b+=g(m,name='fixed-outer-ring')
 # Engine held at one in-flight sample. Rear working lines and broken ends stay behind the bore.
 m=''
 for x in [-2.25,2.25]:
  m+=dash(a.line((x,0,0),(x,9.51,0),L,1.1))
 m+=dash(a.line((0,-1,0),(0,10.55,0),C1,1.6),'5 5')
 y=3.3
 m+=a.round(0,0,2.16,y-.45,.11,C6)+a.round(0,0,2.25,y,.46,C4,'tone0')
 m+=a.band(0,0,2.06,2.12,y+.02,.025,C1,n=24)+a.band(0,0,1.61,1.66,y+.02,.025,C1,n=24)
 for j in range(24):
  m+=lm.stud(*a.xy(2.19*cos(j*pi/12),y+.035,2.19*sin(j*pi/12)),2.1)
 m+=a.leader((-1.95,y,0),(331,477),'E')
 m+=arrow(*a.xy(0,y+.1,0),*a.xy(0,7.02,0),L,2.6)
 m+=lm.dim(*a.xy(-2.25,y,-2.95),*a.xy(2.25,y,-2.95),'4.50 H',L,16)
 m+=lm.dim(*a.xy(-2.6,9.49,0),*a.xy(2.6,9.49,0),'5.20 H',L,16)
 b+=g(m,name='moving-pan')
 b+=note(74,209,'剖去南侧穹壳与井肩')+basis(a,101,939)
 b+=tx(1105,995,'井下三动轮组在图外，竖轨从北槽接入。浅色竖虚线仅标动盘边界。',16,P,fb,'end')
 m=note(1175,212,'叠合平面　/　北在上')
 X,Y,r=1452,387,42
 m+=box(X-5.33*r,Y-1.14*r,10.66*r,2.28*r,C6,SK,2)
 m+=ci(X,Y,3.6*r,C6,K,2)+ci(X,Y,2.6*r,SK,C1,1.8)+ci(X,Y,2.25*r,'@plate',L,2)
 m+=dash(ln(X-5.47*r,Y,X+5.47*r,Y,G,1)+ln(X,Y-3.6*r,X,Y+3.72*r,G,1))
 m+=lm.dim(X-2.25*r,Y+23,X+2.25*r,Y+23,'4.50 H',W,16)
 m+=lm.dim(X-2.6*r,Y-12,X+2.6*r,Y-12,'5.20 H',C1,16)
 m+=lm.mold(X-2.74*r,Y-3.03*r,5.48*r,.41*r,'@plate',3)
 for x in [-2.1,-.4,2.2]:m+=ci(X+x*r,Y-2.86*r,4,C1,K,1)
 m+=kn(X+3.2*r,Y-2.86*r,'A')
 for x,k in [(-4.6,'B'),(-3.15,'C'),(2.8,'D')]:
  m+=ci(X+x*r,Y,5.5,C1,K,1)+ln(X+x*r,Y+7,X+x*r,Y+58,P,1)+kn(X+x*r,Y+58,k)
 m+=tx(X,559,'0.35 H  /  单侧余隙',17,L,fb,'middle')
 b+=g(m,name='plan-superposition')
 b+=row(1176,648,'A','三截旧链','北肩 Z≥2.7，链尾高 5.8、4.9、6.2 H。升起时只能摆动，不接载荷。',30)
 b+=row(1176,741,'B','三只汤碗','X−4.60。底碗直径 0.14 H，置于固定外圈。',30)
 b+=row(1176,814,'C','西翻栅　/　S01','X−3.15。先从下方以 A3 顶开。本支路已通。',30)
 b+=row(1176,884,'D','总阀　/　报丧领针','X+2.80。领针卡在外侧壳沿，升天后仍留原地。',30)
 b+=row(1176,951,'E','内盘　/　G12','配重、北闸、复压三项齐备，读批号后卡针启动。',30)
 return svg(b)

def bridge_point(x,y,deg):
 t=radians(deg);return (6+(x-6)*cos(t)+y*sin(t),-(x-6)*sin(t)+y*cos(t))
def bridge():
 b=sheet('钢桥　两套承重','III','D3　·　R2-10 西鞍　/　R4-01 床道　/　R4-02 东枢','世界西鞍 X 14　　·　　东枢 X 26　　·　　桥面 Y 0　　·　　床道 Y −4　　·　　桥中点 X 20 作局部原点。','单叶与吊床','4')
 a=Ax(561,674,40.8,.55,.135,.41,.91)
 m=''
 for s in (-1,1):
  x=8.42*s
  m+=a.box(x,.6,2.71,3.7,-.52,5.71,C6,'bond4')
  m+=a.box(x,.6,3.22,4.21,0,.52,C5,'tone0')
  m+=a.box(x,.6,3.59,3.94,-4.59,.47,C5,'tone0')
  m+=a.rod((x,-.55,-1.18),(s*6.37,-1.7,-1.18),.31,C5)
  m+=a.rod((s*8.1,-5.62,1.74),(6.4*s,-2.06,1.74),.31,C5)
  m+=a.box(6.57*s,.12,1.24,2.88,-.06,.35,C4,'tone0')
 m+=a.rod((7.38,0,1.25),(7.38,12.65,1.25),.4,C5)
 m+=a.rod((9.05,0,1.25),(7.38,12.65,1.25),.29,C5)
 for j in range(7):
  h=j*1.65;m+=a.rod((7.38,h,1.25),(9.05-(h+1.64)/12.65*1.67,h+1.64,1.25),.13,C4)
 m+=lm.wheel(*a.xy(7.38,12.65,1.25),20,8)
 m+=a.leader((7.38,12.65,1.25),(1017,239),'C')
 m+=a.leader((-6,0,-.65),(189,557),'A')
 b+=g(m,name='two-abutments')
 m=''
 # A separate steel spine in the rear plane, cantilevering short brackets forward.
 m+=a.truss((-7.53,-2.3,1.97),(7.53,-2.3,1.97),.47,13,.15)
 m+=a.truss((-6.9,-4.11,.01),(6.95,-4.11,.01),.52,12,.16)
 for j in range(6):
  x=-6.9+j*13.85/5
  m+=a.rod((x,-2.3,1.96),(x,-4.14,1.96),.12,C1)
  m+=a.rod((x,-4.14,.01),(x,-4.14,1.96),.12,C5)
  m+=a.rod((x,-4.14,.01),(x,-3.48,1.96),.10,C5)
 for j in range(28):
  x=-6.9+(j+.5)*13.85/28
  m+=a.box(x,.81,13.85/28-.016,1.64,-4,.13,C4,'tone1')
 for x in [-6.9,6.95]:
  for j in [-.33,.33]:m+=a.rod((x+j,0,-.18),(x+j,-4,-.18),.07,C1)
  for j in range(10):m+=a.rod((x-.33,-.22-j*.4,-.18),(x+.33,-.22-j*.4,-.18),.052,C4,False)
 m+=a.leader((1.41,-3.42,1.96),(702,917),'D')
 m+=a.leader((-6.9,-2,-.18),(168,776),'E')
 b+=g(m,name='fixed-catwalk')
 m=''
 for z in [-1.1,1.1]:
  m+=a.rod((-6,-.57,z),(6,-1.24,z),.17,C5)
  for j in range(12):
   x=-6+j;y=-.57-.67*j/12
   m+=a.rod((x,y,z),(x+.5,-.14,z),.102,C4)+a.rod((x+.5,-.14,z),(x+1,y-.67/12,z),.102,C4)
  m+=a.rod((-6,-.14,z),(6,-.14,z),.16,C5)
 for j in range(12):
  x=-5.5+j;m+=a.box(x,0,.992,2.43,.0,.15,C5,'tone0')
  m+=lm.stud(*a.xy(x,0,-.99),2.4)
  m+=lm.stud(*a.xy(x,0,.99),2.4)
 m+=a.rod((6,0,-1.4),(6,0,1.36),.48,C1)+lm.wheel(*a.xy(6,0,-1.4),17,9)
 m+=a.leader((6,0,-1.4),(989,657),'B')
 m+=a.line((-5.44,.02,1.25),(7.38,12.65,1.25),SK,5)+a.line((-5.44,.02,1.25),(7.38,12.65,1.25),C1,2.3)
 m+=lm.stud(*a.xy(-5.44,.02,1.25),5)
 b+=g(m,name='bridge-leaf')
 m=''
 for j in range(0,91,3):
  x,y=bridge_point(-6,0,j)
  if j:
   xx,yy=bridge_point(-6,0,j-2)
   m+=a.line((xx,yy,-1.1),(x,y,-1.1),L,1.3)
 m+=dash(a.line((6,0,-1.1),(6,12,-1.1),L,1.2))
 m+=lm.dim(*a.xy(-6,1.97,-1.1),*a.xy(6,1.97,-1.1),'12.00 H',W,17)
 m+=lm.dim(*a.xy(-9.89,-4,-1.27),*a.xy(-9.89,0,-1.27),'4 H',L,16)
 m+=tx(218,264,'叶端扫掠　R 12 H',19,L)+tx(218,304,'净跨之外，固定背梁接两岸。',17,P)
 b+=g(m,name='sweep')+basis(a,100,928)+note(74,209,'下层检修口随时可用，桥翼独立转动')
 b+=tx(108,995,'虚弧为几何轨迹。前侧栏杆已剖去。',16,P)
 m=note(1175,211,'按同一东枢测算，检修道始终留在原位')
 for n,(ang,code,desc) in enumerate([(90,'BEAST','先走床道'),(47,'BGATE','落桥途中'),(0,'D3','压实西鞍')]):
  X=1264+n*182;Y=434;s=11.47
  def xy(x,y):return X+s*x,Y-s*y
  m+=box(X-7.65*s,Y+4*s,15.3*s,6,C5,SK,1)
  for sign in [-1,1]:
   m+=box(X+(6 if sign>0 else -7.7)*s,Y,1.7*s,6,C4,SK,1)+ln(*xy(6.99*sign,0),*xy(6.99*sign,-4),C4,3)
  m+=ln(*xy(7.38,0),*xy(7.38,12.65),I,4)+ci(*xy(7.38,12.65),4,C5,L,1)
  m+=poly([xy(*bridge_point(x,y,ang)) for x,y in [(-6,0),(6,0),(6,-1.24),(-6,-.57)]],C1,K,1)
  m+=ln(*xy(*bridge_point(-5.44,.02,ang)),*xy(7.38,12.65),P,1)
  m+=ci(*xy(6,0),4,SK,C1,2)
  m+=tx(X,261,code,17,L,fe,'middle')+tx(X,531,desc,17,W,fb,'middle')
 b+=g(m,name='three-instants')
 b+=row(1176,647,'A','西鞍　/　局部 X−6','落座后承压。西下弦深 0.57 H。先走下层可到关下。',31)
 b+=row(1176,715,'B','东枢　/　局部 X+6','东下弦深 1.24 H。先破总闸，再摘钩放桥。',31)
 b+=row(1176,786,'C','吊索　/　同面引导','西锚点 (−5.44, 0.02)，东导轮 (+7.38, 12.65)。竖起时收索，落下时放索。',31)
 b+=row(1176,877,'D','床道　/　独立吊架','背梁、吊条、脚板及吊耳留在两岸同一固定组。',31)
 b+=row(1176,946,'E','两端梯　/　西 −6.90，东 +6.95','梯脚低 4 H。D3 时斜轨复通，高处天车仍上仰。',31)
 return svg(b)
def specials():
 yield ('AX1','高廊 · 承重与断供','D0  114  107  101  R1-14  R1-07  R1-01',crown(),[('构造','三组单链双耳、四条西管、东部残轿、南部受台'),('参考','1A · 1B · D0')])
 yield ('AX2','秤砣堂 · 离地的一刻','SB29  201  214  216  530  R2-01  R2-14  R2-16  R5-30  G04 S01 G12',church(),[('构造','旧链、内盘、外圈三者独立。领针随固定阀壳留在东侧。'),('参考','2A · 2C · 5E · SB29')])
 yield ('AX3','钢桥 · 两套承重','BEAST  BGATE  D3  210  401  402  R2-10  R4-01  R4-02  G09 S02',bridge(),[('构造','上层绕东枢旋转，床道固定。中间角度为转动示意。'),('参考','4A · D3')])
