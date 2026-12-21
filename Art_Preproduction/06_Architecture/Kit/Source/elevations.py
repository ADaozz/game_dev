"""29 individually composed front elevations. Axes align to the rooms of Survey/data/blocks."""
from forms import *
import forms
def init(z):
 global dark,base,skin,lip,ore,stain
 dark,base,skin,lip,ore,stain=PAL[z]
 return make_defs(z)
def stairs(x,y,n,w=28,h=15,rev=False):
 s=rep(lambda j:stones(j*w,j*h,w+2,abs(h)+9,0)+ln(j*w,j*h,j*w+w+1,j*h,lip,1),n)+p(f'M0 21L{n*w} {n*h+20}v27L0 52Z','@plate',K,2)+rep(lambda j:stud(j*w+7,j*h+31,2.5),n)
 return mirror(s,x,y) if rev else g(s,x,y)
def spine(x,y,w,h,lean):
 s=poly([(x-w/2,y+h),(x-w*.36,y+h*.57),(x+lean*w*.29,y),(x+w*.40,y+h*.38),(x+w*.54,y+h)],'@masonry',SK,2)+poly([(x-w/2+3,y+h-4),(x-w*.33,y+h*.57),(x+lean*w*.29,y+8),(x+w*.10,y+h*.45),(x+w*.03,y+h)],'@bond4',I,1.3)
 s+=poly([(x-4,y+h),(x+w*.12,y+h*.32),(x+w*.26,y+h*.57),(x+w*.3,y+h)],'@tone0',I,1)+mold(x-w*.55,y+h*.80,w*1.1,14,'@plate',6)+markplate(x-13,y+h*.76,w*.009,skin)
 for j in [-1,0,1]:s+=ln(x+j*w*.14,y+h*.42,x-4+j*w*.17,y+h*.68,mix(base,dark,.68),3.5)
 return s
def basin(x,y,k=1):
 s=p('M-56 -88H56L55 -27Q51 1 24 31L13 44L9 64H-9L-13 44L-24 31Q-51 1 -55 -27Z','@tin',SK,2.5)
 for j in range(9):
  s+=p(f'M{-48+12*j} -82V-27Q{-43+10.75*j} 2 {-22+5.5*j} 30L{-6+1.5*j} 52',N,mix(base,dark,.48),1.25)
 for j,(u,v) in enumerate([(-84,118),(-62,114),(-26,116),(-15,111),(13,84),(30,55),(49,31)]):
  s+=mold(-v*.5,u,v,5,'@plate',max(3,int(v/16)))
 s+=rail(-61,-22,122,10,11)+mold(-67,-23,134,5,'@plate',9)+wear(-46,-64,93,44,23,stain)
 s+=wheel(0,62,9,8,True)+mold(-16,52,32,5,'@tin',3)
 return g(s,x,y,k)
def hangingrobe(x,y,k=1,shade='@fur'):
 return g(p('M-13 0L-23 7L-18 29L-14 26L-12 42L-2 39L7 45L13 35L12 19L22 28L28 9L12 0Q2 12 -13 0Z',shade,SK,1)+p('M-17 9L-10 17L-9 35M-3 7V33M8 5L12 31',N,I,.83),x,y,k)
def linewash(x,y,w,rise):
 s=cord(x,y,x+w,y+rise,22,D,1.5)
 for n in range(5):
  t=.2+.15*n
  s+=hangingrobe(x+w*t,y+rise*t+88*(1-t)*t,.62+n%3*.16,['@fur','@stone','@masonry','@stone','@fur'][n])
 return s
def seat(i):
 a=b=c=d=''
 if i=='1A':
  a=rough(41,316,237,167,7)+rough(897,306,262,177,7)+pierfar(82,124,130,292)+pierfar(944,177,158,257)
  a+=hollow(204,159,166,238,17,'@glass')+flag(252,189,.75)+spine(1025,88,65,244,1)
  b=truss(140,390,294,79,4)+truss(768,390,292,79,4)+bracket(169,397,196,100)+bracket(1002,396,183,98,True)
  b+=piers(159,269,82,228,0,3)+piers(1027,265,98,234,1,3)+post(453,283,19,224)+post(749,283,19,224)
  b+=rep(lambda j:beam(130+j*871,308,320+j*571,379,13,'@plate',4),2)
  c=floor(94,367,377)+floor(731,367,387)+rail(319,367,126,31,4,True)+rail(768,367,209,33,6,True)+mold(437,352,42,34,'@tin',3)+mold(721,352,42,34,'@tin',3)
  d=g(truss(-73,0,149,25,4,False)+p('M-74 -8L-1 -58L70 -11L-16 3Z','@tone0',H,2)+hollow(-11,-54,38,42,4,'@bark')+p('M-57 -11L-19 -69L-9 -14M63 12L49 -58L76 -71',N,D,6),287,328,.94,19)
  d+=post(981,88,22,201)+beam(886,80,1084,80,15)+beam(906,84,981,154,13)+chain(904,84,133,.92,-5)+chain(1068,81,115,.9,-13)+beam(1094,209,1155,284,9)+beam(1123,282,1161,326,8)+wirecut(1149,329,24)+figure(418,367,57.7)+dim(469,439,731,439,'4.50 H',G,14)
  return [a,b,c,d]
 if i=='1B':
  a=rough(91,433,300,61,7)+rough(824,425,267,69,6)+spine(445,28,93,434,-1)+spine(739.5,121,92,341,1)
  a+=piers(351,294,80,169,0,3)+piers(851,254,80,210,0,3)+hollow(815,268,72,133,11,'@glass')+flag(351,312,.66)
  b=truss(352,216,496,31,8,False)+post(355,221,15,101)+post(847,216,16,92)
  b+=beam(354,250,445,330,13)+beam(852,250,740,331,13)
  b+=cord(425,71,766,161,52,I,2.6)+cord(425,76,766,166,53,B,1.5)
  b+=truss(225,492,740,30,9,False)
  c=floor(186,462,775,19)+rail(226,462,82,12,4)+rail(892,462,67,12,4)+stairs(183,462,3,20,10,True)+stairs(956,462,3,20,10)
  # Three paired suspension ears and four outgoing utility lines. The return well is south of this cut.
  d=basin(600,349,1.12)
  for x in (549,600,651):
   for dx in [-3,3]:d+=chain(x+dx,217,40,.37)
   d+=studplate(x,247,.3)
  for x in [-22,-8,8,22]:d+=conduit([(600+x,410),(600+x,429),(600+1.5*x,445),(600+1.5*x,461)],8,'@tin',1)
  d+=wheel(600,447,13.95,8,True)+figure(520,462,15.5)+chain(470,248,111,.73)+chain(722,247,86,.73)
  d+=dim(352,181,848,181,'32.00 H',G,14)+dim(289,462,289,28,'28.00 H',G,14)
  return [a,b,c,d]
 if i=='2A':
  # At 38 units per H the finished floor is y423. The crown is 8.6H above it.
  a=churchfar()
  b=truss(65,451,1070,57,11,False)+rep(lambda j:piers(222+j*753,97,62,328,4,4),2)
  b+=truss(215,57,766,20,8,False)+rep(lambda j:rib(222+j*753,63,175,92),2)+mold(125,57,194,10,'@block',0)+mold(883,57,184,10,'@block',0)
  b+=post(432,425,10,86)+post(769,425,10,86)+beam(432,445,513,506)+beam(769,445,686,506)
  c=floor(46,423,468)+floor(686,423,469)+stoneellipse(600,420,86)+rep(lambda n:flag(388+n*211,180,.79),3)+gate(827,234,104,189,10)
  c+=mold(890,405,34,16,'@tin',2)+rail(101,420,84,14,3)
  d=rep(lambda n:chain([529,607,678][n],62,(423-38*[5.8,4.9,6.2][n])-62,.8),3)+post(486,74,14,73)+hook(486,145,.59)+figure(490,423,38)+brazier(772,404,.49)
  d+=mold(39,386,100,12,'@bark',5)+post(63,397,9,27)+post(113,397,9,27)+hang(133,343,.45)+dim(514,484,686,484,'4.50 H',G,13)
  return [a,b,c,d]
 if i=='2B':
  a=stones(147,84,876,345,4,True,43)+hollow(587,125,325,322,27,'@glass',True)+glass(657,203,63,134,False,3,True)+glass(747,203,63,134,False,3,True)
  b=piers(143,62,85,381,1,4)+piers(520,86,74,339,0,3)+piers(1007,94,85,343,1,3)+rib(520,55,253,113)+mold(300,39,464,24,'@block',0)
  b+=truss(42,452,564,64,6,False)+truss(897,452,245,63,3,False)+stairs(607,420,9,32,12)
  c=post(737,366,84,96)+mold(610,416,291,16,'@plate',8)+floor(47,424,565)+floor(896,424,243)+organ(190,421,279,338)+basinfont(744,327)
  d=vent(331,388,1.08)+lever(610,379,49,-22)+figure(942,424,86,-1)
  d+=pipewall(1046,167,69,278,3)+dim(427,423,427,387,'',G,13)+tx(442,412,'0.42 H',12,lip,fe)+hang(932,206,.81)
  return [a,b,c,d]
 if i=='2C':
  a=piers(198,183,117,213,4,3)+piers(979,212,128,214,4,3)+glass(169,208,59,89,False,3,True)+glass(945,235,62,76,False,3,True)
  a+=p('M116 410L195 343L312 320L392 267L371 456L131 445Z M821 276L943 344L1100 401L1034 451L839 439Z','@bond5',K,2)
  b=piers(329,309,70,195,0,3)+piers(866,305,70,198,0,3)+rib(329,279,185,100)+rib(866,279,185,100)
  b+=beam(244,386,342,480)+beam(974,381,872,470)
  c=p('M239 342Q306 217 480 185L477 200L492 193L489 207L506 214Q354 251 310 355Z M694 214L712 203L705 184L721 196L728 177Q901 210 974 350L889 357Q844 247 694 214Z','@bond0',SK,3)
  for x in (0,1200):
   half=polyline([(238,343),(288,277),(354,233),(414,207),(480,185)],lip,3.4)+p('M291 349Q352 237 483 208M319 363Q405 254 485 216',N,I,5)
   c+=mirror(half,x) if x else half
  c+=mold(102,359,173,9,'@plate',4)+mold(935,352,154,10,'@plate',4)+rail(109,361,130,22,3,True)+rail(952,354,131,22,4,True)
  d=truss(219,115,762,21,7,False)+beam(249,144,207,186,13)+beam(940,146,975,223,13)+chain(529,147,167,.83)+chain(606,136,221,1.04)+chain(681,143,162,.79)+figure(430,204,36)
  d+=p('M159 276L103 294L85 322L125 311L172 317Z','@stone',SK,2)+p('M109 311Q114 339 93 369L111 358L119 367L124 333Z',R,K,1)
  d+=dim(506,248,694,248,'5.20 H',B,14)
  return [a,b,c,d]
 if i=='2D':
  a=stones(181,115,817,325,1,True,61)+hollow(370,125,461,337,35,'@glass')+rep(lambda n:glass(227+n*649,167,71,133,False,3,True),2)
  b=piers(355,76,86,425,4,4)+piers(842,73,88,432,4,4)+mold(296,73,619,23,'@plate',11)+truss(310,111,579,32,6,False)
  b+=truss(164,468,375,42,3,False)+truss(672,468,375,42,3,False)
  c=floor(130,435,415)+floor(668,435,414)+rail(137,435,176,28)+rail(904,435,178,28)
  d=beam(616,138,616,258,16)+beam(437,406,436,423,13)+mold(405,420,54,15)+wheel(618,252,109,12)+chain(518,241,266,.9)+chain(724,244,266,.9)
  d+=p('M553 153Q431 255 554 354L576 327Q483 255 577 180Z M678 154Q796 254 676 358L658 324Q743 253 656 181Z','@rail',SK,2.6)+beam(470,236,438,401)+beam(759,237,799,394)+bell(441,200,.54)+figure(942,435,42)
  d+=g(mold(-37,-6,74,12,'@rail',4)+ln(-25,-6,25,-6,P,3),425,378,1,-45)+p('M424 370V245M376 370H424',N,U,1.1)
  return [a,b,c,d]
 return []
def churchfar():
 a=''
 for j in [0,1]:
  b=stones(48,100,319,320,1,True,15)+organ(55,395,126,221)+hollow(262,210,75,212,11,'@glass')+p('M105 125L173 27H295L315 48L393 31L414 57L494 56L484 73L501 96Q343 117 261 222L235 311L188 214Z','@bond0',SK,2)
  b+=p('M148 222Q251 77 425 52M177 242Q322 70 476 83',N,K,8)+p('M149 219Q251 75 425 49M177 238Q322 67 474 81',N,H,2.4)
  a+=mirror(b,1200) if j else b
 a+=stones(345,156,507,268,1,True,35)+mold(344,151,515,17,'@light',0)
 a+=rep(lambda j:hollow(371+j*83,187,61,230,10,'@glass',True),6)
 return a
def stoneellipse(x,y,r):
 return g(el(0,5,r,10,'@masonry',SK,1.6)+box(-r,-4,r*2,9,'@block',SK,1.3)+el(0,-4,r,10,'@light',SK,1.6)+el(0,-4,r*.74,6,N,'#735F4F',1.2)+el(0,-4,r*.62,4,N,'#735F4F',.8),x,y)
def gate(x,y,w,h,n=8):
 return hollow(x,y,w,h,9,'@glass',True)+rep(lambda j:box(x+w*(j+1)/(n+1),y+w*.29,4,h-w*.3,'@rail',SK,.8),n)+mold(x,y+h*.36,w,9,'@plate',8)+mold(x,y+h*.80,w,9,'@plate',8)+markplate(x+w/2,y+h*.36,.9,lip)
def vent(x,y,k=1):
 return g(p('M-74 30Q-60 -15 -11 -16H11Q57 -14 74 30Z',K,B,4)+mold(-83,28,166,9,'@tin',7)+rep(lambda j:ln(-49+j*14,0,-49+j*14,29,B,4) if j not in [3,4] else '',8)+markplate(0,-4,.38,ore),x,y,k)
def lever(x,y,h,a):
 return g(beam(0,0,0,-h,7,'@plate',3)+stud(0,0,6)+stud(0,-h,8),x,y,1,a)
def pipewall(x,y,w,h,n):
 return rep(lambda j:post(x+w*(j+.5)/n,y,w/n*.78,h,'@tin' if j%2 else '@rail',4),n)
def organ(x,y,w,h):
 b=mold(x,y-h*.60,w,h*.6,'@bark',0)+mold(x,y-h*.22,w,h*.22,'@masonry',0)
 for j in range(6):
  h1=(.57+.39*j/5)*h
  b+=post(x+w/6*(j+.5),y-h1,w/6*.76,h1-h*.24,'@tin',2)+box(x+w/6*(j+.18),y-h1+17,w*.108,h*.026,SK,N)+mold(x+w/6*(j+.1),y-h*.33,w*.14,7,'@plate',0)
 return b+mold(x-4,y-h*.24,w+8,15,'@bark',7)+beam(x,y-h*.57,x+w,y-h,10,'@bark',9)+wear(x,y-h*.18,w,h*.17,9)
def basinfont(x,y):
 return g(p('M-37 26H37L55 95H-55Z','@bond4',K,2)+mold(-72,77,140,17,'@block',0)+p('M-127 0Q-81 63 0 58Q86 63 127 0Z','@block',SK,2)+el(0,0,127,23,'@stone',K,2)+el(0,-1,104,18,stain,I,2)+el(0,-1,98,14,N,G,1)+ln(-34,24,-19,57,SK,2)+markplate(0,45,.62,lip),x,y)
def brazier(x,y,k):
 return g(rep(lambda z:beam(-35+35*z,15,-44+44*z,39,6),3)+p('M-58 0L-40 19H40L58 0Z','@plate',K,1)+el(0,0,58,11,K,I,2)+rep(lambda z:el(-42+14*z,-4,7,4,D if z%2 else R,K,1.2),7),x,y,k)
def wirecut(x,y,k):
 return rep(lambda j:p(f'M{x} {y}l{j*3-9} {k*j*.2}',N,B,.84),6)
def pierfar(x,y,w,h):
 return stones(x,y,w,h,1,True,14)+glass(x+14,y+18,w*.45,h*.38,False,4,True)+mold(x-12,y-9,w+24,22,'@block',0)+markplate(x+w*.5,y+h*.83,1.35,ore)
def timber(x,y,w,h,k=3):
 b=box(x,y,w,h,'@bark',SK,2.3)+shade_box(x,y,w,h,.43,2)
 b+=rep(lambda j:ln(x+(j+1)*w/(k*4),y+3,x+(j+1)*w/(k*4),y+h,dark,1.5),k*4-1)
 b+=rep(lambda j:beam(x+j*w/k,y,x+j*w/k,y+h,9,'@bark',2),k+1)
 b+=mold(x-6,y-6,w+12,14,'@bark',k+1)+mold(x-6,y+h-12,w+12,14,'@bark',k+1)
 return b
def roof(x,y,w,rise,slant=.18):
 return g(p(f'M0 0L{w*slant} {-rise}H{w*(1-slant)}L{w} 0Z','@bond5',K,2)+beam(0,0,w*slant,-rise,7,'@bark',3)+beam(w*(1-slant),-rise,w,0,7,'@bark',3)+mold(-5,-6,w+10,10,'@rail',max(3,int(w/55)))+wear(8,-2,w-18,28,20),x,y)
def roofvent(x,y,k=1):
 return g(stones(-16,-81,32,81,2)+mold(-21,-86,43,8,'@block',0)+mold(-25,-78,51,10,'@block',0)+wear(-14,-65,23,41,6),x,y,k)
def books(x,y,w,h,n=6,rows=5):
 rr=rng(x,y,w);a=box(x,y,w,h,SK,base,4)
 for j in range(rows):
  for l in range(n):
   c=rr.choice(['#544A3D','#613F37','#494847','#40514D','#796A53','#847561']);u=w/n;v=h/rows;r=rr.randint(2,14)
   if rr.randint(0,12)>1:
    a+=g(box(0,0,u*.84,v-r,c,SK,1.2)+ln(2,v-r-8,u*.78,v-r-8,ore,1)+box(1,4,u*.74,4,base,N),x+l*u+1,y+j*v+r,1,rr.randint(-4,2))
  a+=mold(x-5,y+(j+1)*h/rows,w+10,6,'@bark',2)
 return a
def gnawed(x,y,w):
 return g(p(f'M0 0L{w*.25} -4L{w*.3} -22L{w*.42} -11L{w*.46} -25L{w*.57} -13L{w*.69} -20L{w*.73} -11L{w} -4L{w} 0Z',SK,N),x,y)
def awning(x,y,w):
 b=p(f'M0 0H{w}L{w+18} 27H-21Z','@bond5',K,1.8)+mold(-21,25,w+41,7,'@bark',5)
 return g(b+beam(1,5,-17,52,6,'@bark',0)+beam(w,5,w+15,52,6,'@bark',0),x,y)
def stool(x,y,w=34,h=25):
 s=mold(0,-h,w,7,'@bark',2)+beam(6,-h+5,2,0,5,'@bark',0)+beam(w-6,-h+5,w,0,5,'@bark',0)
 return g(s,x,y)
def vacancy(x,y,w,h,rows=3):
 return g(rep(lambda n:g(box(0,0,w,h/rows-6,'@glass',K,1.6)+rep(lambda j:p(f'M{j*w/9+w/18} 0v11q1 7 -5 3',N,ore,1.5),9)+mold(-4,0,w+8,5,'@bark',3),0,n*h/rows),rows),x,y)
def market(i):
 a=b=c=d=''
 if i=='3A':
  a=rough(38,373,1055,121,22)+stones(84,211,331,228,1,True,21)+timber(130,130,332,118,3)+stones(182,52,234,105,2)
  a+=stones(651,209,411,148,0,True,15)+timber(649,78,326,135,3)+stones(1005,145,78,211,2)+roofvent(745,106,.85)+roofvent(956,128,1.03)
  b=bracket(181,312,295,174)+truss(176,429,332,72,4,False)+truss(644,364,442,49,5,False)+bracket(1039,371,200,124,True)
  b+=post(181,240,21,194)+post(441,226,23,209)+post(676,205,14,144)+post(970,209,20,143)
  b+=beam(99,242,181,333,11,'@bark')+beam(451,247,419,302,10,'@bark')
  c=floor(96,411,421,14)+floor(656,344,450,14)+stairs(510,407,7,22,-10)+mold(62,232,426,17,'@bark',11)+mold(608,207,477,17,'@bark',13)
  c+=roof(139,120,320,66)+roof(628,74,377,44)+awning(185,246,242)+awning(695,221,217)
  c+=glass(243,64,72,50,False,3,False)+rep(lambda j:glass(159+101*j,150,73,67,j==1,5),3)+rep(lambda j:glass(676+104*j,96,68,81,j==2,4),3)+glass(746,258,99,68,True,5)
  c+=hollow(195,273,227,138,9,'@glass')+vacancy(237,314,129,61,2)+mold(219,375,175,16,'@bark',7)+post(227,390,14,20)+post(377,390,14,20)
  d=linewash(437,127,248,-18)+linewash(426,171,247,-21)+hang(186,281,.62)+hang(927,262,.61)+figure(475,411,44)+stool(311,411)+stool(270,411)
  d+=rep(lambda j:el(242+j*17,369,7,6,'@tin',K,.8),4)+rail(73,411,111,22,5)+rail(962,344,137,25,4)+conduit([(646,235),(602,245),(602,318),(611,334),(611,347)],11,'@tin')
  d+=flag(1027,187,.62)
 if i=='3B':
  a=stones(92,94,1016,346,1,True,51)+hollow(379,81,427,357,36,'@glass')+rep(lambda j:glass(200+j*748,131,77,171,False,3,True),2)
  a+=mold(72,71,1056,31,'@light',0)+mold(175,312,167,17,'@block',0)+mold(852,312,173,17,'@block',0)
  b=piers(104,70,69,376,4,3)+piers(1082,66,72,378,4,3)+piers(359,105,71,339,0,3)+piers(825,105,71,339,0,3)+rib(360,87,184,82)+rib(825,86,187,85)
  b+=truss(116,467,970,42,9,False)
  c=floor(66,439,1073,18)+gate(639,188,154,254,9)+books(421,193,188,225,14,6)+post(409,190,13,227)+post(620,173,15,244)
  c+=mold(404,165,215,31,'@bark',6)+markplate(508,185,.56,lip)
  d=flag(129,58,.93)+flag(1065,57,.94)+figure(307,439,54)
  d+=gnawed(185,439,102)+p('M191 436L210 422L243 428L251 418L264 431L286 435Z',U,K,1)+p('M196 439L256 435L331 445L241 446Z',U,N)
  d+=beam(412,425,602,425,8,'@tin')+wheel(425,427,7,5)+wheel(588,427,7,5)+hang(900,314,.77)
 if i=='3C':
  a=stones(219,119,750,340,2,True,35)+pierfar(116,181,123,214)+pierfar(958,160,121,254)
  a+=rep(lambda j:glass(315+j*434,148,86,175,False,6,True),2)+post(553,20,118,416,'@rail',5)+post(689,61,69,368,'@tin',4)
  b=truss(91,452,1006,59,9,False)+post(273,90,35,356)+post(898,78,34,369)+truss(258,84,657,41,5,False)
  b+=beam(285,87,416,217,13)+beam(892,97,767,217,14)+mold(196,58,157,13,'@plate',4)+mold(816,58,157,13,'@plate',4)+rib(273,66,121,71)+rib(898,66,124,71)
  c=floor(59,424,1077)+post(593,134,218,288,'@rail',4)+conduit([(204,396),(204,329),(264,287),(498,287)],31,'@tin')
  c+=conduit([(677,318),(901,318),(941,371),(941,415)],35,'@tin')+mold(437,214,318,43,'@plate',12)+mold(423,332,335,36,'@plate',10)
  d=wheel(591,295,53,8)+dial(590,183,37,.81)+dial(746,194,22,.52)+post(745,210,9,16)
  d+=p('M438 222L493 217L518 244L484 260L474 287L463 279L434 305L431 272L408 291Z','@fur',I,2)+rep(lambda j:ln(426,224+6*j,499,238+4*j,D,2.5),5)
  d+=figure(748,424,58,-1)+post(124,366,12,56)+mold(75,287,92,103,'@black',2)+rep(lambda j:ln(86,304+10*j,154,304+10*j,H,.93),7)+rail(970,424,137,27,4)
  d+=wear(443,207,283,98,42,skin)+dim(384,424,384,134,'5.00 H',G,13)
 if i=='3D':
  a=rough(46,343,767,154,14)+rough(57,261,288,189,7)+stones(79,185,152,130,1,True,9)+mold(57,173,203,18,'@block',0)
  b=bracket(576,315,270,171)+bracket(715,311,231,148)+bracket(775,309,331,192)+truss(656,311,456,38,6,False)
  b+=beam(92,364,673,283,26,'@plate',14)
  c=floor(650,282,480)+beam(46,356,656,272,18,'@block',0)+beam(45,368,656,286,11)
  c+=rail(724,281,245,24,5,True)+post(1021,91,10,190)+post(678,220,19,78)
  d=p('M1029 92L1123 80L1100 89L1151 101L1104 109L1121 120L1029 122Z','@fur',K,1.6)+markplate(1057,113,.55,skin)+figure(977,282,40)
  d+=g(basinfont(0,0),402,264,.46,-7)+post(149,120,10,56)+post(313,231,11,87)+linewash(149,129,164,105)
  d+=rep(lambda j:ln(965+j*9,283,968+j*9,290,K,1),16)+hook(758,353,.44)
  d+=rep(lambda j:g(p('M0 48Q-14 1 0 -62',N,G,.73),1038+j*17,412+12*(j%2),1,4*j),6)
 if not a:return []
 return [a,b,c,d]
def bridgeleaf(x,y,k=1):
 b=truss(0,0,600,66,7,False)+mold(-6,-16,616,13,'@plate',18)+rail(2,-13,598,26,12,True)
 return g(b,x,y,k)
def moldcase(x,y,k=1,cut=False):
 b=p('M-104 61L-74 4L-71 -40Q-65 -95 -27 -101H27Q65 -95 71 -40L74 4L104 61Z','@bond2',K,3)
 if cut:b+=p('M-82 61L-54 4L-49 -41Q-28 -99 0 -81Q26 -77 45 -51L54 4L80 61Z',SK,K,2.2)+bell(0,7,.73,'@sleeve',True)
 b+=mold(-125,58,250,20,'@plate',12)+mold(-78,-54,156,11,'@plate',8)
 return g(b,x,y,k)
def works(i):
 a=b=c=d=''
 if i=='4A':
  a=rough(45,322,214,171,5)+rough(901,285,261,209,6)+stones(102,197,112,144,1,True,8)+pierfar(964,71,126,256)
  a+=glass(114,121,83,136,False,4,True)+flag(975,181,.75)
  b=piers(251,213,78,284,0,3)+piers(910,146,107,357,4,4)+post(967,45,34,343)+beam(982,71,1062,162,16)
  b+=mold(723,80,378,24,'@plate',8)+bracket(964,102,166,105,True)+bracket(987,102,87,85)
  b+=truss(343,461,420,36,8,False)+rep(lambda j:beam(354+j*128,313,354+j*128,456,7),4)
  c=bridgeleaf(289,249,.95)+floor(70,233,223)+floor(852,233,251)+wheel(855,248,26,10,True)+bell(892,160,.61)
  c+=conduit([(637,236),(819,111),(856,94)],10,'@tin',2)
  d=figure(443,233,47.5)+hook(607,322,.71)+rail(351,453,410,21,7)+hang(973,277,.83)+stairs(1103,233,3,23,15)
  d+=dim(295,413,852,413,'12.00 H',G,14)
 if i=='4B':
  a=stones(130,113,942,306,0,True,48)+hollow(423,84,348,329,22,'@glass')+gate(498,177,182,233,14)
  a+=rep(lambda j:glass(223+j*625,149,96,89,False,3,True),2)+mold(129,85,954,34,'@block',0)
  b=piers(148,81,93,338,4,4)+piers(392,84,71,328,1,4)+piers(805,84,72,330,1,4)+piers(1064,82,96,336,4,4)
  b+=rib(148,72,153,66)+rib(1064,73,157,69)+stones(115,447,977,63,1,True,18)+rep(lambda j:piers(160+292*j,451,62,66,4),4)
  c=floor(101,414,1000)+rep(lambda j:mold(120+j*92,62,66,34,'@block',0),11)+flag(396,91,1.17,'@brass')+flag(804,91,1.17,'@brass')
  c+=g(p('M-64 -67L0 -83L64 -67L54 -7Q41 34 0 47Q-38 34 -54 -7Z','@tin',SK,4)+p('M-51 -58L0 -72L51 -58L43 -9Q32 20 0 35Q-31 21 -43 -9Z','@h',D,2)+markplate(0,3,1.71,lip),599,124,.91)
  d=mold(199,308,173,13,'@bark',7)+box(203,255,56,93,P,I,2)+rep(lambda j:ln(211,266+j*6,254,266+j*6,I,.85),11)+rep(lambda j:g(p('M-7 -17L8 -18L7 -1L18 5L13 11L-12 6Z','@leather',SK,1.5)+stud(0,-11,2.2),274+21*j,329,.91,8+7*j),5)
  d+=figure(907,414,40,-1)+stool(978,414,53,33)+mold(966,366,63,15,'@plate',4)+dim(100,526,1100,526,'25.00 H',G,14)
 if i=='4C':
  a=stones(103,138,190,291,2,True,21)+roof(77,136,228,70)+post(899,99,121,307,'@tin',5)+mold(822,226,259,32,'@plate',9)
  a+=pipewall(1023,103,81,314,3)+wear(890,236,109,101,27,stain)
  b=post(289,71,55,367)+post(840,71,51,370)+truss(169,71,821,61,9,False)
  b+=beam(285,218,407,127,21)+beam(699,130,841,213,21)+truss(135,460,955,52,10,False)
  c=floor(73,433,1060)+moldcase(480,354,1.05,True)+moldcase(734,384,.64)+gate(133,192,95,232,7)
  c+=wheel(612,399,25,9,True)+mold(339,403,277,23,'@tin',11)
  d=chain(395,131,177,.87)+chain(555,132,182,.88)+hook(612,139,.87)+conduit([(942,133),(940,172),(764,172),(760,215)],12,'@tin')
  d+=mold(357,199,235,20,'@plate',9)+figure(932,433,39,-1)+hang(295,222,.77)+ladder(1064,171,231,32)
 if i=='4D':
  a=rough(65,408,259,87,9)+rough(883,352,279,156,7)+stones(892,207,141,151,1)+glass(905,228,64,81,True,3,True)+pierfar(172,156,92,229)
  b=truss(112,83,951,45,8,False)+post(285,82,38,371)+post(876,76,42,399)+beam(287,238,414,130,22)+beam(745,134,868,244,23)+truss(82,445,1007,61,10,False)
  c=floor(54,421,1079)+mold(463,403,311,22,'@plate',11)+rail(79,420,192,23,5)
  c+=beam(163,331,350,307,10,'@rail')+weight(177,372,.69)+post(316,315,15,105)
  # At 30 px/H a 9 H casting from the still-joined sprue down to the lip.
  d=bell(610,294,1.54,'@tin',True)+chain(574,120,31,.59)+chain(645,120,31,.59)+hook(419,142,.86)+figure(811,421,30,-1)
  d+=mold(595,133,30,41,'@tin',3)
  d+=p('M399 417L422 354L448 329L476 277L486 281L495 264L507 277L499 294L486 311L500 335L498 388L534 417Z M702 419L724 386L710 367L714 305L723 294L734 304L746 294L761 332L803 419Z','@bond2',K,2)
  d+=p('M492 289L461 344L467 361L438 404M735 309L748 335L744 352L762 396',N,K,2.4)+dim(352,403,352,133,'9 H',W,15)
  d+=conduit([(900,362),(947,362),(964,380),(964,423)],14,'@tin')+wear(556,232,119,86,27,stain)
 if i=='4E':
  # Tip X19 to ear X30 = 11 H including an outboard 1H run-off. Counter-jib 6H.
  a=rough(617,418,542,79,13)+stones(849,198,174,224,0,True,18)+hollow(888,236,101,182,11,'@glass')+gate(902,304,79,113,6)
  a+=flag(992,162,.63)
  b=post(544,65,27,410)+post(669,197,30,277)+post(854,124,25,355)+post(952,122,26,348)
  b+=rep(lambda j:beam([531,674,538][j],211+j*77,[665,546,669][j],291+j*77,13),3)+truss(656,201,311,59,4,False)
  b+=truss(213,202,511,39,9,False)+beam(551,75,215,198,8,'@tin',7)+beam(552,78,702,196,9,'@tin')+beam(555,68,947,128,9,'@rail',7)
  c=floor(418,459,634)+mold(209,185,543,14,'@plate',19)+mold(181,183,33,22,'@plate',2)+rail(227,182,484,16,10,True)+wheel(544,201,30,10)+ladder(670,262,183,24)
  c+=beam(942,510,1130,322,22)+beam(925,493,1113,305,10,'@tin')+wheel(1107,319,23,7)+bracket(1112,350,67,80,True)
  d=weight(730,272,.95)+chain(731,230,17,.44)+wheel(611,401,50,11)+chain(587,239,37,.54)+chain(646,239,53,.54)+chain(587,317,37,.54)+chain(646,335,23,.54)+figure(338,185,33)+rail(900,454,110,21,5)
  d+=mold(576,355,77,8,'@rail',4)+stud(587,269,2)+stud(646,285,2)+beam(577,359,611,401,6)+beam(651,359,611,401,6)
  d+=dim(181,146,544,146,'10 + 1 H',G,14)+dim(544,146,742,146,'6 H',G,14)+studplate(545,71,.82)
 if not a:return []
 return [a,b,c,d]
def weight(x,y,k):
 return g(p('M-20 -41H20L28 34L16 46H-16L-28 34Z','@rail',SK,2)+mold(-26,-35,52,9,'@plate',4)+mold(-29,22,58,10,'@plate',4)+markplate(0,3,.68),x,y,k)
def ladder(x,y,h,w=30):
 return post(x,y,5,h,'@rail',2)+post(x+w,y,5,h,'@rail',2)+rep(lambda j:ln(x,y+7+j*11,x+w,y+7+j*11,B,2),max(1,int(h/11)))
def pool(x,y,w,h,seed=0):
 rr=rng(x,y,w,seed)
 s=g(box(x,y,w,h,'@glass2',N),0,0,1,0,.24)+ln(x,y,x+w,y,mix(stain,lip,.32),1.85)
 for i in range(20+int(w/23)):
  tx=rr.uniform(x,x+w-66);yt=rr.uniform(y+1,y+h-2)
  s+=ln(tx,yt,tx+rr.uniform(9,65),yt,mix(stain,dark,rr.uniform(.23,.74)),.86)
 return s
def bed(x,y,k=1):
 b=post(-88,-69,6,68)+post(86,-56,6,55)+mold(-91,-33,180,8,'@plate',5)+box(-83,-47,166,12,'@fur',I,1,3)+el(-59,-49,29,8,'@fur',K,1.5)+p('M-45 -49Q-5 -63 32 -51L79 -48L85 -18L58 -14L34 -18L21 -12L-25 -15L-45 -8Z','@fur',I,1.4)+rep(lambda n:ln(-36+23*n,-44,-39+24*n,-20,A,.95),5)+el(0,-2,95,2,SK,N)
 b+=rep(lambda n:ln(-37+n*34,-165,-37+n*34,-27,P,1.3),3)
 return g(b,x,y,k)
def candlearm(x,y,k):
 b=post(-100,-53,13,81,'@tin',3)+beam(-98,-51,-26,-119,11,'@tin')+beam(-26,-119,58,-61,10,'@tin')+stud(-98,-51,7)+stud(-26,-119,7)+stud(58,-61,6)
 b+=g(p('M-52 0L-43 -15L60 -11L74 0L60 10L-44 13Z','@black',I,1.4)+p('M-48 0L-32 -9L-9 0L-31 9Z','@crystal',P,1)+rep(lambda n:ln(-5+n*13,-9,8+n*13,10,P,2.8),5)+mold(-29,-19,10,39,'@tin',0)+mold(42,-18,11,38,'@tin',0),45,-53,1,-23)
 b+=g(p('M3 -42L-44 26H48L19 -37Z',U,N),0,0,1,0,.33)
 return g(b,x,y,k)
def waterbank(i):
 a=b=c=d=''
 if i=='5A':
  a=stones(67,96,1068,325,3,True,78)+rep(lambda j:hollow(153+j*338,101,238,277,21,'@glass'),3)
  a+=rep(lambda j:glass(187+j*338,203,51,111,False,3,True)+glass(300+j*338,203,51,111,False,3,True),3)
  b=rep(lambda j:piers(104+j*333,75,65,392,4,3)+rib(104+j*333,75,151,77),4)
  b+=mold(38,56,1124,25,'@block',0)+rep(lambda j:beam(183+j*338,224,364+j*338,224,8,'@rail',4),3)
  c=floor(54,356,344)+floor(470,354,245)+floor(803,353,345)+rep(lambda j:stones(99+j*333,386,238,107,1,True,11),3)
  c+=pool(53,412,1093,99)+rail(355,354,54,19,2)+rail(796,354,32,18,2)
  d=bed(266,355,.79)+bed(940,351,.77)+figure(520,353,42)
  d+=wheel(576,220,17,7)+wheel(646,220,16,7)+beam(577,204,646,204,3,'@tin',0)+ln(558,219,558,301,P,1.4)+ln(663,222,663,306,P,1.4)+weight(557,318,.42)+g(basinfont(0,0),661,301,.32)
  d+=hang(1120,148,.77)+hang(790,149,.63)+wear(48,383,1078,58,89,H)
 if i=='5B':
  a=stones(91,118,1012,321,1,True,29)+hollow(343,137,515,308,15,SK)+glass(527,183,130,136,False,5,True)
  a+=books(134,138,174,278,15,7)+books(887,138,170,278,14,7)+books(691,244,147,140,11,4)
  b=post(108,91,23,351)+post(325,91,26,353)+post(874,91,23,351)+post(1070,91,22,351)+truss(101,63,976,39,9,False)
  b+=beam(353,100,447,189,11)+beam(861,103,766,198,11)+beam(439,111,439,246,13)+beam(440,244,385,274,11)
  c=floor(63,428,1073)+stones(68,458,1061,52,3,True,18)+mold(396,369,344,21,'@bark',7)+post(426,388,15,41,'@bark')+post(717,388,15,41,'@bark')+mold(375,238,72,11,'@plate',4)
  c+=stool(557,427,60,42)+ladder(954,171,252,35)+rail(931,176,79,23,3)
  d=candlearm(556,348,.82)+figure(769,427,63,-1)+box(554,358,83,10,P,K,1)+rep(lambda j:ln(558,359+j*2,633,359+j*2,base,.6),4)
  d+=rep(lambda j:box(445+j*13,337+j%2*6,11,30-j%2*6,'@glass2',K,1.1,3),3)+g(mold(-49,-6,91,12,'@rail',4)+ln(-35,-6,29,-6,P,2),413,213,1,-45)+emblem(599,230,.7,stain)
 if i=='5C':
  a=stones(104,127,995,279,1,True,52)+rep(lambda j:hollow(141+188*j,122,151,252,14,'@glass'),5)+mold(95,86,1012,41,'@block',0)
  a+=rep(lambda j:stones(185+j*188,239,62,106,0)+markplate(217+j*188,259,.77,H)+mold(164+j*188,343,105,17,'@tin',4),5)
  b=piers(105,97,45,391,0,3)+piers(1094,97,46,391,0,3)+rep(lambda j:piers(310+j*188,208,25,171,0,3)+rib(310+j*188,175,41,42),4)
  b+=beam(96,171,1092,171,10,'@rail',19)
  c=stairs(82,361,8,48,15)+floor(415,471,382)+stairs(1121,361,8,48,15,True)+pool(252,468,680,41)
  c+=wear(104,305,1007,110,53,H)+ln(115,298,1082,298,mix(stain,lip,.47),3.4)
  d=g(p('M-63 -27H61L39 23H-43Z','@tin',K,1.4)+rep(lambda j:ln(-51+9*j,-21,-35+6*j,18,K,1.2),12)+mold(-62,-31,122,8,'@rail',6)+p('M-26 -19L-8 -21L-15 -16L-23 -15Z',U,P,.92),197,342,1,-17)
  d+=hook(434,174,.7)+hook(725,175,.71)+figure(497,469,56)
 if i=='5D':
  a=stones(68,103,307,344,1,True,29)+hollow(114,184,171,258,23,'@glass')+pipewall(891,86,202,368,4)
  a+=rough(704,371,441,123,8)+stones(734,213,187,224,3,True,19)
  b=truss(87,82,972,60,7,False)+post(372,68,44,401)+post(797,77,47,407)+beam(385,263,509,147,17)+beam(676,152,782,265,17)
  b+=mold(92,291,837,21,'@plate',16)+wheel(594,298,165,15)
  for n in range(20):
   b+=g(mold(-20,-180,40,19,'@bark',4),594,297,1,n*18)
  c=floor(56,350,361)+floor(773,350,358)+gate(157,219,110,134,7)+rail(773,349,203,36,7)+pool(70,405,1026,104)
  c+=conduit([(1034,102),(1034,159),(891,159),(891,257),(789,257)],25,'@tin')
  d=lever(312,347,55,32)+dial(319,235,22,.81)+figure(842,350,50,-1)+rep(lambda n:ln(758+n*8,253,733+n*7,326+9*(n%3),G,1.2),5)+hang(381,145,.63)
 if i=='5E':
  a=stones(171,55,858,407,1,True,84)+hollow(258,90,680,389,37,SK)+post(213,43,58,440)+post(982,42,53,441)
  b=truss(145,74,910,53,7,False)+beam(248,303,384,129,22)+beam(811,128,940,309,22)+truss(226,467,739,42,7,False)
  for j in range(3):
   x=404+j*193
   b+=chain(x-54,102,344,.97,0)+chain(x+52,105,341,1.05)+wheel(x,180,54,9)+post(x,229,68,218,'@tin',4)
   b+=mold(x-55,279,111,129,'@tin',7)+mold(x-60,308,120,21,'@plate',6)+mold(x-62,379,124,19,'@plate',6)
   d+=chain(x-52,338,102,.53,-90)+lever(x+51,341,33,-72+9*j)+studplate(x-58,339,.64)
  c=floor(87,437,1017)+rail(112,437,178,26,4)+ladder(279,137,300,28)+pool(134,494,913,31)
  d+=figure(327,436,44)+hang(958,99,.85)+dim(168,394,168,149,'',G,13)
 if not a:return []
 return [a,b,c,d]
def shell(x,y,w,h,lit=False):
 b=box(-w*.5,0,w,h,'@rail',SK,2)+el(0,0,w*.5,w*.154,'@plate',SK,2)
 b+=rep(lambda j:ln(-w*.44+j*w*.11,12,-w*.44+j*w*.11,h-8,dark,1.2),9)
 b+=rep(lambda j:mold(-w*.53,8+j*(h-37)/3,w*1.06,17,'@plate',max(5,int(w/18))),4)+wear(-w*.43,24,w*.85,h*.74,24)
 b+=hollow(-w*.29,h*.46,w*.58,h*.44,9,'@warm' if lit else '@glass')+rep(lambda j:box(-w*.24+j*w*.08,h*.58,5,h*.29,'@rail',SK,1),7)+mold(-w*.35,h*.89,w*.7,9,'@plate',4)
 return g(b,x,y)
def cart(x,y,k):
 b=truss(-83,0,161,17,4,False)+wheel(-50,20,15,5)+wheel(49,20,15,5)+p('M-57 -13L-79 -64H79L61 -13Z','@plate',K,1.7)+mold(-88,-72,176,11,'@rail',7)+beam(-49,-62,-35,-17,7)+beam(49,-62,35,-17,7)
 b+=rep(lambda j:use('flake',-52+j*16,-68-(j%2)*11,.58,j*4),7)
 return g(b,x,y,k)
def foundry(i):
 a=b=c=d=''
 if i=='6A':
  a=stones(118,101,943,334,2,True,55)+hollow(356,132,375,276,21,SK)+gate(396,232,273,188,17)+pipewall(848,83,167,341,4)
  a+=stones(90,391,1031,88,3,True,37)
  b=post(274,72,51,381,'@rail',4)+post(809,75,55,382,'@rail',4)+truss(80,63,1055,49,10,False)+truss(658,275,442,74,5,False)
  b+=bracket(811,258,134,123,True)+bracket(819,267,218,136)+conduit([(175,128),(175,232),(278,232),(278,386)],33,'@tin')
  c=floor(77,393,403)+floor(659,243,454)+stairs(455,391,11,19,-14)+pool(61,349,1076,152)+rail(689,243,172,26,4)
  d=wheel(960,195,44,8)+conduit([(916,102),(916,173),(958,189)],13)+dial(912,141,23,.45)+figure(736,242,39)
  d+=chain(352,102,128,.56)+cage(352,243,.61)+wear(100,323,820,92,61,H)
 if i=='6B':
  a=rough(72,366,1057,125,16)+stones(117,267,299,147,2)+hollow(154,264,118,146,13,'@glass')+flag(373,265,.75)
  b=post(371,111,28,327)+post(233,151,22,272)+beam(239,185,366,309,15)+beam(238,300,374,193,14)
  b+=beam(78,206,539,66,12,'@rail',7)+beam(82,220,543,80,9,'@rail',7)+truss(89,453,986,42,8,False)
  b+=post(899,247,32,207)+post(1014,141,32,313)+beam(897,255,1015,369)+beam(1014,162,899,362)
  c=floor(74,426,1045)+beam(696,424,1079,41,24)+beam(708,440,1092,57,13,'@rail',7)+mold(100,405,587,16,'@rail',25)
  c+=rail(219,406,189,22,7,True)
  d=cart(547,384,.7)+wheel(688,402,23,7)+cage(433,246,.78)+chain(436,95,111,.62)+figure(605,402,42)
  d+=g(cart(0,0,.66),909,181,1,-45)+lever(760,411,42,28)
 if i=='6C':
  a=stones(99,167,1016,304,2,True,43)+pipewall(285,52,183,341,5)+pipewall(804,80,194,361,4)
  a+=shell(339,181,236,271,False)+shell(924,213,209,232,False)
  b=truss(171,74,847,46,8,False)+post(169,66,39,398,'@rail',5)+post(1032,66,35,398,'@rail',5)
  b+=shell(620,126,358,301,True)+conduit([(648,51),(648,107),(726,134),(726,196),(835,196)],31,'@tin')
  b+=conduit([(354,163),(354,127),(258,127),(258,306),(195,322)],22,'@rail')
  c=floor(89,437,1029)+stones(90,467,1014,54,2)+floor(127,219,287)+ladder(204,235,196,27)+rail(131,219,117,28,4)
  c+=mold(296,411,92,24,'@plate',5)+mold(554,425,84,11,'@tin',5)
  d=rep(lambda j:dial(541+78*j,218,27,.51+j*.11),3)+wheel(831,339,34,8)+figure(401,435,48)
  d+=dim(336,391,600,391,'5.50 H',P,14)+dim(268,437,268,220,'4.50 H',P,14)+hang(115,305,.66)
 if i=='6D':
  a=rough(48,108,1101,211,15)+rough(69,362,353,124,8)+rough(755,343,389,151,9)
  a+=p('M243 371L261 124L752 79L923 135L974 310L918 429H281Z','@rubble',SK,3)+gnawed(574,191,220)
  b=post(267,131,37,280,'@bark',3)+post(942,122,39,313,'@bark',3)+beam(243,141,980,108,25,'@bark',9)+beam(261,264,401,139,15,'@bark')+beam(946,264,810,116,18,'@bark')
  b+=truss(121,409,329,54,4,False)+truss(743,408,346,53,4,False)+mold(431,403,26,113,'@rail',4)+mold(744,406,26,111,'@rail',4)
  c=floor(94,390,354)+floor(756,390,363)+floor(306,177,255)+ladder(353,197,196,30)
  c+=mold(449,390,310,27,'@plate',11)+mold(565,378,74,46,'@rail',5)+p('M500 392L550 391L576 405L596 388L616 401L637 389L676 410',N,SK,3)
  d=figure(506,177,47.333333333)+mold(829,378,40,12,'@rail',3)+lever(849,379,78,-41)+rep(lambda j:use('flake',763+41*j,380,.6,j*11),6)+dim(703,390,703,177,'4.50 H',G,13)
  d+=p('M463 424L558 429L596 418L648 423L739 421L735 426L600 430L570 433Z',stain,N)
 if not a:return []
 return [a,b,c,d]
def cage(x,y,k):
 return g(mold(-66,-47,132,13,'@rail',6)+mold(-70,52,140,13,'@plate',6)+beam(-62,-40,-62,57,10)+beam(63,-47,63,61,10)+rail(-57,51,113,42,6)+beam(-58,-46,0,-83,7)+beam(0,-83,62,-48,7)+wheel(0,-85,14,6),x,y,k)
