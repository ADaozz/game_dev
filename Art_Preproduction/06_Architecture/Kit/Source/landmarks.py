"""Site-specific cuts. X increases to the east. Each function emits the same four working groups."""
from elevations import *
import elevations as site
from kiln import cool

def register(z):
 global dark,base,skin,lip,ore,stain
 dark,base,skin,lip,ore,stain=PAL[z]
 return site.init(z)
def dowel(x,y,k):
 return g(p('M-21 -5H21L16 10H-16Z','@rail',SK,2)+mold(-29,9,58,6,'@plate',3)+beam(-21,-4,-21,-23,6)+beam(21,-4,21,-23,6)+stud(0,4,4),x,y,k)
def pan(x,y,k):
 # Only the platform inside X ±2.25 moves. Engraved rings cover the plate.
 return g(box(-85.5,0,171,19,'@masonry',SK,1.1)+mold(-85.5,16,171,7,'@rail',13)+
          rep(lambda j:beam(-75+j*37.5,21,-56+j*28,42,7,'@plate',2),5)+mold(-65,41,130,10,'@plate',9)+
          el(0,0,85.5,7.2,'@block',SK,1)+el(0,0,79,6.5,N,B,1.4)+el(0,0,60,4.5,N,K,1)+el(0,0,34,2.7,N,B,1.1)+
          rep(lambda j:ln(-79+j*26,1,-78+j*26,17,dark,.8),7),x,y,k/38)
def receiving():
 # R1-01 viewed north from the south edge. The broken carriage is on the east arm X+25, outside this view.
 a=rough(-20,255,296,272,6)+rough(927,273,316,260,6)
 a+=piers(101,118,119,372,4,3)+piers(1119,108,110,385,4,3)
 a+=pierfar(158,141,93,249)+pierfar(969,180,89,209)
 for x in [0,1200]:
  side=post(185,49,27,304)+beam(84,68,304,59,26)+beam(186,160,291,61,15)+chain(90,71,133,.65)+chain(295,66,104,.65)
  side+=beam(88,204,165,287,9)+beam(293,166,246,279,9)+cord(91,205,263,238,62,I,1.6)
  a+=mirror(side,x) if x else side
 b=piers(279,336,78,218,1,4)+piers(921,336,78,218,1,4)
 b+=truss(40,382,354,77,5,False)+truss(806,382,354,77,5,False)
 for x in [0,1200]:
  side=post(433,349,16,201)+beam(416,364,306,479,14,'@plate',6)+beam(316,456,411,456,14)+beam(336,469,412,527,14)
  side+=mold(400,358,45,29,'@plate',4)+mold(408,396,34,12,'@tin',3)+wheel(425,432,17,7)
  b+=mirror(side,x) if x else side
 c=floor(24,348,425)+floor(751,348,425)+pan(600,348,67)
 b+=post(600,444,18,121,'@rail',3)+mold(575,461,50,23,'@tin',4)
 # Flanking guide shoes ride on the skirt. No transom spans the well.
 c+=rep(lambda j:post(471+j*258,431,17,124,'@rail',3)+mold(454+j*258,449,50,23,'@tin',4),2)
 d=rail(34,348,185,43,5,True)+rail(995,348,174,43,5,True)+figure(329,348,67)
 d+=dim(449.25,270,750.75,270,'4.50 H',W,16)+p('M449.25 278V337M750.75 278V337',N,G,1)
 d+=dim(583,513,583,462,'',L,14)+tx(600,502,'+136 H',16,L,fe)
 return [a,b,c,d]

def crown():
 # R1-14 X0 Y136 Z8. A divided north truss bears the three pairs of anchor plates via its transverse beams.
 a=rough(43,456,1114,144,26)+spine(470.23,28,87,434,-1)+spine(715.43,121,83,341,1)
 a+=piers(353,258,74,210,0,3)+piers(849,260,72,207,0,3)
 a+=flag(344,305,.75)+hollow(820,294,56,160,8,'@glass')
 a+=rep(lambda j:cord(445,28+j*8,739.5,121+j*7,88+9*j,H if j else I,1.7),2)
 b=truss(352,214,496,27,8,False)+post(352,229,16,65)+post(848,229,16,65)
 for X in (352,848):
  side=beam(352,268,419,215,13)+beam(352,294,410,241,12)
  side+=beam(352,242,449,331,9)+beam(445,66,550,212,6) if X==352 else beam(352,242,455,331,9)+beam(460.5,154,550,212,6)
  b+=side if X==352 else mirror(side,1200)
 b+=truss(215,492,768,30,10,False)
 for X in (562.8,600,637.2):
  b+=mold(X-10,205,20,41,'@rail',3)
  # One square-link suspension per pair of sloping tie rods; two clevis cheeks share the bottom pin.
  b+=g(use('link',0,0)+use('link',0,28),X,237,.47,name='chain-'+str(round(X)))
  for sign in (-1,1):
   b+=beam(X+sign*14.7,239.2,X+sign*5.0,265.77,3.4,'@rail',1)
   b+=beam(X+sign*5.0,260.7,X+sign*5.0,266.8,4.5,'@tin',1)
  b+=beam(X-8,262.77,X+8,262.77,3.6,'@tin',2)
 b+=g(markplate(0,0,.57,lip),600,231)
 # Four elbowed supply lines. Their drilled flanges are on the rock, never on the receiver at Z0.
 for j in range(4):
  # Canonical westward run and four cold gates. Vertical stubs continue below the cut.
  x=476-j*15.4;y=473+j*15
  b+=g(conduit([(592+j*5.0,449),(574-j*12,y),(x,y),(x,586)],12.4,'@tin',1)+mold(x-10,y+10,20,5,'@plate',3),name='pipe-'+str(j+1))
 c=floor(174,462,853,15)+rail(186,462,118,18,4)+rail(885,462,127,18,4)
 c+=stairs(174,462,3,22,11,True)+stairs(1027,462,3,22,11)
 for x in (-10.8,-4.25,4.25,10.8):c+=dowel(600+x*15.5,456,.35)
 # Full-scale shell 6.8 x 11, local floor at 462. The valve occupies Y0..1.8.
 body='M-52.7 0H52.7V72Q52.7 104 24 143L13.95 159V170.5H-13.95V159L-24 143Q-52.7 104 -52.7 72Z'
 v=p(body,'@tin',SK,2)+g(p(body,'@tone0',N),alpha=.32)
 for j in range(-4,5):
  v+=p(f'M{j*11.8} 5V70Q{j*11.8} 106 {j*5.3} 137L{j*3.1} 157',N,base,2)
 for y,w in [(2,111),(27,110),(73,112),(86,110),(114,90),(140,58),(155,36)]:v+=mold(-w/2,y,w,6,'@plate',max(3,int(w/13)))
 v+=mold(-13.95,170.5,27.9,27.9,'@rail',4)+wheel(0,184.45,13.95,8,False)
 v+=rail(-59,85,118,13,10)+mold(-61,84,122,5,'@rail',6)+wear(-42,35,84,35,20,stain)
 v+=conduit([(39,35),(63,35),(63,84),(48,99)],6,'@rail',1)+markplate(0,54,.81,ore)
 d=g(v,600,263.6)
 for x,h in [(-10,6.8),(-3.72,9.2),(3.72,9.2),(10,6.8)]:
  X=600+x*15.5;Y=462-h*15.5
  d+=chain(X,243,Y-253,.32)+hook(X,Y-10.78,.22)
 d+=figure(491.5,462,15.5)+dim(352,180,848,180,'32 H',W,15)+dim(256,462,256,28,'28 H',L,14)
 d+=dim(943,462,943,121,'22 H',L,14)+dim(683,434.1,683,263.6,'11 H',W,13)
 return [a,b,c,d]
def ends(s,y):
 # The loose chains end at Y5.8,4.9,6.2. All three lie BEHIND the 5.20 bore.
 out=''
 for x,h in [(-2.1,5.8),(-.4,4.9),(2.2,6.2)]:
  X=600+x*s;stop=y-h*s;length=(8.54-h)*s;k=length/(28*5+5)
  out+=beam(X,y-8.57*s,X,y-8.26*s,7)+g(rep(lambda j:use('link',0,28*j),5),X,stop-length,k)+stud(X,y-8.54*s,3.7)
 return out
def nave():
 a=stones(175,97,848,326,1,True,37)+mold(192,84,823,15,'@block',0)
 a+=p('M391 165Q431 118 499 136L558 174V417H388Z M640 174L722 137Q781 128 819 165V417H640Z','@masonry',K,2)
 a+=rep(lambda j:ln(591+j*9,108,591+j*9,287,dark,3.1)+ln(593+j*9,108,593+j*9,287,lip,.87),3)
 a+=p('M577 289H623L614 306H586Z','@block',dark,1.3)+wear(399,157,401,212,34)
 a+=hollow(834,274,95,149,12,'@glass',False)+p('M881 408H915Q909 382 902 386L898 379L895 389Q883 388 881 408Z','@candles',K,1.5)
 # Load goes through the two halves, never across the crown gap.
 b=''
 for x in (0,1200):
  side=piers(260,163,43,265,1,4)+piers(384,150,34,274,1,4)
  side+=p('M110 278Q203 60 501.2 81L492 91L501.2 96.2Q300 120 280 282Z','@bond4',K,1.9)
  side+=p('M192 251Q269 91 495 89M225 260Q292 97 490 92',N,dark,7)
  side+=p('M192 248Q269 88 495 86M225 257Q292 94 490 89',N,skin,2)
  side+=rib(258,186,142,76)+rib(386,125,155,77)
  side+=truss(257,454,207,42,4,False)+post(450,444,15,104)+beam(448,491,491,453,13,'@plate',4)
  b+=mirror(side,x) if x else side
 b+=post(486,101,11,44)+hook(486,145,.625)
 # Floor reads as a worn altar. Only contact and support joints are sectioned.
 c=floor(258,423,256.5,14)+floor(685.5,423,421,14)+pan(600,423,38)+stairs(258,423,8,24,14,True)
 c+=mold(455.6,423,49.4,5,'@rail',3)+post(706.4,406,9,17)+wheel(706.4,408,7,4)
 c+=rep(lambda j:post(802+j*6,294,4,127,'@rail',2),4)+mold(801.4,294,22.8,6,'@plate',2)+mold(801.4,363,22.8,8,'@rail',2)
 c+=post(900.2,368,7,54)+mold(888,387,22,7,'@tin',2)
 c+=organ(277,423,93,257.3)+organ(937,423,94,257.3)+vent(356.8,412,.32)
 # Clockmaker's vacant work bench, three nested crockery bowls. No post-loss brazier.
 d=ends(38,423)+mold(289,390,51,6,'@bark',4)+post(294,396,6,27,'@bark',2)+post(334,396,6,27,'@bark',2)
 d+=wheel(313,381,9,6)+use('lamp',330,384,.28)+figure(443.44,423,38)
 for j in range(3):
  d+=g(p('M-7 -5H7L4 0H-4Z','@block',K,1)+el(0,-5,7,1.4,'@bone',SK,.8),425.2,423-j*1.38,.38)
 d+=dim(514.5,509,685.5,509,'4.50 H',L,14)+dim(501.2,51,698.8,51,'5.20 H',W,15)
 d+=dim(1139,423,1139,96.2,'8.60 H',L,14)+p('M501.2 55V80M698.8 55V80',N,L,1)
 return [a,b,c,d]

def roofcut():
 # R2-16. Same rear chains, Z≥+2.7, same 5.20 H crown.
 a,b,c,d=site.seat('2C')
 # Northern rim seen through the open front cut. Same rear supports as in the nave.
 a+=mold(440,206.2,320,10,'@plate',13)+mold(442,205.1,316,4,'@block',0)
 b+=beam(410,208,440,162,14,'@block',2)+mold(391,164,50,19,'@block',0)
 d=ends(36,523.6)+figure(469,188,36)
 # Drip nose at X−4, Y10, Z4. One red tassel secured to left cheek.
 d+=g(p('M-76 33L-68 -20L-48 -23L-37 -33L-24 -21L-14 -4L1 0L-14 6L-31 2L-46 20L-44 32Z','@block',SK,2)+
      p('M-56 -10L-39 -15L-35 -8L-26 -4M-39 -27L-50 -13M-24 -8L-15 0',N,dark,2)+ci(-31,-12,2.6,K,skin,.6)+
      p('M-35 -7Q-28 11 -43 27L-38 25L-45 38L-31 30L-29 -8Z',R,K,1)+stud(-32,-8,2.8),456,163.6,.79)
 d+=dim(506.4,139,693.6,139,'5.20 H',W,15)
 return [a,b,c,d]

def crossing():
 # R2-10 and R4-01 / 02. Everything below the rail has independent connections to the piers.
 a=rough(0,315,263,225,7)+rough(925,287,293,246,6)+stones(75,45,132,200,1,True,8)
 a+=hollow(117,73,64,160,8,'@glass',True)+p('M127 106L144 128L134 147L158 157L174 134L152 143L160 125L136 113Z',K,N)
 a+=stones(970,61,191,171,0)+glass(975,118,51,93,False,4,True)+mold(956,53,223,20,'@block',3)
 b=piers(225,215,90,342,1,4)+piers(1007,233,113,337,4,4)+post(946.86,-30,19,212)
 b+=mold(185,211,131,26,'@rail',8)+mold(886,212,186,32,'@rail',9)+bracket(231,243,91,84)+bracket(998,244,121,78,True)
 # Six short hangers bolt to the rear cradle. The ladder can remain down throughout a lift.
 b+=beam(275.7,345.1,926.65,345.1,10,'@plate',14)+truss(275.7,435,650.95,29,10,False)
 b+=rep(lambda j:beam(275.7+j*650.95/5,345.1,275.7+j*650.95/5,429,8,'@rail',3),6)
 b+=ladder(261,238,188,29)+ladder(912,238,188,29)
 b+=beam(214,384,310,345,15)+beam(907,345,1025,389,14)
 c=floor(22,237,296,14)+floor(882,237,305,14)
 b+=g(mold(272,425,661,8,'@rail',23)+rail(287,425,628,29,10,True),name='fixed-catwalk')
 c+=g(hook(643,345,.51)+hook(806,345,.51),name='service-eyes')
 c+=p('M318 237H882V295.28L318 263.79Z','@sleeve',SK,1.1)
 for j in range(12):
  a1=318+j*47;h=26.79+j*2.624
  c+=beam(a1,237+h,a1+23.5,244,8)+beam(a1+23.5,244,a1+47,237+h+2.624,8)
  c+=studplate(a1,237+h,.34)
 c+=beam(318,263.79,882,295.28,10,'@plate',15)+mold(318,237,564,10,'@rail',26)
 c+=wheel(882,237,22,8)+mold(283,259,39,9,'@tin',4)+rail(376,237,466,35,13,True)
 # West fastening and east guide are two measured points on one unbowed line.
 d=ln(344.32,236.06,946.86,-357.55,dark,4.5)+ln(344.32,236.06,946.86,-357.55,ore,1.9)+stud(344.32,236.06,5.3)
 d+=figure(459,237,47)+post(952.5,136,13,98,'@bark',3)
 d+=box(940,151,25,39,'@bone',K,1)+rep(lambda j:ln(944,158+j*4,961,158+j*4,base,.87),5)
 d+=g(p('M-8 -5H0L4 1L10 2V6H-9Z','@bark',SK,1)+p('M-10 5H11',N,H,1),952.5,199.4,1)
 d+=dim(318,318,882,318,'12 H',W,15)+dim(1117,425,1117,237,'4 H',L,14)
 return [a,b,c,d]

def drawing(i):
 # Subdivision front elevations. The five survey corrections supersede preliminary massing.
 overrides={'1A':receiving,'1B':crown,'2A':nave,'2C':roofcut,'4A':crossing}
 if i in overrides:return overrides[i]()
 return {'2':seat,'3':market,'4':works,'5':waterbank,'6':foundry,'7':cool}[i[0]](i)

