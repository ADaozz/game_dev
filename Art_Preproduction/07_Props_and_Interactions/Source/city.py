"""Functional elevational and section drawings keyed to mechanisms.psv. All vectors native."""
from atelier import *
BASE=Path(__file__).resolve().parent.parent
cards=list(csv.DictReader((BASE/'Source/mechanisms.psv').open(),delimiter='|'))
rooms={i['number']:i for i in csv.DictReader((BASE.parent/'14_Production_Manifest/Spatial/rooms.csv').open(encoding='utf-8-sig'))}
assert len(cards)==64 and len(rooms)==220
def shaft(x,y,w,h,c='@rod'):
 return box(x,y,w,h,c,SK,2,1.5)+rep(lambda i:ln(x+w*(.18+.54*i),y+3,x+w*(.18+.54*i),y+h-4,G,.65),2)+fl(x-w*.12,y-3,w*1.24,10,c,2)+fl(x-w*.12,y+h-7,w*1.24,10,c,2)
def water(y,depth,w=535,c=G):
 return g(box(-w/2,y,w,depth,c,N),0,0,1,0,.15)+rep(lambda j:ln(-w/2+((j*91)%int(w-64)),y+(j*17)%depth,-w/2+((j*91)%int(w-64))+16+j*13%47,y+(j*17)%depth,c,1.15),26)+ln(-w/2,y,w/2,y,c,1.25)
def chain(x,y,n,k=1,a=0,c=B):
 link=box(-5,0,10,18,'@black',c,1.8,4)+box(-1.8,13,3.6,17,'@iron',K,1,1.8)
 return g(rep(lambda i:g(link,0,i*26),n),x,y,k,a)
def stone(x,y,w,h,dim=1):
 return g(box(0,0,w,h,'@stone',K,1.5,2)+box(1,h*.64,w-2,h*.34,'@h',N)+p(f'M2 {h-3}V2H{w-3}L{w-6} 6',N,P,.9)+p(f'M{w*.64} 1l-7 5 6 5 -3 4',N,I,1),x,y,1,0,dim)
def pier(x,y,w,h,n=6):
 return rep(lambda j:stone(x+1.5*(j%2),y+h*j/n,w-1.5*(j%2),h/n,.76+.12*(j%3)),n)
def wall(x,y,w,h,m=5,n=4):
 return rep(lambda j:g(rep(lambda i:stone((i+.05)*w/m,0,w/m*.989,h/n,.65+(i*j%3)*.1),m),x+(j%2)*w/m*.1,y+j*h/n),n)
def iron(x,y,w,h):
 return box(x,y,w,h,'@black',K,2,2)+hatch(x+1,y+1,w-2,h-2)+fl(x,y,w,12,'@fe',max(2,int(w/30)))+fl(x,y+h-12,w,12,'@fe',max(2,int(w/30)))
def vent(x,y,k=1):
 s=p('M-75 34Q-65 24 -63 6L-58 -20Q-43 -40 -23 -40L-17 -50H17L23 -40Q43 -40 58 -20L63 6Q65 24 75 34Z',SK,B,4)
 s+=rep(lambda j:shaft(-58+15*j,-21,5,52,'@cu') if j not in [3,4] else ln(-55+15*j,-24,-55+15*j,-17,B,6),8)
 s+=fl(-81,33,162,11,'@brass',6)+emblem(0,-32,.4)
 return g(s,x,y,k)
def bell(x,y,k=1,tilt=0):
 b=rep(lambda j:box(-20+24*j,-66,15,20,'@cu',K,2,5),2)
 b+=p('M-62 38Q-40 20 -38 -15Q-37 -53 0 -51Q37 -53 38 -15Q40 20 62 38Z','@cu',SK,2)+el(0,39,62,10,SK,B,3)+p('M-43 14Q0 4 43 14 M-39 6Q0 -4 39 6M-31 -31Q0 -21 31 -31',N,D,3)+emblem(0,-4,.45,P)+ln(0,35,0,52,I,5)+ci(0,52,8,'@fe',K,1)
 return g(b,x,y,k,tilt)
def wheel(x,y,r=42,spokes=8,angle=0,c=B):
 b=ci(0,0,r,K,SK,6)+rep(lambda j:g(p(f'M-4 -5L-2 {-r}H2L4 -5Z','@iron',K,1),0,0,1,j*360/spokes),spokes)+ci(0,0,r,N,c,5)+ci(0,0,r-5,N,D,1)+ci(0,0,r*.22,'@brass',SK,2)+screw(0,0,r*.12)+screw(r-1,0,3.5)
 return g(b,x,y,1,angle)
def dial(x,y,k=1,amt=.72):
 b=ci(0,0,39,'@cu',SK,2)+ci(0,0,34,'#C9C1AC',K,2)+rep(lambda i:g(ln(0,-31,0,-24 if i%4==0 else -27,R if i>19 else K,1.4),0,0,1,-130+i*260/24),25)+g(p('M-2 8L0 -27L2 8Z',K,K,1),0,0,1,-130+260*amt)+screw(0,0,4)+emblem(0,17,.32,I)+p('M-24 -16Q-14 -33 14 -27 M-24 -10Q-14 -27 5 -26',N,W,1.4)
 return g(b,x,y,k)
def mirrorplate(x,y,k=1):
 return g(p('M-36 -39H-53V33H35Z',N,I,6)+g(box(-8,-62,16,124,'@black',SK,2)+box(-9,-54,4,108,'@iron',G,1)+ln(-11,-29,-11,28,W,2)+screw(0,-54,4)+screw(0,54,4),0,0,1,-45),x,y,k)
def truss(x,y,length,h=32,n=6):
 b=rep(lambda i:p(f'M{i*length/n} 0l{length/(n*2)} {h} {length/(n*2)} {-h}',N,I,7),n)+fl(0,-7,length,14,'@fe',n+1)+fl(0,h-4,length,8,'@black',n+1)
 return g(b,x,y)
def ladder(x,y,h,w=32):
 return box(x-w*.5,y,w,h,SK,N)+rep(lambda i:fl(x-w*.5,y+14*i,w,5,'@fe',2),int(h/14))+ln(x-w*.5,y,x-w*.5,y+h,B,2)+ln(x+w*.5,y,x+w*.5,y+h,B,2)
def cracks(x,y,k=1):
 return g(rep(lambda j:g(p('M0 0L11 -4L17 1L24 -3L41 0L56 -6 M24 -3L32 -16L39 -14',N,SK,2.4),0,0,.8+.04*(j%4),j*47),8),x,y,k)
def bars(x,y,w,h,n=8):
 return rep(lambda i:shaft(x+i*(w-6)/(n-1),y,6,h),n)+fl(x-5,y-3,w+10,8)+fl(x-5,y+h-5,w+10,8)
def lever(x,y,l=65,angle=0):
 return g(ln(0,0,0,-l,I,7)+shaft(-6,-l-4,12,23,'@cu')+screw(0,0,7),x,y,1,angle)
def base(y=97,x=-239,w=478):
 return stone(x,y,w,29)+hatch(x,y+12,w,16)
def lamp(x,y,k=1):
 return g(p('M-12 -18L-25 10L-19 26H19L25 10L12 -18Z','@warm',B,2)+fl(-17,-26,34,9,'@brass',2)+fl(-26,22,52,8,'@black',2)+ln(0,-26,0,-43,I,4),x,y,k)
def bladecr(x,y,k=1,a=0):
 return g(p('M-49 -16L-47 1L-53 10Q12 8 66 -13L48 -16L35 -25L31 -19L18 -26L15 -18L1 -24L-4 -17L-26 -22Z','@crystal',A,1.8)+p('M-47 3L58 -13L9 -13Z',U,P,1),x,y,k,a)
def paper(x,y,w=85,h=113,c=P,ang=0):
 b=box(0,0,w,h,c,SK,2)+rep(lambda i:ln(w*.12,18+i*9,w*(.74+(i%3)/15),18+i*9,I,1.5),max(1,int(h/9)-4))+box(2,h-9,w-5,7,'@h',N)+ci(w*.76,h-14,6,R,K,.5)+screw(6,6,2.8)
 return g(b,x,y,1,ang)
def weight(x,y,k=1):
 return g(p('M-16 -36L-24 18L-16 35H16L24 18L16 -36Z','@rod',SK,2)+fl(-23,-31,46,9)+fl(-24,12,48,8)+emblem(0,2,.53),x,y,k)
def ear(v,state):
 t=state;h=[38,40,34,36][v-29];x=0;y=42
 b=''
 if v==29:b=iron(-216,-137,432,60)+truss(-187,-72,375,9,4)
 if v==30:b=truss(-244,-130,488,39)+p('M-234 -84Q-153 -71 -142 18L-127 36L-110 -21Q-91 -67 0 -80Q99 -63 115 -12L130 35Q150 -63 237 -83',N,I,10)+bell(-193,54,.66,-9)
 if v==31:b=wall(-206,-138,397,53,5,2)+p('M-202 50V-7Q-178 -91 -56 -92H56Q178 -91 202 -7V50L186 51Q157 -68 59 -67H-59Q-157 -68 -186 51Z','@stone',K,2)+water(106,32)
 if v==32:b=g(wall(-178,-34,333,74,4,2),-12,-94,1,-13)
 sh=p('M-76 -70H76L54 -12L0 7L-54 -12Z','@fe',SK,2.4)+p('M-66 -63H66L48 -19L0 -1L-48 -19Z','@h',G,1.1)+rep(lambda i:screw([-55,55,-39,39][i],[-54,-54,-28,-28][i],6.3),4)+emblem(0,-28,.8)
 if v==31:
  b+=g(sh,0,-33,.88)+wheel(0,-22,31,6,t*85)+p('M-31 -20L-133 59M31 -23L157 -11',N,P,1.5);y=64
 else:b+=sh
 if v==32:b+=g(fl(0,0,85,27,'@fe',2)+emblem(42,18,.32),65,-33,1,-15*t)
 if v==29:b+=p('M-46 12Q-88 41 -74 61L-96 86M-43 14Q-87 34 -80 57L-90 77M-84 56L-103 72',N,D,3)
 ring=ci(0,h+1,h+6,N,'@brass' if v in (30,31) else I,12)+ci(0,h+1,h+11,N,SK,1.9)
 ring+=p(f'M{-h*.259} {1+h+h*.966}q{h*.259} {h*.068} {h*.518} 0',N,W,2.6)+box(-9,-11,18,20,'@fe',SK,2,3)+screw(0,-7,5)
 if t==1:ring+=p(f'M-125 154L-8 {2*h+8}Q-13 {2*h-3} -1 {2*h-12}Q17 {2*h-7} 7 {2*h+7}Z',N,P,3)
 if t==2:ring+=p(f'M-5 {2*h-1}l7 1',N,W,2.5)
 b+=g(ring,0,y-h,.97,[-3,13,-6,2][t])
 b+=dim(65,60,65,60+h,'',G,10)+tx(91,73,'Ø 0.'+str(h)+' H',13,P,fe)
 return b
def appliance(kind,t):
 b=base()+shaft(-65,-70,130,162)+fl(-84,-18,168,24,'@fe',6)+fl(-82,45,164,20,'@black',6)+truss(-242,-130,484,18,8)
 b+=p('M-235 42H-75 M68 47H163V-66H237',N,K,30)+p('M-235 42H-75 M68 47H163V-66H237',N,'@fe',24)+shaft(139,-22,47,80)
 b+=wheel(0,19,53,8,t*29)+dial(0,-79,.95,(.82,.55,.03,.05)[t] if kind==40 else [.02,.39,.72,.69][t])
 if kind==40:
  b+=paper(-224,-86,79,83,A,-3)+fl(77,-47,52,78,'@brass',3)
  if t<2:b+=g(p('M-28 -35Q22 -65 46 -24L33 44L22 29L7 58L-11 38L-19 52Z','@fur',K,2)+rep(lambda i:ln(-21,i*5-25,40,i*4-28,D,2),9),94+t*35,0,1,-13*t)
  if t>0:b+=p('M125 -6Q193 -17 180 -88M126 -17Q162 -41 137 -106M134 4Q191 21 213 -19',N,L,2)
  if t>1:b+=p('M69 63l6 32 5 -27 5 15 6 -24M-71 64l6 23 5 -20 6 26 8 -31',G,P,.7)
 elif kind==42:b+=water([32,57,77,88][t],42)+lever(200,31,78,-15+18*t)+ladder(-169,-107,209)
 return b
def bench():
 return fl(-232,30,464,24,'@leather',8)+rep(lambda i:shaft(-204+361*i,56,38,67,'@leather'),2)+base(121)
def hallw(x,y,w,h):
 m=25;path=f'M{x} {y+h}V{y+68}Q{x} {y+15} {x+w/2} {y}Q{x+w} {y+15} {x+w} {y+68}V{y+h}'
 return p(path,N,K,24)+p(path,N,'@iron',17)+p(path,N,G,2)+g(emblem(0,0,.5),x+w/2,y+13)
def stairs(x,y,n,w,h):
 return rep(lambda i:stone(x+i*w,y+i*h,w+2,15),n)
def basket(x,y,k=1):
 return g(p('M-39 -9L-29 28H29L39 -9Z','@brass',K,2)+rep(lambda i:ln(-35,-5+i*5,35,-5+i*5,D,1.7),6)+rep(lambda i:ln(-31+i*11,-10,-25+i*9,28,D,1.5),6)+p('M-40 -11L0 -58L40 -11',N,P,2)+fl(-45,-18,90,9,'@leather',4),x,y,k)
def arch(i,t):
 f=[0,.48,1,1][t];j=int(t>=2);s=''
 if i in (1,5,36):
  if i==1:
   s=rep(lambda z:shaft(-206+34*z,-132+11*z,29,170-11*z,'@cu'),6)+fl(-224,-8,226,32,'@black',7)+vent(-105,61,1.16)
  elif i==5:s=wall(-226,-133,214,153,4,5)+p('M-216 5L-64 14L-25 24L-111 42L-222 70Z','@stone',K,1.4)+p('M-210 84L-118 53L-26 46L-53 88Z',U if t<3 else K,K,1)+paper(-168,58,30,27,A,-11)
  else:s=wall(-226,-132,211,163,4,4)+vent(-107,58,1.13)+g(vent(0,0),-129,-70,.46)
  s+=base()+hallw(10,-113,196,214)+g(iron(37,-73,140,167)+emblem(106,14,1),0,0,f'{q(1-.8*f)} 1')+wheel(15,-31,19,6,t*21)+g(weight(190,0,.63),0,-35+f*93)
  s+=p('M-86 85L-9 79V-31Q-9 -56 19 -55L191 -55V-42',N,P,1.9) if t<2 else p('M-84 79Q-80 95 -60 89M-4 20V-36L19 -55H191V38',N,G,2)
  if t==1:s+=p('M-95 77L-73 64Q-49 53 -24 63L-20 50L-7 60L2 48L9 67L-9 77L-49 77L-74 90Z','@black',G,1.6)+ci(-10,64,2,G,K,0)+p('M-83 68Q-107 60 -106 42',N,K,5)
  if t>=2:s+=rep(lambda z:el(-53+z*17,96+4*(z%2),4,2,G,N),6)
 if i==2:
  s=base(99)+wall(-223,-122,435,99,5,3)+stairs(-60,11,5,31,22)+shaft(-146,-36,35,131)+p('M-184 -44Q-149 8 0 0Q159 -2 188 -44Z','@stone',K,2)+el(0,-44,188,36,'@stone',K,2)+el(0,-49,166,24,'@black',K,2)
  s+=g(p('M0 0Q181 48 364 -7Q327 74 175 71Q20 68 0 0Z','@stone',SK,2)+p('M21 14Q173 57 343 8',N,P,2)+emblem(167,53,.68,I),-182,-39,f'{q(1-.82*f)} 1')+p('M-139 73Q-21 108 199 31',N,P,1.9)+lever(-129,27,52,-10+f*65)
 if i in (3,4,6):
  s=base()+hallw(-194,-135,250,232)+pier(65,-126,51,222)+pier(153,-92,54,189,5)+fl(145,41,76,23,'@fe',3)+p('M179 49V-110H-51V-72',N,I,3)
  s+=g(bars(-160,-75,189,174,9)+fl(-167,-4,202,15)+emblem(-65,-12,.83)+(rep(lambda z:ln(-158+z*11,65,-158+z*11,96,B,3),18) if i==3 else ''),-165*f if i==6 else 0,-f*90 if i!=6 else 0,f'{q(1-.82*f) if i==6 else 1} {q(1-.5*f) if i!=6 else 1}')
  s+=lever(178,53,74,(-45+92*f) if i!=3 else (9+78*f))
  if i==3:s+=water(84,40)+basket(-183,77,.55)+p('M-99 92l11 -13 11 12 18 -6L-39 95Z',P,K,1)
  if i==4:s+=chain(130,-110,5,.83)+weight(130,4+f*30,.54)+rep(lambda z:ln(-194+z*25,105,-200+z*26,123,D,6),8-j*5)
  if i==6:s+=paper(-132-44*f,6,59,42,P,17+f*45)+ci(-84-38*f,51,10,R,K,2)+ln(-177,0,-93-12*f,54,R,2)
 if i==7:
  s=base(-9,-250,137)+base(-9,109,137)+pier(-238,18,108,110,4)+pier(126,18,108,110,4)+g(bars(0,-15,206,17,9)+fl(0,-16,203,20),-101,-10,.96,-110*f)+screw(-103,-9,10)+g(lever(0,0,42,12+73*f),105,8)+ladder(-61,30,18+f*99,44)
 if i==8:
  for z in range(3):
   b=shaft(-25,-110,50,229)+chain(-48,-116,8,1.1,0,G)+iron(-32,-95,65,37)+iron(-32,64,65,40)+g(p('M27 -16L16 -11L0 -19L2 5L42 31L59 -2Z','@brass',SK,2)+screw(39,8,5),5,5,1,-49 if t>z or j else 0)
   cut=t>z or j
   b+=chain(-69,-29,2 if cut else 6,.83,-90 if not cut else -135,R)+ci(66,-29,10,N,B,4)
   if cut:b+=chain(60,-27,2,.82,16,R)
   s+=g(b,-168+z*168)
 if i==9:
  s=base(115)+rep(lambda z:shaft(-219+z*206,-115,23,225),3)+fl(-230,-127,465,18)+g(fl(-176,-8,352,17,'@brass',10)+screw(0,0,10),0,-55,1,14-28*f)+ln(-169,-96+82*f,-169,44,I,8)+ln(169,-13-82*f,169,74,I,8)+iron(-195,-58+90*f,137,80)+iron(59,41-94*f,137,80)+wheel(0,30,39,8,f*65)+water(-12+f*95,38)
  if t<2:s+=rep(lambda z:ln(-10+z*5,0,-129+z*3,-119,P,1.4),5)
 if i==10:
  s=rep(lambda z:g(hallw(0,-109,82,211)+stone(9,2,63,100)+emblem(40,44,.8),-237+96*z),5)+base()+g(basket(0,0,1.16)+hatch(-42,-6,86,28),-103,49,1,18)
  if t<3:s+=bladecr(-116,45-f*122,.67,-26)
  if t==0:s+=water(-45,170)
 if i==11:
  s=base(-98)+base()+pier(-245,-76,106,173)+pier(150,-76,96,173)+g(iron(-125,0,250,166)+emblem(0,84,2),0,-72,f'1 {q(1-.87*f)}')+wheel(-127,-81,21,7,f*82)+chain(161,-75,4,.88)+weight(161,2+f*61,.78)+water(-17+f*98,49)
 if i in (12,15,34):
  s=base(19,-250,122)+base(19,127,122)+pier(-235,44,67,86,3)+pier(170,44,67,86,3)+fl(-208,-121,132,20)+g(iron(0,-10,131,27)+fl(100,-18,20,41),-124,26,1,48*f)+g(iron(-127,-10,127,27)+fl(-113,-18,20,41),125,26,1,-67*f)+g(cracks(0,0,.65),-2,23,1,.1,1-f)
  s+=dim(-231,-108,-231,12,'4.60 H' if i==15 else '4.50 H',G,11)
  if i==15:s+=p('M-125 117Q-85 51 0 98Q103 126 149 64',N,P,14)+bladecr(4,102,.39,-10)
  if i==34:s+=shaft(-157,-105,23,119)+shaft(139,-105,23,119)+stone(-121,-65,242,25)+cracks(-11,-54,.45)
  if i==12:s+=p('M-66 -137H114L69 -73H-21Z','@black',I,2)+fl(-30,-74,111,14)
 if i==13:
  s=base()+truss(-221,79,456,19)+rep(lambda z:g(p('M0 -105Q88 -58 27 100L18 77Q46 -58 -12 -90Z','@stone',I,2),-205+109*z,0,1,7),5)
  qx=[-220,-76,95,315][t]
  s+=g(box(-256,-130,520,213,SK,N),0,0,1,0,.82)+g(el(0,0,127,104,G,N),qx,-4,1,0,.36)+g(el(0,0,56,41,L,N),qx,30,1,0,.39)+g(p('M-41 18Q-5 -3 7 -21Q32 -71 11 -78Q39 -57 29 -21L48 -43L44 -2L10 21Z',L,P,1),qx,32)
  if t<3:s+=p('M195 73Q223 56 238 79L185 83Z',P,I,2)
 if i==14:
  s=base(51,-251,87)+base(51,164,87)+p('M-250 -127H249V-73Q12 -115 -232 -69Z','@stone',I,2)+fl(-166,52,30,16)+fl(136,52,30,16)+dim(-164,103,164,103,'7.00 H')
  s+=g(bars(-135,51,270,14,14)+fl(-135,49,270,9),0,0,1,0,.9 if t in (1,2) else .1)
  if t in (1,2):s+=g(ci(0,43,140,N,G,1),0,0,1,0,.44)+p('M-13 34L0 15L14 32L0 47Z','@crystal',P,1.3)
  s+=rep(lambda z:ci(-120+(z*107)%239,(-61+z*91%103) if t in (1,2) else (-51+z*92%178),1.2,P,N),24)
 if i in (16,35):
  s=base()+pier(-218,-124,92,217,6)+pier(107,-124,104,218,6)+fl(-223,-140,437,26)
  s+=g(wall(-97,-91,184,161,4 if i==16 else 6,5)+cracks(-19,-23,1.4),85*f,17*f,f'{q(1-.88*f)} 1')
  s+=rep(lambda j:g(stone(0,0,20+4*j,11),-113+j*38,81-j%2*12,1,(j%3-1)*18),6 if t else 2)
  if i==16:s+=fl(-99,53,203,27,'@leather',4)+rep(lambda i:ln(-106+i*42,-112,-106+i*42,-87,G,1),4)
  if i==35:s+=rep(lambda i:screw(-175,-106+i*29,7),7)
 if i==17:
  s=base()+ladder(-36,-121,230,56)+fl(-184,-127,280,21)+g(box(0,0,234,191,'@leather',K,3)+rep(lambda z:g(rep(lambda m:box(m*14+9,0,12,40-m%3*4,[D,I,G,A][(m+z)%4],K,1),15)+fl(1,41,231,11,'@leather',4),0,z*57+11),3),-144,-104,f'{q(1-.87*f)} 1')+p('M-134 115Q10 146 116 95',N,B,3)+pier(174,-131,58,227)
 return s
def machine(i,t):
 f=[0,.48,1,1][t];j=int(t>=2);s=''
 if i in (18,19):
  e=96 if i==18 else 73
  angle=(89 if i==18 else 40)*(1-f);l=205 if i==18 else 208
  s=base(e,-247,127)+pier(-224,e+26,78,46,2)+pier(104,e+12,132,52,2)+shaft(91,-119,45,222)+fl(80,-122,66,13)+wheel(113,-105,19,7,72*f)
  u=130-l*cos(radians(angle));v=e-l*sin(radians(angle))
  leaf=truss(-l,0,l,26,7)+rep(lambda z:ln(-l+z*l/7,0,-l+z*l/7,-15,I,3),8)+ln(-l,-15,0,-15,G,2)
  s+=ln(107,-122,u,v,P,2)+ln(110,-111,u,v,B,1.1)+g(leaf,108,e,1,angle)+base(e,108,142)+wheel(108,e,20,6,85*f)
  if i==18:
   s+=pier(170,-55,77,142,5)+fl(124,-58,116,12)+ln(114,-106,201,-54,P,1.5)
   s+=p('M-189 96L-146 82L-118 96Z','@stone',G,1)+wheel(188,15,34,8,f*60)+chain(201,-54,3,.83)+weight(201,26+f*34,.55)
  else:s+=g(truss(0,0,121,23,4)+weight(109,24,.63),108,e,1,angle)+chain(166,-107,4 if j else 7,1.1,0,R)+chain(220,-107,4 if t else 7,1.1,0,R)+truss(116,-96,131,38,3)+p('M-210 73L-143 36L-100 70Z','@stone',G,1.4)
  s+=dim(-112,142,105,142,'12.00 H' if i==18 else '10 + 1 H')
 if i in (20,21,28):
  a=5 if i==21 else 0
  s=base()+pier(-237,-123,63,219)+pier(189,-123,43,221)+fl(-246,-137,490,18)+mirrorplate(-119,67,.91)+bell(-119,-89,.48 if i!=20 else .75,-17 if t==1 else 0)+bars(-68,-109,18,153,3)+iron(-32,-94,39,130)
  if i==20:
   s+=p('M-110 -108H28L60 -66M102 -121V-22L174 49',N,I,6)+wheel(100,-24,61,9,126*f)+chain(156,-2,4,1)+g(p('M-37 -63Q-103 0 -40 63L-22 48Q-72 0 -22 -47Z','@fe',K,2),100-18*f,-24,1,15*f)+g(p('M37 -63Q103 0 40 63L22 48Q72 0 22 -47Z','@fe',K,2),100+16*f,-24,1,-14*f)+screw(100,-24,9)
  if i==21:s+=fl(42,79,128,20)+iron(45,-57,123,137)+g(fl(43,9,97,16,'@brass',4),f*24,-15*f)+ln(-110,-78,63,-72,B,2)
  if i==28:s+=stairs(32,69,5,32,-27)+paper(-228,-16,49,71,P,-7)
  s+=p('M170 67H-119V-56',N,U if t in (1,2) else I,3 if t in (1,2) else 1)+ci(-119,67,4,P,K,1)
  if t in (1,2):s+=p('M-128 -26L-117 -42L-108 -24L-118 -14Z','@crystal',P,1)
  s=mirror(s)
 if i==22:
  s=base()+wall(-234,-122,165,127,3,4)+pier(142,-128,82,217)+hallw(4,-130,147,205)+g(iron(0,-126,114,133)+emblem(61,-40,1.5),16,0,f'{q(1-.87*f)} 1')
  s+=g(stairs(-182,80,5,46,-23),0,0,1,0,.12 if t in (0,3) else .98)+p('M-197 80h31 M-21 2h33 M16 -8H55',N,P,4)
  if t in (1,2):s+=p('M-92 6L-73 -17L-59 7L-76 22Z','@crystal',P,1)
  if j:s+=paper(44,-77,57,77,P,6)
 if i==23:
  s=fl(-176,-130,351,16)+hallw(-221,-130,442,259)+pier(-246,-107,57,221)+pier(188,-107,57,221)
  for z in range(3):
   s+=chain(-132+z*130,-117,2+z,.66,(-6,5,3)[z],D)+shaft(-96+z*83,52,26,70)+fl(-117+z*83,71,68,44,'@cu',4)+ln(-95+z*83,-108,-95+z*83,42,I,2)
  s+=base(76,-248,116)+base(76,132,116)
  level=63-f*141
  s+=g(el(0,19,132,24,'@rod',K,2)+box(-132,2,264,20,'@iron',K,2)+el(0,2,132,24,'@stone',SK,2)+el(0,0,107,18,N,B,2)+rep(lambda z:screw(-112+28*z,24-8*(abs(z-4)/4)**2,3),9),0,level)
  s+=dim(-132,level-25,132,level-25,'Ø 4.50 H')+wheel(179,57,18,8,31*f)
 if i==24:
  s=base()+shaft(-196,-98,129,191)+wheel(-130,-9,49,8,t*10)+dial(-130,-98,.78,.62)+fl(-63,29,128,30,'@cu',4)+shaft(30,-79,131,173)+fl(18,-74,163,31,'@fe',7)
  s+=g(p('M-24 -44H24L38 42H-38Z','@black',K,2)+p('M-18 -37H18L30 32H-30Z',N,G,1)+p('M-13 -10H13L6 25H-6Z',SK,I,1.5)+ln(0,-4,0,16,R,3)+ci(0,34,2,K,A,1),-20+f*117,4,1.14)
  if t==1:s+=ln(39,46,39,100,P,2)
 if i==25:
  s=base(-104,96,154)+base(107,-258,142)+g(truss(-159,0,318,34,11)+ln(-155,-14,152,-14,B,2),0,0,1,-45)+wheel(146,-80,27,7,f*60)+wheel(-151,113,17,8,f*70)+lever(190,-107,37,40*f)
  s+=g(p('M-49 38L46 -56H-49Z','@fe',K,2)+fl(-63,-62,127,14)+bars(-54,-86,107,28,5)+wheel(-27,14,12,5,t*47)+wheel(24,-37,12,5,t*47)+lamp(-34,-15,.44),42-120*f,-42+120*f)
  s+=tx(-233,-70,'45°',25,P,fe)+p('M-232 1H-161V-69Z',N,G,1.3)
 if i==26:
  s=base(5,-251,107)+base(78,141,108)+rep(lambda j:g(p('M0 0L38 56V0Z','@fe',K,2),-221+j*24,27),3)+p('M141 74Q165 40 221 50L250 79Z','@stone',K,2)+ln(-192,6,-192,-80,I,4)+p('M-190 -77L-105 -64L-190 -49Z',D,B,1)
  s+=rep(lambda j:g(p('M0 120Q-26 50 2 20T-4 -64',N,G,1.1),-77+j*27,0),6)+p('M-154 -4Q-53 -119 27 -75T154 73',N,B,2)+dim(-144,125,141,125,'21 H')
 if i==27:
  s=wall(-226,-105,94,203,2,4)+g(p('M-141 -91L-41 -102L-3 -119L17 -76L66 -57L125 -31L105 -8L37 -9L62 21L91 22L69 39L15 35Q-55 8 -72 91L-117 27L-153 21Z','@stone',K,2)+p('M-134 -85L-24 -45L-82 -27L-114 21M16 -56L52 -38L22 -33Z M-105 41L-72 4L-39 8',N,I,4)+p('M-154 16L-45 -25L57 4L124 0',N,G,5)+emblem(-86,-46,.9,I),0,0)
  s+=rep(lambda j:g(p('M70 26Q89 61 69 102L85 87L92 114L111 88L110 59L87 32Z',R,K,1)+ln(78,33,90,104,B,1.5),j*6,0,1,4*t),2)+rep(lambda z:ln(126+z*15,11+z*15,134+z*16,62+z*22,G,2),3)
 if i in (29,30,31,32):s+=ear(i,t)
 if i==33:
  s=pier(-209,-125,102,243,7)+rep(lambda j:screw(-136,-105+33*j,8),7)+shaft(-110,-121,16,239)+base(115)+box(83,-64,126,180,'@rod',K,2)+p('M83 -63L50 -131H199L209 -62Z','@iron',K,2)+p('M89 114V-63L60 -131',N,P,3)+dim(-94,74,80,74,'2.0 – 4.2 H')
  s+=rep(lambda j:ln(-96,-69+j*26,-117,-55+j*26,P if t else I,1.7),3)
 if i==37:
  s=base()+p('M-224 22H-3L-21 85H-210Z','@stone',K,2)+el(-113,22,111,21,'@stone',K,2)+el(-113,22,93,14,G,K,2)+shaft(29,-37,35,132)+weight(46,-46,.86)+ci(80,-14,12,N,I,6)+p('M75 -18Q90 -8 84 38L96 28',N,R,5)+rep(lambda i:ln(123+i*48,20,145+i*48,100,I,4),2)
  if t:s+=rep(lambda i:g(p('M0 0L-12 -21L1 -11L4 -30L8 -12L19 -20L9 8Z','@h',K,1),114+i*20,68-i%2*29),4)
 if i in (38,53):
  s=base()+hallw(-159,-134,278,232)+g(box(0,-100,216,191,'@leather',SK,2)+rep(lambda q:ln(10+28*q,-91,10+28*q,89,K,2),8)+fl(-5,-78,227,18)+fl(-5,60,227,18)+fl(97,3,141,18,'@fe',4)+lever(124,13,40,90-76*f),-130,0,f'{q(.14+.86*(f if i==53 else 1-f))} 1')
  if i==53:
   s+=water(97,29)+g(p('M-24 39L-8 -8L-22 -17L-8 -29H8L22 -17L8 -8L24 39Z','@cu',K,2)+ci(0,-44,16,'@brass',K,2),168,30+f*78,.68,88*f)+g(ci(0,0,12,N,B,3)+rep(lambda j:g(p('M0 0V36H8',N,I,4),0,10,1,12+j*26),4),-160,85)
 if i==39:
  s=pier(-210,-126,108,244,5)+fl(-193,-112,270,24)+iron(-49,-106,126,57)+g(wheel(0,0,30,7,t*45),18,-77)+lever(90,-55,56,37+f*74)+ladder(16,-48,25+157*f,54)
  if not j:s+=rep(lambda z:fl(-10,-33+7*z,53,6),3)
  s+=base(117)
 if i in (40,42):s=appliance(i,t)
 if i==41:
  s=base(-26,-243,108)+base(-26,76,174)+ladder(-108,-25,139)+base(115)+fl(-213,-39+8*f,72,13,'@brass')+bars(133,-138+65*f,52,110-66*f,4)+p('M-139 -31Q-55 -192 76 -34',N,B,1.6)+dim(-134,26,76,26,'4.5 H')
 if i==43:
  s=shaft(6,-94,206,186)+el(109,-97,105,21,'@iron',K,2)+fl(0,-52,225,21)+base(91)+iron(41,3,136,83)+g(box(55,11,108,60,'@warm' if j else SK,K),0,0)+bars(51,9,113,68)+dial(110,-68,.75,[0,.16,.81,.71][t])
  s+=base(-104,-234,113)+ladder(-201,-82,172,28)+shaft(-104,47+17*f,42,48-17*f)+fl(-121,40+17*f,76,18,'@black')+p('M-137 -94H-82V34',N,B,1.6)+dim(-153,-83,-153,48,'4.50 H')+fl(-135,80+4*f,66,11,'@brass')+fl(64,80+4*f,66,11,'@brass')+dim(-103,147,97,147,'5.50 H')
 if i in (44,45):
  n=3 if i==44 else 8
  for z in range(n):
   x=(z%(3 if n==3 else 4)-(1 if n==3 else 1.5))*(146 if n==3 else 107);y=0 if n==3 else -63+124*(z//4)
   s+=g(shaft(-28,-6,56,88)+dial(0,-48,1.25,max(0,min(.81,.47*t-.21*z)) if n==3 else (0 if z<6 else (.9-.19*t if z==6 else .83)))+wheel(0,35,28,8,f*26)+(fl(-26,33,52,12,'@black',3) if i==45 and z<6 else ''),x,y,1 if n==3 else .59)
  s=g(rep(lambda z:shaft(-167+z*107,-128,14,235,'@cu'),4),0,0,1,0,.65)+s+fl(-239,98 if n==3 else 120,478,20,'@cu',12)
 if i==46:
  s=shaft(-103,-122,206,235)+fl(-194,-103,388,36)+fl(-175,73,350,35)+g(wheel(0,0,73,10,t*22,'@brass')+rep(lambda j:g(box(-6,-89,12,16,'@fe',SK,1),0,0,1,j*15),24),0,0)
  if t==2:s+=p('M-80 -100L-14 -6L35 -21L103 69L-20 8L-37 16Z',K,I,2)+cracks(0,0,1.5)
  else:s+=g(p('M-20 0L26 -11L41 9L-18 11Z','@iron',P,1),86 if t==3 else 211,19 if t==3 else 83,.91,-19)
  s+=dim(-91,138,91,138,'Ø 1.80 H')
 if i==64:
  s=base()+fl(-184,64,365,30,'@black',8)+iron(-187,-64,370,132)+shaft(-178,-42,351,78)+wheel(-136,0,76,10,13*t)+wheel(141,0,69,10,33*t)+rep(lambda i:ln(-73+i*12,-48,-62+i*12,36,G,3),12)+ln(-58,-43,178,-127,P,2)+chain(206,-116,4,.9)+weight(205,-3+42*f,.88)+lever(-167,49,115,71*f)
 return s
def shoe():
 return p('M-29 -38H5L12 -8Q19 0 31 1L35 14L-29 17Z','@leather',K,2)+fl(-32,11,69,9,'@black',2)+rep(lambda k:ln(-10,-24+7*k,9,-26+7*k,B,1.2),4)+screw(-17,-30,4)
def bowl(x,y,k=1):
 return g(p('M-55 0Q-49 33 -20 39H20Q47 33 55 0Z','@fur',K,2)+el(0,0,55,12,P,I,1.3)+el(0,1,45,9,'#928576',I,1)+p('M-50 6L-39 17L-33 8',K,K,1)+p('M-42 24Q0 39 41 24',N,I,1.7),x,y,k)
def brazier(x,y,k=1):
 return g(rep(lambda j:g(shaft(-7,-5,14,50),-56+j*56,34,.77,13-j*13),3)+p('M-83 0L-62 43H62L83 0Z','@black',SK,2)+el(0,0,83,18,K,I,2)+rep(lambda j:el(-64+18*j,1-j%2*8,12,7,R if j%3==0 else D,K,2),8)+rep(lambda j:ln(-55+22*j,21,-55+22*j,34,'@warm',4),6)+fl(-86,6,172,9,'@black',6),x,y,k)
def work(i,t):
 f=[0,.49,1,1][t];j=int(t>=2);s=''
 if i in (47,55):
  s=bench()+fl(-192,5,109,25,'@leather',4)+shaft(-176,-46,77,55)+fl(-210,-68,141,25)+wheel(-138,-31,18,6,t*21)+fl(-43,14,83,15,'@leather',4)+g(fl(-30,0,66,23)+shaft(-7,21,14,86,'@leather'),-12,-90,1,0)
  if i==47:s+=p('M175 -98V-120H214V30',N,I,6)+fl(195,18,39,12)+fl(-203,-82,141+j*33,13,'@black',5)+lamp(175,-61)+bowl(146,8,.58)+p('M-90 -82L-55 -76L-74 -87Z','@crystal',P,1)+rep(lambda z:box(-111+z*43,-90,7,24,'@black',K,1),j+1)
  else:s+=fl(70,9,128,19,'@leather',5)+g(p('M-82 -52Q0 -19 77 -56L60 0L-52 12Z','@black',K,2)+rep(lambda z:g(p('M-62 -12Q0 16 65 -19',N,B,8)+screw(0,0,5),0,z*13-29),2),119,-5,1,8)+rep(lambda z:screw(-8+17*z,19,5),5)
 if i==48:
  s=base()+fl(-228,-58,186,18,'@leather',4)+shaft(-196,-37,20,127,'@leather')+shaft(-72,-38,20,131,'@leather')+brazier(102,18)
  for n in range(3):s+=bowl(-99+n*2,68-13*n,.66)
  s+=p('M-128 89L-177 76',N,A,3)+el(-177,76,8,4,A,K,1)
  if t:s+=g(shoe(),-167,71,1.05,-6)
  if j:s+=paper(-215,-112,93,45,P,4)
 if i==49:
  s=base()+pier(-239,-112,31,202,6)+pier(208,-112,31,202,6)+fl(-231,-77,467,28,'@leather',9)+rep(lambda z:g(p('M0 0V23Q-3 43 13 34L16 27',N,B,3),-184+55*z,-51),7)+paper(-220,-48,49,78,A,-7)+g(shaft(-25,-112,31,90,'@leather')+shoe(),39,76,1.21)
  if t<3:s+=bladecr(-42+42*f,-98+178*f,.78,56 if t==1 else -4)
  s+=p('M-91 -81L-98 -125L-71 -108L-47 -126L-50 -81Z','@black',I,2)+el(-74,-96,5,2,G,K,1)+el(-57,-96,4,2,G,K,1)
  if j:s+=el(55-36*f,-17,14,5,D,K,1)
 if i==50:
  s=base()+pier(-226,-123,303,219,7)+iron(-227,-111,255,175)+rep(lambda z:ln(-212,-83+17*z,12,-83+17*z,I,1),8)+rep(lambda z:ln(-177+45*z,-95,-177+45*z,42,I,1),4)+rep(lambda z:g(p('M0 7L4 -4 M5 7L9 -4 M10 7L15 -4 M-3 0H16',N,P,1),-204+(z%5)*45,-89+(z//5)*17),27)
  s+=rep(lambda n:g(p('M0 43L-17 65L-11 94H13L20 58L6 41Z','@iron',SK,2)+ln(0,40,0,-115,D,7),85+n*47,1,1,9+n*4),1 if j else 3)+shaft(150,-85,24,178)+dial(163,-81,.96,.07 if j else .78)
 if i==51:
  s=base(41,-251,103)+base(41,148,102)+pier(-238,-112,39,155)+pier(201,-112,38,155)+truss(-230,-120,464,20)+wheel(-53,-91,22,6,t*28)+wheel(110,-91,22,6,t*47)+ln(-53,-113,111,-113,B,2)+ln(-75,-92,-75,-20-50*f,P,2)+ln(132,-92,132,-21+35*f,P,2)+basket(-75,36-50*f,1.1)+g(bowl(0,0,.72)+emblem(0,14,.26,D),131,-21+35*f)+water(66+30*f,35)
 if i==52:
  s=base()+pier(-229,-102,31,198)+pier(197,-102,32,198)+truss(-230,-124,465,26)+rep(lambda v:shaft(-188+v*358,-7,17,107),2)+fl(-196,40,391,15)+box(-172,19,334,25,'@fur',K,2,9)+el(-112,12,49,13,'@fur',K,1)+p('M-145 23Q-77 -34 24 13L149 9L155 80L116 67L62 78L-16 63L-51 75L-137 62Z','@fur',I,2)+rep(lambda z:p(f'M{-110+38*z} 14l-12 49',N,I,1.1),7)
  for x in (-90,-45,23):
   s+=wheel(x,-83,12,6,t*30)+p(f'M{x+10} -82q{60*f} 60 0 111',N,W,1.7)
  s+=rep(lambda z:ln(-192+7*z,-78,-202+7*z,-49,P,1.9),5)
 if i==54:
  s=wall(-222,-123,439,212,6,6)+base()+fl(-219,-32,430,15,'@leather',7)+paper(-193,-91,96,134,P,-4)+rep(lambda z:g(shoe(),-66+52*z,-3,.77,7+z*3),5-int(t==3))+rep(lambda z:g(shoe(),-79+54*z,60,.76,-10+z*3),5)
 if i==56:
  s=bench()+shaft(-163,-79,21,104,'@cu')+p('M-153 13V-84L-34 -114L57 -69',N,B,9)+screw(-153,-83,9)+screw(-34,-114,9)+screw(57,-69,9)+g(fl(-83,-11,162,18,'@brass',4)+fl(-66,0,13,28)+fl(42,0,13,28),58,-74-28*f,1,-16-9*f)+paper(-68,-2,136,31,P,-4)
  if t<2:s+=g(p('M-94 0L-81 -16L96 -9L102 0L85 13H-74Z','@crystal',I,2)+rep(lambda z:ln(-64+21*z,-9,-47+21*z,11,P,1.5),7)+p('M-92 1L-151 39L-5 85Z',U,N),64,-59,1,-16,.89)
  else:s+=mirrorplate(147,-28,.52)
 if i in (57,58):
  s=bench()+paper(-192,-117,127,133,'#B6AD92',4)+paper(-36,-109,141,144,P,-2)
  if i==57:s+=fl(-190,-22,192,15,'@leather',5)+box(-24,-49,101,11,'@h',N)+rep(lambda z:ln(-9+z*9,-55,-1+z*9,-37,G,1.6),8)+g(box(-19,-28,38,51,'@iron',K,2,6)+box(-11,-49,22,22,'@rod',K,2,3)+el(0,-3,15,5,G,I,1),158,4)
  else:s+=rep(lambda z:g(chain(0,0,3,.67)+screw(0,1,5)+weight(0,64,.37),-164+31*z,-86),3)+emblem(37,-45,1.34,R)+ci(67,1,9,R,K,1)
  s+=p('M209 -61V-103H235V27',N,I,4)+lamp(209,-32,.79)+g(p('M-57 0H49L66 4L49 8H-57Z','@leather',K,1.2),95,14,1,-18 if t<2 else 3)
 if i in (59,60):
  s=base()+g(p('M-162 48Q-133 -29 -93 -41Q-9 -73 69 -30Q140 -15 168 39L111 83H-138Z','@black',SK,2),-49,6)
  s+=rep(lambda z:g(p('M36 -31Q24 28 -44 81L-21 39L-33 50Q-25 10 -18 -29Z','@iron',G,1.5)+ln(-25,51,17,-17,I,1.4),-148+27*z,5,.87,-5*z),10)
  if i==59:s+=g(p('M-139 -87Q-69 -31 0 -71L-3 -11L-66 0L-125 -22Z',R,SK,2)+p('M-124 -73Q-77 -37 -9 -65',N,B,3)+fl(-84,-16,19,83,'@leather',2)+fl(-91,9,33,19,'@brass',2),0,0)+g(p('M0 0Q14 38 82 43L46 58L17 43L41 76L-10 48Z','@rod',I,2),92,18)+(bladecr(133+44*f,69,.25,19) if t<3 else '')
  else:s+=g(p('M-16 -118L-1 -67L-14 -69L0 7L20 -76L10 -61L12 -111Z','@black',U,2)+ln(7,-83,0,0,U,1.3),-43+f*126,15+53*f,1,39+39*f)+rep(lambda z:ln(-157+31*z,32,-199+29*z,-73-29*f,G,1.4),5)
 if i in (61,62):
  s=base(66,-229,232)+g(truss(-192,0,360,26,7)+p('M-186 -5L-82 -91L-34 -20L14 -84L107 -9L182 -64L101 5Z','@h',I,3)+p('M-110 2L-81 -90L13 -79L45 -3Z','@leather',K,2)+bars(-92,-64,113,59,4),20,1,1,16 if i==61 else -8)
  if i==61:s+=g(p('M-24 -36L-10 -46H10L24 -36L18 -16L5 -13L11 -41L0 -30L-12 -42L-16 -14Z','@fur',I,2)+rep(lambda z:p(f'M-32 {z*10-13}Q0 {z*10+2} 31 {z*10-17}',N,P,4),5),-86,16,1,-12)+g(p('M-13 -21H13L19 21H-19Z','@black',I,1)+cracks(0,0,.36),-11,58,.67)
  else:s+=chain(161,-136,6,.83)+chain(58,-131,3,.74)+g(p('M-109 0Q-67 -58 0 -39Q81 -65 112 0Z','@brass',SK,2)+fl(-97,0,192,13,'@brass',7),87,33,1,15+t*3)
 if i==63:
  s=base()+truss(-231,-130,461,29)
  for z in range(4):
   x=-168+112*z
   s+=shaft(x-23,-93,46,184)+weight(x,-78,.87)+iron(x-37,14,74,78)+emblem(x,61,.77)
   if z>=int(4*f):s+=g(p('M-42 0L-22 -105L-12 -75L14 -135L24 -82L43 -105L35 0Z','@crystal',U,1.7),x,16,1,0,.65)
   else:s+=g(cracks(0,0,.68)+p('M-27 -33L10 -11L19 14L-26 17Z','@h',R,1.6),x,18)
 return s
def picture(n,t):
 if n in [47,48,49,50,51,52,54,55,56,57,58,59,60,61,62,63]:s=work(n,t)
 elif n<18 or n in (34,35,36):s=arch(n,t)
 else:s=machine(n,t)
 assert len(s)>175,n
 return s
def plate(row):
 n=int(row['id'][1:]);r=[rooms[id]['id'] for id in row['rooms'].split()]
 key=row['id'];term=row['family'];name=row['name'];mapid=row['map']
 head='    /    '.join([mapid,term,row['measure']])
 b=frame(name,key+'   ·   '+row['doc'],head,'   ·   '.join(r[:7])+('    +' +str(len(r)-7) if len(r)>7 else '')+'     /     '+row['requires'],'THE BELL-PIT    /    MECHANICAL REGISTER',kicker='FIELD STUDIES   ·   '+key)
 b+=bigpanel(48,171,1050,581)
 b+=tx(78,216,'01    /    构造与接触面',20,B)+tx(1064,216,r[0]+'    '+rooms[row['rooms'].split()[0]]['name'],18,G,fb,'end')
 b+=g(picture(n,0),572,477,1.6,name=key+'-assembly')
 # Position and use. Three visual snapshots have their own SVG groups for editability.
 for ix,(lab,k) in enumerate([('原用途','use'),('为何在此','place'),('承托关系','support'),('远观','far'),('近看','detail')]):
  y=191+ix*109
  b+=sub(1140,y+19,lab,18,B)+para(1271,y+20,row[k],23,18.3,29,P)+ln(1141,y+84,1750,y+84,I,1)
 for ix,(lab,k) in enumerate([('未解','blocked'),('触发','action'),('完成','after'),('回访','return')]):
  x=48+ix*430
  b+=box(x,778,413,251,'@air',I,1)+tx(x+17,807,f'{ix+2:02}    '+lab,17,B)+g(picture(n,ix),x+208,875,.47,name=f'{key}-state-{ix}')+para(x+18,975,row[k],22,16.5,22,P)
 return svg(b)
def build():
 items=[];data=[]
 for row in cards:
  k=row['id'];path=f'Plates/{k}.svg';(BASE/path).write_text(plate(row),encoding='utf-8')
  rs=' · '.join(rooms[id]['id'] for id in row['rooms'].split())
  roomtext='、'.join(rooms[id]['id']+' '+rooms[id]['name'] for id in row['rooms'].split())
  items.append((k,row['name'],'   /   '.join([row['map'],row['family'],rs]),path,[('归位',roomtext),('先决',row['requires']),('尺度',row['measure'])]+[(a,row[q]) for a,q in zip(('原用途','选址','支撑','远观','近看','未解','触发','完成','回访','实现','状态'),('use','place','support','far','detail','blocked','action','after','return','rig','state'))]))
  data.append(dict(row,rooms=rs,refs='Locked_Master C-01 / '+row['doc'],path=path))
 writecsv(BASE/'interactions.csv',data)
 make_index(BASE/'index.html','圣钟城　城市机械与日用器物',items,'interactions.csv')
 print(len(items),'plates')
if __name__=='__main__':build()
