"""分区的侧剖面可见构件。由同一房门槛与标高派生。"""
from temple import section,human
from world import *
def local(p,k):
    def step(x,y,w,c=paper,th=.28):
        p.rect(x,y-th,w,th,mesh,c,.089)
        for j in [-1,1]:
            xx=x+w/2+j*w*.38
            p.line(xx,y-th,xx-j*.68,y-.93,lead,.092)
    def channel(a,b,c,d,z=teal):
        p.lines([(a,b),(a,d),(c,d)],z,.16)
        p.cir(a,d,.19,ink,z,.1)
    def rails(x,y,z,width=2.3):
        for d in (-width/2,width/2):
            p.rect(x+d-.13,y,.26,z-y,mesh,fog,.055)
            for j in range(int((z-y)*2)):p.cir(x+d,y+j*.5+.21,.065,brass)
    def stack(x,y):
        p.rect(x,y,1.55,3.64,ink,paper,.071)
        for i in range(5):
            p.rect(x+.06,y+i*.61+.2,1.42,.42,mesh,brass,.039)
            p.line(x+.57,y+i*.61+.47,x+.98,y+i*.61+.47,brass,.045)
    if k=='1A':
        for x,y in ((-18,136),(-16,137),(16,136)):
            p.poly([(x-1,y),(x-.33,y+.45),(x,y+2.01),(x+.44,y+.3),(x+1.38,y)],slate,brass,.09)
            p.line(x-1.7,y+1.32,x+1.84,y+.64,fog,.1)
        step(-19,134,3.2);step(11.5,134,4.16)
    elif k=='1B':
        for x in (-12,-8,8,12):
            p.rect(x-.29,136,.58,3.18,ink,gold,.092);p.cir(x,138.68,.22,ink,teal,.08)
        for x in range(6,10):wheel(p,x,134.6,.36,brass)
        step(4,134,7)
    elif k=='2A':
        section(p)
    elif k=='2B':
        p.line(-6.4,.42,-6.4,.05,teal,.09)
        p.lines([(-6.4,0),(-7,0),(-7,-2),(-9,-2),(-9,-6),(-8,-6),(-8,-8),(-6,-8)],brass,.1)
        step(-10,-2,5);step(-10,-6,3);step(-9,-8,4)
        p.path('M-9.85 -1.3 H-7.8 L-8 -1.72 H-9.6 Z',teal,paper,.049)
        for j in range(9):p.line(-9,-2-j*.42,-8.7,-2-j*.42,paper,.076)
    elif k=='2C':
        for sign in (-1,1):
            p.lines([(sign*2.6,9),(sign*4.74,10),(sign*6.96,10.83),(sign*9,11.96)],brass,.12)
            p.line(sign*2.6,9,sign*2.6,8.55,paper,.088)
        p.poly([(-5,10.31),(-4.28,10.82),(-3.83,10.62),(-3.4,10.12),(-4,10),(-4.8,9.96)],mesh,paper,.09)
        p.line(-3.84,10,-3.74,8.5,red,.11)
    elif k=='2D':
        rails(-7,10.9,17.2,2.7);wheel(p,-7,15,1.04)
        p.line(-9,9,-9,3,paper,.11)
        p.line(-7.6,15,-6.81,15.77,jade,.13)
        p.lines([(-8.63,14.96),(-7.36,15.32),(-7.01,17.09)],gold,.094,'.15 .13')
        p.line(-10.15,9,-9,9,paper,.2)
    elif k=='3A':
        for x,y,w in [(-79,-16,7),(-71,-14,7),(-69,-16,9),(-64,-18,4),(-59,-10,7),(-54,-14,8),(-52,-16,6),(-48,-14,5),(-39,-12,5),(-32,-8,7)]:step(x,y,w)
        p.line(-71,-11,-65,-11,brass,.16)
        p.rect(-68.8,-13.49,2.6,.088,lead,paper,.062)
        p.line(-68.3,-13.98,-68.3,-13.49,fog,.082);p.line(-66.7,-13.98,-66.7,-13.49,fog,.082)
    elif k=='3B':
        step(-65,-14,12);step(-60,-17,6);step(-65,-11,8)
        for i in range(4):stack(-64+i*1.73,-14)
        p.rect(-58.27,-14,.42,.42,ink,brass,.06)
        p.line(-60,-14,-60,-22,brass,.12,'0.32 .14')
    elif k=='3C':
        step(-43,-25,10);step(-40,-26,3);step(-32.5,-26,4.5);step(-34,-22,6);step(-31,-20,5)
        p.line(-39.1,-25,-39.1,-20,brass,.19)
        p.rect(-35.14,-26.96,.6,2.35,mesh,paper,.08)
        p.lines([(-37,-26),(-37,-28),(-32.5,-28),(-32.5,-26)],fog,.12)
    elif k=='3D':
        p.lines([(-65,-15),(-55,-15),(-51,-8),(-45,2),(-39,9),(-30,16)],paper,.18)
        p.lines([(-65,-16),(-55,-16),(-51,-9),(-45,1),(-39,8),(-30,15)],brass,.12)
        for x,y in [(-54,-15),(-45,2),(-30,16)]:p.line(x,y,x,y+1.55,teal,.17)
    elif k=='4A':
        for x in [18.5,21,23.5]:
            chain(p,x,-3.85,-1.23,.25)
        step(21,-4,5);step(32,-8,8)
        p.line(14,0,15,-4,fog,.17)
        p.line(33,2,35,1.3,brass,.11)
        wheel(p,35,1.4,.81)
    elif k=='4B':
        step(42,0,18)
        for i in range(6):
            p.line(-.5+47+i*.56,.05,46.6+i*.56,1.64,fog,.064)
        rails(58,-6,.02,3.2);step(56,-6,4.3)
        p.rect(56.43,-1.55,3.13,.17,lead,brass,.049)
        p.rect(56.43,-6,3.13,.23,slate,brass,.08)
        p.rect(43.38,.41,1.04,1.25,mesh,paper,.049)
    elif k=='4C':
        for x,y,w in ((46,-5,3.2),(48,-9,2.01),(58,-7,2.64),(66,-7,1.81)):
            step(x-w,y,2*w)
            p.path(f'M{x-w*.76} {y} Q{x-w*.45} {y+1.2} {x-w*.34} {y+2.48} H{x+w*.34} Q{x+w*.47} {y+1.2} {x+w*.76} {y}Z',mesh,brass,.096)
        p.line(66,-7,66,-18,teal,.09)
    elif k=='4D':
        truss(p,32,2,43,4,1.05)
        truss(p,43,4,54,3,.99)
        truss(p,54,3,65,2,.87)
        truss(p,65,2,70,0,.9)
        truss(p,70,0,74,-1,1)
        truss(p,74,-1,86,-2,1)
        truss(p,75,-10,79,-6,1)
        p.line(79,-6,86,-2,paper,.17)
    elif k=='4E':
        truss(p,30,15,46,6,1.18,brass);truss(p,19,15,36,15,1.36,gold)
        chain(p,47.39,6,10,.33,red);chain(p,48.28,6,10,.33,red)
        wheel(p,30,15,.85)
    elif k=='5A':
        step(-41,-26,10);step(-34,-29,9)
        for x in [-38,-36.4,-34.8]:
            p.rect(x-.55,-25.69,1.11,.122,slate,paper,.054)
            for j in (-1,1):p.line(x+j*.54,-25.7,x+j*.54,-25.21,paper,.056)
            p.line(x,-25.65,-29,-23.86,gold,.047)
        p.line(-43,-30,-25,-30,teal,.17,'.55 .43')
    elif k=='5B':
        step(-57,-19,5);step(-51,-21,14);step(-49,-23,11)
        for i in range(4):stack(-50+i*1.83,-21)
        p.circle=p.cir
        p.circle(-41,-19.6,.34,ink,brass,.082)
        p.lines([(-41,-19.23),(-41,-18.5),(-40.33,-18.5),(-40.33,-21)],brass,.14)
        p.line(-42,-21,-37,-22.4,teal,.089,'.21 .1')
        p.line(-38.33,-22.1,-37.62,-21.39,paper,.12)
    elif k=='5C':
        for i in range(3):
            x=13+i*4.32;chain(p,x,-25.68,-22.87,.35,brass);p.cir(x,-25.88,.25,ink,gold,.14)
        step(10,-30,16)
        p.lines([(-23,-42),(-14,-49),(-13,-49)],teal,.25)
        for x,y in [(-11,-40),(-4,-39),(6,-37),(-22,-38)]:step(x-3,y,6)
    elif k=='5D':
        wheel(p,5,-27,2.7,teal);step(3,-30,8);step(15,-22,10);step(21,-19,6)
        p.rect(25,-27,2,6,'url(#iron)',teal,.2)
        p.lines([(26,-23),(17,-23),(12,-27),(6,-27),(8,-44)],teal,.21)
    elif k=='5E':
        for j in (-1,1):
            p.line(j*1.6,-12,j*1.6,-4,paper,.17)
        rails(5,-44,-22,3.0)
        for x,y,w in [(4,-28,4.3),(2,-15,4),(-3,-5.8,4.6)]:step(x,y,w)
    elif k=='6A':
        for x,y,w in [(-34,-49,6),(-28,-53,6),(-22,-54,7),(-15,-47,5)]:step(x,y,w)
        p.rect(-33,-54,17,5.2,'url(#wave)',teal,.08,.71)
        p.line(-33,-48.78,-16,-48.78,jade,.14)
        wheel(p,-13,-46,1.05)
        p.lines([(-25,-53),(-22,-46),(-13,-46)],fog,.13,'.31 .26')
    elif k=='6B':
        step(22,-46,5);step(11,-51,22);step(27,-50,14)
        p.line(27.5,-50,49,-28.5,gold,.21)
        wheel(p,27,-52,.86);wheel(p,23,-46,.68)
        p.line(23,-46,39.3,-31.2,teal,.14)
    elif k=='6C':
        step(-6,-59,12);step(-4,-54.5,3)
        for x in (-2.75,2.75):p.rect(x-.55,-59,1.1,.2,brass,gold,.077)
        p.line(0,-54.5,0,-59,jade,.11,'.35 .24')
        p.rect(-.96,-59,1.92,.3,lead,brass,.09)
        wheel(p,-6,-55,.97)
    elif k=='6D':
        rails(17,-76,-68,3.2)
        step(12,-68,3.8);step(18.2,-68,5.25);step(14,-63.5,2)
        p.rect(15.8,-68.2,2.4,.2,slate,gold,.09)
        p.line(17,-63.5,17,-68,teal,.098,'.25 .19')
    elif k=='7A':
        p.lines([(-14,-70),(-8,-75),(-3,-78),(8,-81),(17,-82),(25,-81)],fog,.16)
        p.cir(17,-81.15,5.2,'none',jade,.09)
        p.line(17,-82,17,-76,brass,.12,'.55 .27')
        p.lines([(10.2,-83),(10.2,-82.5),(11.6,-82.5),(11.6,-83)],paper,.14)
    elif k=='7B':
        for q,r in [((27,-84),(33,-80)),((33,-80),(41,-78)),((41,-78),(50,-71))]:truss(p,*q,*r,.68,teal)
    elif k=='7C':
        p.lines([(23,-87),(10,-88),(-8,-89),(-20,-91),(-30,-90),(-41,-91),(-42,-92)],fog,.15)
        p.lines([(-42,-92),(-34,-94),(-23,-95),(-12,-94)],teal,.19)
        p.path('M-42 -88 l8 2 l7 -2 l8 2 l6 -1.2','none',lead,.23)
    elif k=='7D':
        step(-15,-94,4.6);step(-4.6,-94,5)
        p.line(-10.4,-94,-4.6,-94,jade,.15,'.29 .18')
        p.cir(-7.5,-93.75,3,'none',teal,.096)
        p.path('M-14 -90.05 Q-11 -90.63 -7 -90.5 Q-3 -90.53 -2 -90.09','none',fog,.43)
        p.lines([(-4,-94),(0,-99),(-14,-97),(-28,-94),(-44,-91)],fog,.13)
    elif k=='7E':
        rails(-60,-86,-14,2.4)
        step(-63,-14,5.8)
        for x in (-61.18,-58.9):p.line(x,-86,x,-14,paper,.164)
        for j in range(71):p.line(-61,-85+j,-59,-85+j,brass,.092)
        p.lines([(-54,-86),(-60,-86),(-60,-14)],gold,.21)
        p.line(-54,-86,-54,-79,brass,.21,'.71 .31')
        for j in range(3):stack(-63+1.7*j,-14)
