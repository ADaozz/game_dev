"""Equipment engineering plates. Uses only Python standard library. Run in place."""
from atelier import *
BASE=Path(__file__).resolve().parent.parent
OUT=BASE/'Plates'
OUT.mkdir(exist_ok=True)
src=next(BASE.glob('Equipment*.md')).read_text()
refs='MHW.png / weapon.png / 比例.png / 14_Production_Manifest/Prompts/D.txt'
def plain(s):
 s=s.replace('<br>',' ').replace('**','').replace('*','').replace('`','').replace('；','。')
 return s.strip().strip('• ')
def matrix(tokens):
 return [[plain(c) for c in line.split('|')[1:-1]] for line in src.splitlines() if re.match(tokens,line)]
matrix_a=matrix(r'^\| \*\*\d\d ·');matrix_b=matrix(r'^\| \*\*B-')
assert len(matrix_a)==11 and len(matrix_b)==9
def gem(x=0,y=0,k=1,dead=False):
 t=U if not dead else I
 return g(p('M-19 0L-5 -11L12 -7L21 0L7 9L-6 10Z','@iron' if dead else '@crystal',SK,1.8)+p('M-19 0L-5 -2L-5 -11L8 -3L12 -7L7 9L-5 -2L-6 10Z',t,P,.6)+p('M-5 -2L8 -3L21 0L5 3Z',P if dead else '#DBC3EE',N),x,y,k)
def fork(fail=False):
 b=g(p('M-130 -11Q-125 -16 -109 -13H-65Q-54 -31 -36 -32L130 -32V-17H-36C-62 -17 -62 17 -36 17H130V32H-36Q-54 31 -65 13H-109Q-125 16 -130 11Z','@iron',SK,2)+p('M-127 -9H-63L-47 -27H128M-39 20H128',N,P,1.1)+rep(lambda i:ln(-48+i*5,-31,-48+i*5,-25+(i%4==0)*4,K,1),27)+g(emblem(0,0,.38),-108,0,1,90)+fl(5,-38,23,76,'@brass',2)+screw(16,0,5))
 if fail:b+=p('M-51 -26l6 5 -3 6 6 2',N,SK,2)
 return b
def pin(step):
 b=p('M-11 -22.5H11L19 18L16 22.5H-16L-19 18Z','@black',SK,1)+p('M-9 -20H9L16 17L14 20H-14L-16 17Z',N,I,1)+p('M-8 -17H8L13 16H-13Z','@h',G,.5)
 if step==3:b+=p('M-6 -17V8L-8 11 M6 -17V8L8 11',N,P,2)+ci(0,17,1.7,K,G,.5)+ln(0,18,0,37,P,1.2)
 else:
  b+=p('M-7 -3H7L3.8 12H-3.8Z',SK,I,1.2)
  if step==5:b+=p('M-6 0L1 3L-4 7L3 10M2 3L5 0',N,A,.8)+p('M7 8L9 12L5 10Z',K,I,.5)
  else:b+=ln(0,1,0,3 if step==2 else 9,'#99473E',.6 if step==2 else 1.4)
 return b
def blade(stage=1):
 dead=stage==9
 # The distance x from pommel to guard is 450 working units. Curves are continuous across both cuts.
 edge='#5B5C63' if dead else ('#675472' if stage in (2,3) else '#9464AF')
 pale='#9DA0A3' if dead else '#C599DA'
 b=p('M0 0L44 -21L94 -10L325 -9L397 -22L421 -10L430 10L340 14L100 9L32 20Z','@black',SK,3)
 for base,length in [(84,84),(200,117)]:
  b+=box(base,-12,length,24,'@black',SK,1.5)+rep(lambda i:g(p('M0 -11L10 0L0 11L-8 8L-2 0L-9 -9Z','#382E40' if not dead else I,P,.7),base+10+i*13),int(length/13))
 b+=p('M1 0L42 -12L78 -20L65 -9L88 0L62 7L71 19L38 12Z','@iron',K,2)+gem(41,0,1.1,dead)
 for x,k in [(75,.5),(182,.85),(318,1),(376,1.25)]:
  b+=g(p('M-32 13L-6 7L2 -16L28 -23L18 -4L29 14L8 9L-6 15Z','@iron',SK,2)+p('M-31 11L-5 5L2 -16L24 -20 M-6 11L22 -2',N,P,1.2)+screw(7,0,3),x,0,k)
 # Asymmetrical swept guard, returning spurs and voids.
 b+=p('M237 -14Q245 -50 289 -50C339 -44 352 -34 390 -62L399 -79L427 -47L412 -38L390 -30C349 -9 321 -37 284 -39Q251 -42 237 -14Z','@iron',SK,2.4)
 b+=p('M247 -28Q271 -49 302 -42C351 -21 374 -42 397 -65M383 -33L397 -58L420 -44',N,P,2)
 for i in range(4):
  b+=g(p('M-25 4Q7 -30 35 6L10 -6Z','@iron',SK,1.6),291+29*i,-45+3*i,.75)
 for x,y,k,a in [(312,8,1,12),(345,12,1.25,20),(378,13,1.35,23),(409,17,1.32,35)]:
  b+=g(p('M35 -8Q25 47 -36 44Q1 34 -4 2L9 -4Z','@iron',SK,2.4)+p('M27 0Q14 29 -15 38',N,P,1.5),x,y,k,a)
 b+=p('M333 0L380 -30L385 -66L409 -48L442 -62L437 -37L480 -20L453 20L426 46L391 38L375 15Z','@black',SK,2)+p('M364 0L399 -21L425 -40L420 -13L459 0L431 13L419 41L400 20Z','@iron',I,2)
 b+=gem(408,0,1.87,dead)
 if stage>1:b+=p('M393 -8L404 -2L400 5L415 3L425 10L431 1',N,K,1.7)
 def ordinate(x):
  t=(x-450)/900
  return 13-63*t*t*t*t
 def ew(x):
  t=(x-450)/900
  return 41*max(.01,1-t)**.48+4.5
 def seg(a,b):
  xs=list(range(a,b,7))+[b]
  top=lambda x:(x,ordinate(x)-ew(x))
  bottom=lambda x:(x,ordinate(x)+ew(x)*.40)
  jag=lambda x:[(x+3,ordinate(x)-ew(x)*.8),(x-6,ordinate(x)-ew(x)*.5),(x+3,ordinate(x)-ew(x)*.2),(x-3,ordinate(x)+ew(x)*.1)]
  core=[top(x) for x in xs]+(jag(b) if b<1350 else [])+[bottom(x) for x in reversed(xs)]+(jag(a)[::-1] if a>450 else [])
  r=poly(core,'@iron' if dead else '@crystal',SK,2)+poly([bottom(x) for x in xs]+[(x,ordinate(x)-ew(x)*.15) for x in reversed(xs)],edge,pale,1.1)
  for x in range(a+9,b-6,18):
   d=ew(x)
   r+=p(f'M{x} {ordinate(x)} l9 {-d*.5} 6 {d*.54} -4 {d*.26}Z',N,pale,.8)
  for x in range(a+8,b-12,36 if a<1020 else 72):
   d=ew(x)
   if x>1290: break
   r+=g(p('M-18 19L-15 3L4 -12L-4 1L21 -5L35 11L20 10L23 24L9 8Z','@iron',SK,1.6)+p('M-17 15L1 -7L-3 3L21 -2L30 7M17 13L5 7',N,P,1.1),x,ordinate(x)-d,f'1 {q(.5+d/80)}',-13*((x-450)/900)**3)
  return r
 rear=seg(450,670)
 if stage>=3:
  if stage==3:
   rear+=p('M430 -33L443 -30L462 39L442 44Z M470 -44L489 -45L508 32L492 37Z','@fe',K,2)+screw(451,26,5)+screw(481,-32,5)+p('M442 -19L482 32M451 -25L490 20',N,G,3)
  if stage>=4:rear+=box(657.5,-42,25,83,'@black',K,2,2)+ln(662,-41,662,38,A,2)+rep(lambda i:ci(678+i%2*3,3+i*5,3+i%3,'@iron',K,1),6)
  if stage>=6:rear+=p('M426 27L486 23L637 11L661 9',N,B,3)+fl(648,-18,26,20,'@brass',2)+screw(668,-8,4)
 mid=seg(670,1020);tip=seg(1020,1350)
 if stage>=6:mid+=box(1007.5,-31,25,61,'@black',K,2,2)+ln(1013,-29,1013,28,A,2)+rep(lambda i:ci(1029+i%2*3,1+i*4,3+i%3,'@iron',SK,1),6)
 if stage==5:return tip
 if stage in (7,8):
  dx=290 if stage==7 else 110
  return b+rear+p(f'M670 0 q{dx/2} {27 if stage==7 else 9} {dx} 0',N,G,2.8)+g(mid+tip,dx,0)
 return b+rear+(mid if stage==1 or stage>=4 else '')+(tip if stage==1 or stage>=6 else '')
def sheath(hurt=False):
 b=p('M0 -36L38 -53L82 -46Q446 -43 771 -36L867 -30L900 0L864 22Q444 39 105 43L37 55L0 32Z','@black',SK,3)
 b+=p('M17 -24L762 -23L876 -7L870 11L541 18L73 24Z','@crystal',I,2)
 for u in range(2):
  for i in range(6):
   x=100+118*i
   b+=g(p('M0 -47C33 -5 74 12 128 39L146 26C86 4 51 -28 26 -42Z','@iron',SK,2.3)+p('M9 -41 Q46 -2 133 33',N,P,1.6),x,0,f'1 {q((1-i*.063)*(1 if (i+u)%2 else -1))}')
 for s in [1,-1]:
  b+=g(p('M135 -19Q70 -55 62 -88L47 -74L18 -78L21 -53L1 -42L11 -28L50 -31L100 -17L179 0L116 -22Z','@iron',SK,2)+p('M18 -50L49 -65L64 -58L73 -40L138 -20 M26 -36L65 -35L127 -11',N,P,1.7),0,0,f'1 {s}')
 b+=gem(37,0,1.52)+gem(162,-2,1.31)+gem(864,-5,.88)+p('M836 18L898 1L867 -29L819 -25L851 -17L878 0Z','@iron',K,2)
 if hurt:b+=p('M25 -14L35 -2L34 9L46 14 M34 -20L43 -6L37 -1L49 9 M294 -31L314 -11L292 11M574 14L592 -4L591 -20',N,G,2.7)+ci(29,13,5,A,K,1)+ci(19,-18,4,A,K,1)
 return b
# Local object units. All four silhouettes fit a 280 × 320 frame.
def wheel(x,y,r,n=14,c='@fe'):
 return g(poly([(r*(1 if i%4 in [1,2] else .85)*cos(i*math.pi/(2*n)),r*(1 if i%4 in [1,2] else .85)*sin(i*math.pi/(2*n))) for i in range(4*n)],c,SK,2)+ci(0,0,r*.7,'@black',K,2)+rep(lambda j:g(ln(0,0,r*.68,0,I,max(2,r*.14)),0,0,1,j*60),6)+ci(0,0,r*.2,'@brass',K,1),x,y)
def socket(a,open=False):
 s=el(0,0,80,70,'@black',SK,3)+el(0,0,69,60,'@h',B,1.1)+screw(-55,-35,6)+screw(55,-35,6)+screw(-55,35,6)+screw(55,35,6)
 if a==1:
  for m in (-1,1):
   s+=g(p('M64 -8h-8l-5 -7l-6 14l-6 -14l-6 14l-6 -14l-6 7H7',N,P,2)+g(p('M0 -22H24V14L6 20L0 9Z','@brass',K,1.8)+screw(14,0,4),17 if open else 1),0,0,f'{m} 1')
 elif a==2:
  s+=ci(0,0,57,'@cu',SK,2)+ci(0,0,46,K,B,2)
  for i in range(3):s+=g(p('M17 28Q9 -25 40 -19L49 -6L30 -1L26 27Z','@iron',B,1.5)+screw(38,-10,4),0,0,.71 if open else 1,i*120)
 elif a==3:
  s+=fl(-64,-19,48,38,'@fe',2)+fl(16,-19,48,38,'@fe',2)+g(ln(-39,0,39,0,K,14)+ln(-39,0,39,0,B,9)+ln(-36,-2,34,-2,P,1.4)+ci(38,0,9,'@brass',K,1),30 if open else 0)
 else:
  s+=ci(0,0,23,'@fe',SK,2)+g(p('M-53 2L-34 -13L35 13L53 -2',N,B,10)+screw(-36,-13,5)+screw(36,13,5)+screw(0,0,8),0,0,1,-36 if open else 0)
 return s+emblem(0,45,.36)
def obj(a,state):
 changed=state>=6; hurt=state>=5; blow=state in (9,11); exploded=state==2
 if state==3:return g(socket(a),0,0,1.32)
 if a==1:
  d='M-88 -110Q-64 16 -100 121L-86 108L-90 137L-72 118L-58 146L-55 113L-36 128L-17 119L-10 134L7 99L22 116L29 97L55 124L57 94L79 113L76 78L99 91L83 -72L60 -110Z'
  b=p(d,'@fur',SK,2)+p(d,'@etch',N)+p('M-70 -78Q-46 66 -79 112M-32 -80Q-12 0 -43 120M27 -79L5 98M53 -91L73 81',N,I,3)+p('M-64 -62Q-51 50 -72 103M-26 -58L-25 89M43 -78L52 82',N,P,1.4)
  for i in range(5):
   for j in range(7):
    x,y=-62+31*i,-64+j*23
    b+=g(p('M0 -6L5 0L0 6L-5 0Z',N,I,.6),x,y,.85,0,.75)
  if hurt:b+=p('M-82 85L-72 75L-62 96L-36 88L-31 116L-8 89L-1 98L-9 134L-16 117L-36 128L-54 116L-58 146L-73 118L-89 137Z M36 11L39 42L50 54L47 27Z','@black',K,1.5)
  b=g(b,0,35 if exploded else 0,.87 if exploded else 1)
  collar=el(0,-84,94,42,'@fur',I,2)
  for j in range(35):
   x=-98+j*5.55; y=-79+sin(j*.58)*8-19*sin(j*.18)
   collar+=g(p('M-6 0Q-24 -9 -11 -41L-3 -27L-2 -49L13 -22L7 6L2 17L-5 9L-9 23Z','@fur',I,.7)+p('M-10 -33L2 3L0 -18',N,P,1),x,y,.67+(j%4)*.07,-28+j*1.7)
  if changed:collar+=p('M-94 -67Q-45 -44 12 -69T90 -72L84 -51L51 -60L35 -47L28 -58L-4 -45L-17 -56L-36 -47L-49 -61L-76 -55Z','@black',K,1)+rep(lambda i:p(f'M{-68+i*9} -72q-4 15 3 {23+i%4}',N,B,1.4),5)
  b+=g(collar,0,-17 if exploded else 0)+g(fl(-20,-8,40,16,'@black',2),72,-67,1,-22)
  if exploded:b+=fl(-75,-23,130,16,'@black',3)+rep(lambda i:p(f'M{-15+i*7} 0l-11 66',N,U,1.4),3)
  if state in (6,7,11):b+=rep(lambda i:g(p('M-86 -22Q0 10 87 -20',N,B,2),0,i*8,1,-6+i*1.1),8)
 elif a==2:
  b=p('M-39 -101C-63 -205 44 -157 47 -99',N,'@cu',8)+el(0,-108,50,19,'@brass',K,2)
  b+=box(-52,-105,104,209,'@cu',SK,2,10)+el(0,100,51,16,'@black',SK,2)+rep(lambda i:el(0,-101+i*9,52,15,N,B,2),3)
  for i in range(27):b+=p(f'M-52 {-42+i*4}q52 17 103 {(-6+i%3)*1.5}',N,('#C1BFB3',A,G)[i%3],2.8)
  b+=el(0,86,52,15,N,D,7)+fl(-36,-79,72,22,'@brass',3)+p('M44 37Q84 78 42 127C21 158 78 166 74 119Q70 102 47 123',N,P,3)
  if hurt:b+=p('M-50 -89L-31 -78L-49 -62L-37 -49 M6 58L-4 78L7 93',N,K,3)
  if changed:b+=g(wheel(0,0,52,17,'@black')+p('M-47 26L-8 3L-2 15L-37 40Z','@fe',SK,2)+screw(-32,25,5),35,34,1,25 if blow else 0)+rep(lambda i:ci(-46+i*5,82+sin(i)*3,3+i%3,'@fe',K,.6),15)
  if exploded:b+=box(-52,-48,104,125,K,B,1)+wheel(0,-6,40,12)+rep(lambda i:ci(0,-6,10+i*5,N,B,1),5)+g(socket(2),0,65,.41)
 elif a==3:
  b=''
  for direction in [-1,1]:
   b+=g(p('M0 -62L31 -30L23 46L12 56L5 88L-17 78L-29 -21Z','@iron',SK,2)+p('M0 -55L2 61L17 32L21 -15Z','@black',P,.8)+p('M-23 -14L0 5L22 -20M-21 1L1 18L20 -7',N,I,3)+screw(0,-12,5)+fl(-21,39,41,10,'@leather',2),direction*(70 if exploded else 38),63,1,direction*9)
  for i in reversed(range(5)):
   x=-80+31*i; y=-106+4*i+(14*i if exploded else 0)
   d='M-21 0L-30 -44Q9 -6 37 -24Q39 22 25 48L11 59L-12 30Z'
   b+=g(p(d,'@black',SK,2)+p('M-27 -34Q8 -1 33 -17L27 23L10 48 M-17 -4L11 48L9 12L26 -1',N,G,1.3)+screw(12,4,4),x,y,1,5-i*3)
  if hurt:b+=p('M-110 -150L-105 -130L-90 -133Z M-58 70L-43 80L-59 90Z',A,K,1)
  if changed:
   for i in (0,1):
    b+=g(p('M-73 -27Q0 16 88 -31L75 -6Q-3 27 -70 1Z','@brass',SK,2)+rep(lambda j:screw(-55+37*j,-6+9*sin(j),5),4),0,-71+i*19)
  if blow:b+=p('M-63 64L-92 48L-62 46Z M67 49L93 35L64 75Z','@iron',P,1)
 else:
  b=g(sheath(hurt),0,-150,.335,90)
  if exploded:b=g(sheath(False),-54,-148,.33,90)+fl(-12,-119,33,234,'@black',2)+p('M-3 -111V103 M9 -109V105',N,G,2.4)+p('M50 -130C100 -30 8 75 65 120M71 -130C11 -30 111 87 50 120',N,P,6)
  if changed:b+=p('M-9 -141l13 8 -8 10 7 10 M-3 -142l11 6 -4 10 8 11',N,L,1.5)+ci(-10,-117,3,A,K,.5)
  if blow:b+=gem(45,-121,1.1)
 if state==4:b=g(b,0,5,.89,21)+g(socket(a,True),-91,-90,.39)
 return b
def torso(mask=15,side=1,late=True):
 b=p('M-58 70L-85 156L-73 265L-46 278L-29 225L-15 151L-37 112L-16 83L-23 62ZM17 76L-11 150L22 245L60 249L74 175L57 107L65 79Z','@black',SK,2)+p('M-39 255L-77 361L-64 465L-84 480L-80 498H-25L-10 343L9 285L19 353L40 495H89L63 462L65 347L53 249Z','@black',I,1.3)
 b+=p('M-38 180L-80 359L-31 326L-12 214L6 337L19 279L43 349L65 341L56 175Z','@h',I,1.8)
 b+=el(0,36,26,34,'@fur',I,1.2)+p('M-27 31Q-24 -1 4 1Q33 4 29 35L18 68L18 32L9 16L6 43L-2 23L-9 42L-14 24L-27 63Z','@fur',P,1)
 b+=p('M-36 55L-49 105L-4 167L40 104L34 57L0 76Z','@fur',I,1.2)+p('M-38 77L0 112L39 76M-22 75L-1 99L28 72M-8 106L-18 128M4 103L22 142',N,I,2)+fl(-48,165,96,18,'@leather',4)
 b+=p('M-61 90Q-96 111 -87 169L-79 185L-50 184L-49 149L-37 115Z M50 104Q80 100 84 168L77 183L48 183L39 132Z','@fur',I,2)
 b+=g(pin(1),0,83,.38)
 if mask&1:b=g(obj(1,8 if late else 1),76,194,'0.58 1.08',-9)+b
 if mask&8:b=g(sheath(late),-90,80,.5,52)+b
 if mask&4:
  b+=g(armor_shoulder(late),-59,85,.62)
  for d in [-1,1]:b+=g(p('M-19 -12L0 -40L17 -13L11 34L14 80L-10 88L-21 20Z','@iron',SK,2)+p('M-18 -10L1 8L15 -8M1 8V78',N,I,3)+screw(1,-11,4),d*39,346,1,-6*d)
 if mask&2:b+=g(obj(2,8 if late else 1),-65,215,.24)
 return b
def armor_shoulder(late):
 b=rep(lambda i:g(p('M-25 -30Q-6 3 27 -4L23 23L5 46L-9 30Z','@black',G,1.7)+screw(10,9,4),-37+17*i,-6+i*3),5)
 if late:b+=p('M-50 0Q-7 30 54 21L48 31Q-12 42 -49 9Z M-37 24Q-6 44 46 36L37 48Q-7 48 -36 33Z','@brass',K,1.5)
 return b
items=[]; rows=[]
def emit(i,name,context,body,pairs):
 fn='Plates/'+i+'.svg';(BASE/fn).write_text(svg(body))
 items.append((i,name,context,fn,pairs));return fn
equip=['','灰毛残披风','骨丝绞筒','黑铁棘肩与护胫','紫晶骨鞘']
bear=['','左肩   /   灰白兽毛与旧提花呢','右腰   /   盘绳铜筒与导线环','右肩与双膝   /   五片黑铁叠瓦','背部   /   长 0.90 H    ·    倾角 52°']
rooms=['','R3-23','R5-08','R4-07','R5-11']
drops=['','R3-23','R5-06','R4-07','R5-09']
testrooms=['','R3-24','R5-12','R4-23','R5-31']
def location(a,n):
 if n==5:return drops[a]
 if n==9:return testrooms[a]
 if n in (6,7,8):return rooms[a]
 if n==11:return 'R1-14 R1-13'
 return 'R1-14' if n in (1,4) else '多区'
owners=['','炉监巴顿','阿格尼丝院长','关防上尉菲奇','司簿执事奥斯瓦尔德']
beats=['制式','拆装','暗卯','剥离','坠损','改装','当地使用','重获','激活','组合','破障楔']
notes=[[],[
'左肩铁托托住兽毛，旧呢一直落至小腿。','三股导压银丝夹在两层提花毛呢中。','弧托内面有弹簧双舌，合拢时压住肩扣。','退卯后两舌外缩，洛克单手从领缘揪走披风。','兜风落进高位烟井，布面擦出焦痕。','巴顿用废铜丝把布钉入阀口，焦灰压死空腔。','法兰漏口靠它顶住三磅压力。拆下后整井停炉。','留住焦硬的黑边、断铜丝和洗不去的煤灰。','水平 2.6 H。灰影凝在起点 2.2 秒，回溯限 6 H。','与棱叠出 3.9 H 长掠，或配合重坠后回身。','扯下热布塞入裂口。松开左肩，零前摇凡身疾闪。'],[
'铜筒竖挂在右腰皮包外侧，细丝末端打小圆结。','涡卷盘、减压轴、6 H 芯筒和防缠导线环。','底盖背面是三爪卡簧，同频时三爪向轴心收缩。','腰带绳环脱扣，白线松出半股，铜筒从胯侧落下。','在石梁上撞凹，顺泥滩滑到断桥脚。','院长命人焊上单向铁棘轮，灰黑焊珠压住旋盖。','药篮绳与床架支丝同时受制，主骨丝锁住水门。','留下粗齿和焊圈。转动时现在能听见卡齿。','稳定牵引 5.5 H。蓄力 0.8 秒后咬死单向棘轮。','一次套住辉棱上拉 3.2 H，或从钉刃尾榫回收。','整轮绞进晶障。猫接管铃索拉扯与油罐快投。'],[
'右肩五片上翘棘甲，两胫各有独立的尖拱护膝。','皮衬、活动铆轴、背带和双膝弹性钢片各自承力。','展示第二片夹层的共振销，膝侧铰链也有一副。','肩片松垂，膝侧弹销脱出，逐件落在砖上。','棘尖缺了一角，胫甲着地处漆面大块擦脱。','菲奇加铆两道钟片，另以旧军装宽带束住护胫。','加重的右肩向下坠。上尉仍强行抬胸站直。','原五片外永久加两弧片，保留大帽热铆。','暗刺伸出 0.04 H。蓄力 0.5 秒壁弹 4.5 H。','重坠撞棱放大震波。或蹬墙两次，再借勾索续攀。','甲片重砸入底座，换轻身空战和龙背俯冲坠斩。'],[
'双翼鞘口、菱晶和第二开窗，双索笼包住暗紫芯。','内轨留给刃背阶刺，外扭笼承力，背环倾 52°。','鞘口与扭笼交点的两杆共轴，转动时一同脱环。','背挂失位，鞘尾沿左腿滑下，落到高廊地面。','擦过斜檐，外笼留下两条细缝，采光井内留划痕。','执事用两钳夹上灯臂，汞液与蜡垢留下双裂面。','灯头直照薄账，遮住隐墨的刮痕开始显出。','常备微光 2.5 H。暗银汞斑凝在鞘翼内面。','首程 6.5 H，转向续飞 4.5 H，棱停 5 秒。','钉刃借作临时镜。向披风残影投棱可引爆强闪。','任一顺位楔入 A4 当下熄紫。龙焰破雾，铁棘架刀。']]
def item_context(a,state):
 b=''
 if state==7:
  if a==1:b=wheel(0,0,123,18)+fl(-136,-36,272,72,'@fe',6)+g(obj(1,7),0,0,.55,-69)
  if a==2:b=rep(lambda j:ln(-120+j*60,-121,0,5,P,1.6),5)+g(obj(2,7),0,40,.56)+fl(-95,114,190,16)
  if a==3:b=g(torso(4),0,-118,.51)
  if a==4:b=p('M-98 120V-119H14L94 -37',N,B,10)+screw(-98,-118,9)+screw(14,-118,9)+g(obj(4,7),20,5,.77,47)+fl(-83,71,36,10,'@brass',2)+fl(69,-67,34,10,'@brass',2)
 elif state==8:b=g(torso(1<<(a-1)),0,-148,.588)
 elif state==10:b=g(torso([0,9,10,6,9][a]),0,-148,.588)
 elif state==11:
  b=p('M-117 -96L-18 -124L-43 -6L-4 32L-26 129H-119Z M113 -128L44 -110L6 -15L45 29L8 105L111 127Z','@black',I,2)+p('M-21 -118L-37 -11L-3 22L-20 127 M42 -104L14 -19L52 23L14 111',N,R,4)+g(obj(a,11),0,0,.65,(-30,10,26,2)[a-1])
 else:
  b=obj(a,state)
  if state==9:
   if a==1: b=g(obj(a,state),-52,0,.66,20,.28)+g(obj(a,state),33,0,.72,-43)
   if a==2: b=g(obj(a,state),-50,20,.72)+ln(-2,70,87,-85,P,2.5)+ci(93,-107,22,N,B,7)
  if state==5:b+=p('M-111 118L-125 133H-101M98 117L117 142L93 132Z',I,G,1.4)
 return b
def make_a():
 for a in range(1,5):
  for page,seq in enumerate(([1,2,3,4,5],[6,7,8,9,10,11])):
   code=f'A{a}-'+('I' if not page else 'II')
   phase=('行会制式与退卯','下城改装与终局')[page]
   context=(f'R1-14   /   剥离     →     {drops[a]}   /   落点' if not page else
            f'{rooms[a]}   /   {owners[a]}与回收    ·    {testrooms[a]}   /   试用    ·    R1-14 与 R1-13   /   楔入')
   body=frame(equip[a],code,bear[a],context,'RED CONTRACT    /    FITTINGS')
   pairs=[]
   for j,n in enumerate(seq):
    x=48+(j%3)*573;y=170+(j//3)*446
    body+=bigpanel(x,y,552,425)+sub(x+22,y+40,f'{n:02}   {beats[n-1]}',20,W)
    body+=g(item_context(a,n),x+275,y+192,.94,name=f'part-{a}-{n}')
    body+=para(x+24,y+374,notes[a][n-1],26,18,28,P)
    pairs.append((f'{n:02}  {beats[n-1]}',matrix_a[n-1][a]))
    rows.append(dict(id=f'A{a}.{n:02}',item=equip[a],stage=beats[n-1],room=location(a,n),notes=notes[a][n-1],spec=matrix_a[n-1][a],refs=refs,path=f'Plates/{code}.svg#part-{a}-{n}'))
   if not page:
    x,y=1194,616
    body+=bigpanel(x,y,552,425)+sub(x+22,y+40,'内壁校验    /    啮合与退出',20,W)+g(socket(a),x+135,y+200,1.32)+g(socket(a,True),x+405,y+200,1.32)+tx(x+135,y+339,'静止',18,G,fb,'middle')+tx(x+405,y+339,'共振',18,G,fb,'middle')+tx(x+23,y+395,'初代工印落在内壁盲区，佩戴时被接触面遮住。',18,P)
   emit(code,equip[a]+' · '+phase,context,body,pairs)
def make_b():
 labels=['原制式','护手前 0.22 H 断裂','临时卡箍','一箍合中段','沉砂筛取锋尖','双箍与退销','前刃出榫','钢缆复位','熄紫凡铁']
 captions=['1.35 H   /   攻距 1.85 H','0.67 H   /   主晶裂纹','0.67 H   /   攻距 0.95 H','1.02 H   /   攻距 1.40 H','0.33 H   /   四节背刺','1.35 H   /   两箍宽各 0.025 H','0.67 H   +   0.68 H','燕尾导槽   /   黄铜退销栓','1.35 H   /   黑铅瘤仍在']
 for page in range(3):
  code='B-'+str(page+1);name=['折断与临时修补','两段断晶归位','拔销、回收与熄灭'][page]
  body=frame(name,code,'紫晶骨刃太刀    /    同一投影尺','基准自柄尾向刀尖连续量取     ·     护手前缘 0.45 H     ·     第一断面 0.67 H     ·     第二断面 1.02 H','RED CONTRACT    /    BLADE')
  pairs=[]
  for j in range(3):
   y=174+j*292;n=page*3+j+1
   body+=bigpanel(48,y,1704,274)+sub(78,y+43,'B–%02d     '%n+labels[n-1],23,W)+tx(1720,y+42,captions[n-1],20,B,fb,'end')
   body+=ln(102,y+146,1696,y+146,I,1)+g(blade(n),102,y+146,.96,name=f'blade-{n}')
   for v in (0,450,670,1020,1350):
    body+=ln(102+v*.96,y+218,102+v*.96,y+228,G,1.5)+tx(102+v*.96,y+250,f'{v*.001:.2f}',16,G,fe,'middle')
   if n==5:body+=g(blade(4),102,y+146,.96,0,.17)+p(f'M{1080} {y+76}v40',N,B,2)
   if n in [2,3]:body+=g(fork(),1200,y+153,1.24) if n==2 else g(socket(3),1200,y+161,.95)
   if n not in (7,8):
    body+=g(gem(0,0,1.4,n==9) if n!=3 else pin(2),1611,y+151,2.35)
   pairs.append((labels[n-1],matrix_b[n-1][3]+' '+matrix_b[n-1][4]))
   rows.append(dict(id=f'B-{n:02}',item='紫晶骨刃太刀',stage=labels[n-1],room=['R1-14','R1-14','R2-02 R2-01','R3-09 R2-02','R5-13','R2-02','多区','多区','R1-14 R1-13'][n-1],notes=captions[n-1],spec=' '.join(matrix_b[n-1][2:]),refs=refs,path=f'Plates/{code}.svg#blade-{n}'))
  emit(code,name,'太刀 · 0.67 + 0.35 + 0.33 H',body,pairs)
def special():
 code='B-4'
 body=frame('退销、钢缆与骨鞘',code,'第一箍分离    /    第二箍随前刃','短箍总宽 0.025 H。图下为活动燕尾接口的原理放大，非额外刀节。','RED CONTRACT    /    BLADE')
 body+=bigpanel(48,166,1704,413)+g(blade(6),134,282,1.08)+g(sheath(True),620,449,1.08)+dim(620,554,1592,554,'0.90 H',G,18)+dim(134,554,620,554,'0.45 H',G,18)
 for i,x in enumerate((48,621,1194)):
  body+=bigpanel(x,600,553,434)+sub(x+25,643,['锁止   /   双斜面吃力','退销   /   细缆连接','回收   /   导槽对正'][i],22,W)
  dx=[0,103,40][i]
  tail=p('M-213 -34H-80L-24 -50V-15H-95V15H-24V50L-80 34H-213Z','@iron',K,2.5)+fl(-119,-49,33,98,'@black',2)+ci(-165,0,29,K,G,1.5)+rep(lambda j:ci(-165,0,8+3*j,N,G,1),7)
  tip=p('M-93 -13H-23V-44L168 -24V24L-23 44V13H-93Z','@iron',K,2.5)+g(p('M0 -21L165 -13V13L0 27Z','@crystal',K,1),-13)
  body+=g(tail+p('M-164 0H-52L96 0',N,G,3)+g(tip,dx,0)+g(p('M-61 -63H-39V24H-61Z','@brass',K,2)+fl(-69,-70,39,18,'@brass',2),0,-54 if i else 0),x+253,827,.94)
  body+=para(x+24,953,['拇指拨片沿护手内侧牵销，锁舌穿榫。薄黑铁箍限制两侧张口。','拇指退销接重劈。钢缆从后段鼓芯放出，第一箍留在残柄。','沿槽轴拉回。前刃入底才弹锁，接缝只迸短促冷白火星。'][i],26,18,29)
 emit(code,'退销、钢缆与骨鞘','R2-02 组装   /   B-06 至 B-08 跨区操作',body,[('接口','两道箍在刀背肋缝留出通行余量，鞘内双轨从两侧导正。')])
 code='P-1'
 body=frame('一线红蜡',code,'报丧领针     /     0.045 × 0.038 H','外框上收下展，内座倒梯。双背钩受力，石英感温管悬在两道筋内。','RED CONTRACT    /    THERMAL SEAL')
 names=['领口余温','十日微晶假死','柄针轻解背扣','东阀卷边','旧猎人的碎针']
 caps=['活蜡尚红。洛克的铁指停在领针前 0.05 H。','蜡丝几乎缩尽，仍留一小截暗红。','秘针插入小于 0.004 H 的孔，顶住背簧。','双钩卡进壳边，热蜡保持细红。领口从此空着。','石英管破裂，蜡已黑。每副遗骨对应一枚。']
 pairs=[]
 for i in range(5):
  x=48+343*i;body+=bigpanel(x,170,332,535)+sub(x+24,220,f'{i+1:02}   '+names[i],21,W)+g(pin(i+1),x+165,409 if i!=2 else 378,5.6)+para(x+25,605,caps[i],15,17,27)
  pairs.append((names[i],caps[i]));rows.append(dict(id=f'P-0{i+1}',item='报丧领针',stage=names[i],room=['R1-14','R2-01','R2-01','R2-01','R1-04 R1-06 R1-09'][i],notes=caps[i],spec='0.045 × 0.038 H',refs=refs,path='Plates/P-1.svg'))
 body+=bigpanel(48,730,1704,295)+sub(80,780,'接触面    /    左右夹持，中央悬空',23,W)+g(p('M-121 -42L-68 -25V28L-32 49H28L66 28V-24L119 -42',N,G,11)+p('M-58 -18V15L-29 40H28L58 15V-18',N,I,12)+box(-23,-22,46,48,SK,B,2)+ln(0,-16,0,19,R,4),408,897,1.65)+para(815,853,'实机一百像素身高时只给约四乘五像素的暗扣。近景中针尖沿背框底孔顶开止挡，双手平移金属框，避免挤碰感温管。移到阀上后先放钩，再抽针。',36,22,38)
 emit(code,'报丧领针','R1-14   /   R2-01   /   R1-04 · 06 · 09',body,pairs)
 code='P-2';body=frame('同一次校音',code,'初代退卯音叉    /    全长 0.26 H','原厂暗卯在同一声中同时退开，洛克随后逐件剥离。再遇时四件契具与双箍都已失谐。','RED CONTRACT    /    TUNING FORK')
 pairs=[]
 for n in range(2):
  y=171+n*441
  body+=bigpanel(48,y,1704,419)+sub(78,y+50,('开场    /    退卯','重返    /    叉肩微裂')[n],24,W)+g(fork(n),588,y+234,3.27)+dim(163,y+387,1013,y+387,'0.26 H',G,17)+g(socket(1,not n),1389,y+193,1.49)
  note=['冷锻双股与黄铜校音环。敲护手铁棱，环在原刻度，双舌退出。','同样的拨环位置，叉肩开裂，双舌仍咬死。洛克停顿半秒。'][n]
  body+=para(1107,y+340,note,29,18,28)
  pairs.append((['开场','终局'][n],note));rows.append(dict(id=f'F-0{n+1}',item='初代退卯音叉',stage=['开场','终局'][n],room='R1-14',notes=note,spec='双股高碳钢 · 黄铜校音环 · 0.26 H',refs=refs,path='Plates/P-2.svg'))
 emit(code,'初代退卯音叉','洛克   /   R1-14',body,pairs)
if __name__=='__main__':
 make_a();make_b();special()
 from rig import deliver
 deliver(emit,BASE)
 writecsv(BASE/'gear.csv',rows)
 make_index(BASE/'index.html','圣钟城　契具与骨刃',items,'gear.csv')
 # Preserve the standalone SVG/CSV workflow without requiring Cairo.
 if '--pdf' in __import__('sys').argv:
  from render import execute
  execute([str(BASE/item[3]) for item in items],str(BASE/'Atlas.pdf'),1100)
 print(len(items),len(rows))
