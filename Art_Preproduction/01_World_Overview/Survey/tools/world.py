from plate import *
def terrace(p,x,y,w,h,rng):
    p.rect(x,y,w,h,'url(#stone)',fog,.1)
    p.poly([(x-.4,y+h),(x+w*.2,y+h+1.35),(x+w*.72,y+h+1.35),(x+w+.4,y+h)],lead,fog,.09)
    p.line(x-.5,y+h,x+w+.55,y+h,paper,.13)
    p.line(x-.6,y,x+w+.6,y,paper,.14)
    for i in range(1,int(w/1.4)+1):
        u=x+(w/(int(w/1.4)+1))*i-.3
        p.rect(u,y+.9,.62,h-1.55,gold if rng.random()<.24 else pitch,fog,.07)
        p.line(u+.31,y+.9,u+.31,y+h-.65,lead,.05)
    if rng.random()<.72:p.rect(x+.48,y+h+.2,.62,rng.uniform(1.35,3.2),mesh,fog,.11)
def ground(p):
    rng=random.Random(304)
    # 北孤峰退后。南轴空井跨在主拱上。
    profile=[(-33,-16),(-32,7),(-24,9),(-23,28),(-20,34),(-19,50),(-16.7,58),(-16,83),(-13,95),(-14,103),(-11,116),(-11,131),(10,131),(12,117),(11,106),(15,93),(13.6,83),(19,70),(19.7,53),(24,41),(26,22),(31,10),(34,-21)]
    p.poly(profile,'url(#stone)',lead,.19)
    for i in range(31):
        x=rng.uniform(-10,10);z=x*rng.uniform(1.6,2.52)
        p.lines([(x,131),(x*.96,115),(x*1.19+rng.uniform(-1,1),96),(x*1.23,75),(x*1.56+rng.uniform(-1,1),57),(z,28),(z*1.06,4)],lead,rng.uniform(.04,.2),'',.48)
    for sign in (-1,1):
        p.begin(f'transform="scale({sign} 1)"')
        pts=[(93,-107),(93,85),(88,81),(87,63),(82,60),(81,48),(75,41),(74,27),(70,23),(63,2),(59,-6),(52,-17),(48,-32),(45,-45),(36,-56),(30,-71),(22,-85),(27,-107)]
        p.poly(pts,'url(#stone)',lead,.2)
        for i in range(36):
            x=rng.uniform(67,92);y=rng.uniform(0,54)+(x-78)*1.9
            p.lines([(x,y),(x-.5,y-7),(x-2,y-10),(x-4,y-rng.uniform(16,30))],lead,rng.uniform(.04,.15),'',.65)
        p.end()
    p.poly([(-92,-20),(-76,-9),(-46,-12),(-26,-23),(-15,-14),(14,-12),(31,-22),(55,-1),(92,5),(92,-107),(-92,-107)],'url(#shaft)',lead,.2)
    for i in range(50):
        y=rng.uniform(-105,-40);x=rng.uniform(-90,81)
        p.lines([(x,y),(x+5,y+.8),(x+14,y-.45),(x+19,y+.6)],lead,.07,'',.6)
def town(p):
    rng=random.Random(310)
    for s in range(9):
        start=-84+s*.5;y=-17+s*4.1;end=-45-max(0,s-3)*4.5
        if s==4:end=-45
        x=start
        while x<end-3:
            w=min(end-x,rng.uniform(4.6,8))
            terrace(p,x,y,w-.2,3.12,rng)
            x+=w
        p.lines([(x-1,y),(x+1,y-.1),(x-3,y-3.6)],paper,.1)
    p.path('M-66 4 q5 -3 11 0 M-58 -5 q7 -3 11 0','none',paper,.1)
    for a in (-60,-58,-56.5):p.rect(a,1.5,.98,1.38,paper,ink,.09)
    truss(p,-49,-14,-28,-8,1.3);truss(p,-28,-8,-13,0,1.45)
    truss(p,-51,-3,-41,4,1.1,fog);truss(p,-41,4,-30,16,1.25,paper)
    p.rect(-31.22,14.6,2.5,1.4,mesh,paper,.12)
    p.line(-30,16,-30,19.5,brass,.17);p.poly([(-30,19.5),(-28,19),(-30,18.7)],rust,red,.09)
    for j in (0,1,2):
        x=-43+j*2.2;t=9-j*1.65
        p.rect(x,-26,1.7,26+t,'url(#iron)',fog,.13)
        p.rect(x-.2,t-.52,2.1,.56,mesh,paper,.1)
        p.lines([(x+.22,-26),(x+.22,-35),(-23+j,-43),(-20+j,-52),(-10,-57)],brass,.23)
    wheel(p,-39,-23,2.45)
def foundation(p):
    for sign in (-1,1):
        p.begin(f'transform="scale({sign} 1)"')
        p.path('M1.9 -1.2 Q13 -1.4 14.1 -14 V-17 H17 V-1 L14 0 H2 Z',mesh,paper,.22)
        for i in range(1,7):
            a=i*pi/15
            p.line(1.8+12.2*sin(a),-14+12.3*cos(a),1.8+12.85*sin(a),-14+12.95*cos(a),fog,.09)
        tower(p,15.65,-27,2.4,13.2,fog)
        p.end()
    for i in (-1,0,1):
        x=i*1.3
        p.rect(x-.46,-44,.92,37.8,'url(#iron)',brass,.14)
        p.rect(x-.56,-43.75,1.12,12.8,mesh,gold,.14)
        p.line(x-.23,-30.9,x-.23,-6.1,gold,.09)
        wheel(p,x,-5.92,.55)
        p.line(x-.19,-5.4,x-.19,-1.2,brass,.13)
        p.line(x+.19,-5.4,x+.19,-1.2,brass,.13)
        p.line(-2.19,-40+i*.66,2.2,-40+i*.66,red,.16)
    for s in (-1,1):
        p.rect(s*2.8-.4,-44,.8,43,'url(#iron)',paper,.13)
        for a in range(1,11):p.rect(s*2.8-.65,-4*a-.4,1.3,.36,mesh,brass,.12)
    p.rect(-4,-44.3,8,.51,lead,paper,.14)
    p.lines([(-2.51,.4),(-3.59,.4),(-3.59,-43)],jade,.19,'0.32 0.21')
    p.line(-2.25,0,2.25,0,gold,.2)
    # 院舍和密窖
    for x,y,w,h in [(-57,-21,15,6),(-40,-29,18,5.6),(-22,-39,17,4.7),(-4,-39,1,3.6),(3,-37,10,5.2),(5,-30,21,8)]:
        p.rect(x,y,w,h,'url(#iron)',fog,.16)
        cnt=max(1,int(w/3.73));a=w/cnt
        for i in range(cnt):
            arch(p,x+a*i+.2,y+.4,a-.4,h-1,lead,pitch,.14)
            if h<5:p.rect(x+a*i+.5,y+.83,max(.05,a-1),.72,mesh,fog,.07)
    p.rect(-23,-41,19,11,'url(#wave)','none',0,.52)
    p.line(-23,-30,-3.3,-30,teal,.16,'.55 .43')
    truss(p,-29,-28.5,18,-29.5,.8,teal)
    wheel(p,5.8,-27.7,2.92,teal)
    p.lines([(27,-22),(27,-26),(17,-26),(17,-32),(8,-32),(8,-44),(6,-46),(6,-55)],teal,.32)
    p.lines([(-13,-38),(-13,-49),(-17,-54),(-17,-65),(-13,-70)],teal,.41)
    for i in range(3):
        x=20+i*2.1;p.rect(x,-30,.34,6,mesh,teal,.08)
    wheel(p,26,-22.9,1.95)
def foundry(p):
    for x in (27,42,60,73):
        tower(p,x,-20 if x<52 else -13,3.2,19 if x<52 else 12)
    truss(p,26,0,75,0,2.2)
    for x in (27,42):
        p.lines([(x,-9),(x+6,-2),(x+12,-8)],fog,.35)
    truss(p,14,0,26,0,1.2,gold)
    p.lines([(26,0),(26,12)],red,.18,'.8 .4')
    p.path('M14 0 A12 12 0 0 0 26 12','none',red,.13,'.6 .4')
    truss(p,14,-4,26,-4,.61,teal)
    wheel(p,26,0,.96)
    for j in range(2):tower(p,45+3*j,0,2,10.2,paper)
    for a in (0,1):truss(p,46+a*2,6,30,15,1.3,fog)
    truss(p,30,15,58,15,1.32,paper)
    truss(p,19,15,36,15,1.35,gold)
    p.begin('transform="rotate(-40 30 15)" opacity=".55"')
    truss(p,19,15,36,15,1.35,brass);p.rect(34,12,2,2,mesh,gold,.13)
    p.end()
    wheel(p,30,15,.83)
    chain(p,54,11.1,13.64,.52)
    bell(p,54,3,6.7,8.16)
    p.rect(62,0,10,7,'url(#iron)',paper,.15)
    for x in (63,66.4):
        arch(p,x,.7,3.2,4,paper,ink)
        p.rect(x+.3,1,2.62,1.2,rust,gold,.1)
        p.rect(x+.5,7,1.6,5.5,lead,paper,.13)
    p.path('M70 7 L75 2 L75 0 H77 V6 L71 14 Z',mesh,fog,.16)
    for x in [34,38,49,59,72]:
        chain(p,x,-6.6,-2.32,.38,fog)
    truss(p,32,-10,66,-7,1.05,fog)
    p.lines([(66,-7),(23,-46)],teal,.16)
    p.lines([(66,-7.6),(23,-46.6)],teal,.14)
    for t in (.2,.65):
        x=66-43*t;y=-7-39*t
        p.line(x,y,x,y-3,teal,.13);p.rect(x-.9,y-4,1.8,1,lead,teal,.15)
    truss(p,27.5,-50,75.5,-2,1.04,brass)
    p.line(27.5,-49.5,75.5,-1.5,paper,.2)
    wheel(p,75.5,-2,1.6)
    p.lines([(78,3),(82,9),(87,9)],lead,.25)
    p.begin('transform="rotate(45 49 -28.5)"')
    p.rect(47,-28.15,4,1.65,lead,gold,.14)
    for x in [47.8,50.2]:wheel(p,x,-28.21,.32)
    p.end()
def under(p):
    truss(p,-20,-53,27.5,-50,1.12,fog)
    truss(p,-19,-60,25,-60,.84,fog)
    for x,r in [(-10,3.2),(0,5.44),(11,3.51)]:
        y=-59+r*.85
        p.cir(x,y,r,'url(#iron)',paper,.18)
        p.cir(x,y,r*.83,pitch,fog,.13)
        for k in [-.51,-.17,.17,.51]:
            for j in [-.28,.15,.58]:
                p.cir(x+r*k,y+j*r,.114*r,mesh,brass,.08)
        p.rect(x-r*.6,-60,1.2*r,1.63,mesh,brass,.16)
    p.lines([(0,-49),(0,-45),(4,-45),(4,-6),(5,1)],gold,.39)
    p.poly([(14,-48),(21,-48),(19,-54),(16,-54)],mesh,paper,.16)
    for y in (-61,-65,-68):
        p.line(8,y,20,y,fog,.23)
        p.line(10,y,10,y+3,lead,.36)
    p.rect(15.6,-68.4,2.8,.42,brass,paper,.13)
    for x in (15.4,18.6):p.line(x,-68,x,-80,lead,.37)
    p.lines([(50,-71),(31,-51),(75,-10),(79,-6)],teal,.33)
    p.line(31,-51,14,-51,teal,.25)
    p.lines([(-61,-86),(-61,-14),(-59,-14),(-59,-86)],paper,.13)
    for i in range(71):p.line(-61,-85+i,-59,-85+i,fog,.09)
    p.line(-60,-86,-60,-14,gold,.15,'.34 .5')
    p.path('M-60 -86 Q-49 -86 -43 -90 Q-35 -91 -28 -93 Q-14 -97 0 -99 Q3 -100 5 -95 Q6 -91 18 -90 Q26 -87 31 -81 L38 -81 L46 -77 L50 -71 L40 -71 L29 -74 L22 -78 L18 -76 Q14 -81 9 -77 L-5 -74 Q-12 -69 -20 -77 Q-27 -83 -33 -82 L-49 -79 L-60 -83 Z',pitch,fog,.18)
    for i,x in enumerate([-43,-33,-23,-12,0,11,21]):
        y=-90-6*sin((i+1)*.56)
        h=10+4*sin(i*.58)
        p.path(f'M{x} {y} q-6 {h*.66} -2 {h} l1 .34 q-3.1 {-h*.46} 1.9 {-h*.91} l.2 -.95 Z',lead,paper,.14)
        p.path(f'M{x-.1} {y+1.0} q-4 {h*.43} -2 {h*.91}','none',fog,.09)
    p.lines([(-54,-86),(-44,-91),(-28,-94),(-14,-97),(0,-99)],lead,.22)
    # 肋骨根部埋入灰阶与脊柱
    p.path('M-47 -91 Q-28 -91 -12 -94 Q7 -90 25 -86 L26 -92 Q7 -91 -12 -97 Q-26 -95 -42 -92 Z',mesh,fog,.11)
    for i,x in enumerate([-43,-33,-23,-12,0,11,21]):
        y=-90-6*sin((i+1)*.56)
        p.line(x,y+.6,x+1,-94+abs(x+13)*.18,lead,.7)
    p.line(-13,-70,-13,-75,teal,.24)
    p.lines([(25,-46),(26,-46),(27.5,-50)],fog,.2)
    wheel(p,23,-46,.75,teal)
    p.lines([(-18,-60),(-20,-66),(-10,-66),(9,-66)],lead,.3)
    p.lines([(-14,-60),(-14,-66),(-12,-66),(-12,-60)],lead,.25)
    p.line(-12,-94,-5,-94,gold,.25,'.7 .4')
    p.cir(17,-81.15,5.2,'none',teal,.16,.7)
    p.cir(17,-81.15,.36,jade)
    p.poly([(-1,-99),(-.3,-96.6),(.12,-98.3),(.88,-97.8),(1.3,-99)],brass,paper,.09)
def base(p):
    # 基岩中凿出实孔。桁架下脚钉上退阶基座，留渠洞和索架穿行。
    for x,y,z in [(27,-20,-34),(42,-20,-34),(60,-13,-23),(73,-13,-17),(-15.65,-27,-36),(15.65,-27,-36)]:
        p.poly([(x-1.75,y),(x-2.6,y-2),(x-3,y-2),(x-4,z),(x+4,z),(x+3,y-2),(x+2.6,y-2),(x+1.75,y)],mesh,fog,.16)
        p.rect(x-2.5,y-.45,5,.51,lead,paper,.1)
        for j in range(4):
            a=x-2.34+.96*j
            p.line(a,z,a+.57,y-2,lead,.075)
    for x in (-27,-18,-9,9,18,27):
        k=abs(x);sign=x/k
        p.path(f'M{x} {-54+(x+27)*.05} L{x-1.8} -67 L{x+1.5} -67 Z',mesh,lead,.12)
    p.path('M-22 -42 V-40 L-9 -40 L-8 -47 L-12 -44 H-20 L-23 -47 Z',mesh,fog,.15)
    for x in (31,39,47,55,63,71):
        y=x-77.5
        p.lines([(x-1,y-1),(x-1,y-5),(x+1.5,y-5),(x+1.5,y)],fog,.18)
        p.line(x-1,y-4,x+1.5,y-1,fog,.17)
    for i in range(4):
        x=-8-i*.63
        p.lines([(x,132),(x,114),(x-.82,112),(x-.82,81),(x+.64,80),(x+.64,55),(x-1.56,53),(x-1.56,24),(x-.83,21),(x-.83,2)],brass,.13,'',.64)
    for j in range(10):
        y=119-10*j
        if 57<=y<=79:x=-7.36
        elif y<=53:x=-9.56
        elif y>112:x=-8
        else:x=-8.82
        p.line(x+.33,y,x-2.26,y,brass,.2)
        p.line(x+.33,y-.32,x-2.26,y-.32,lead,.17)
    for x in (-46,-39,-33,-26):
        p.lines([(x,-14),(x,-24),(x+1,-26),(x+1,-31)],lead,.14)
    for x in (-56,-51,-46,-41,-36,-31,-26,-21):
        p.lines([(x,-18),(x-3,-25),(x,-35),(x-3,-46)],lead,.08,'',.45)
def art(p):
    ground(p);base(p);gallery(p);town(p);foundation(p);foundry(p);under(p);abbey(p)

def world():
    p=Page(2320,2910)
    p.title('B   /   01      ·      X Y','一座城的重量','自南望北    ·    正投影叠剖    /    东西与标高等尺    /    近层是祭坛井线，孤峰和塔脚在北侧后排')
    s=Section(p,1160,1652,8.35)
    p.rect(384,222,1552,2324,'url(#shaft)',lead)
    for a in range(-90,91,10):
        x=s.pos(a,0)[0];p.line(x,222,x,2546,lead,.75,'2 8',.58)
        p.text(x,2575,fmt(a),15,fog,'middle',en)
    for i in range(-100,171,10):
        y=s.pos(0,i)[1]
        p.line(384,y,1936,y,lead,.8,'3 6',.58)
        p.text(369,y+6,fmt(i),15,brass,'end',en)
        p.text(1951,y+6,fmt(i),15,brass,'start',en)
    p.clip('cut-box',384,222,1552,2324)
    s.begin('elevation');art(p);s.end()
    for k in (-1,1):
        x=s.pos(k*2.25,0)[0]
        p.line(x,s.pos(0,136)[1],x,1650,brass,1.1,'12 6')
    p.line(1160,s.pos(0,136)[1],1160,s.pos(0,-59)[1],gold,1.5,'26 5 3 5')
    p.arrow(1160,548,-pi/2,gold,14);p.arrow(1174,1460,pi/2,red,12)
    # 直井上升与下落、两翼滑翔、排水后的渡篮和原路长梯
    for q in [[(-30,16),(-23,16.5),(-9,12)],[(19,15),(7,11)]]:
        p.lines([s.pos(*a) for a in q],jade,1.6,'7 4')
        p.arrow(*s.pos(*q[-1]),atan2(q[-2][1]-q[-1][1],q[-1][0]-q[-2][0]),jade,10)
    p.end()
    def note(east,ty,X,Y,title,room,one,two,c=paper):
        x=2002 if east else 59
        sx=1993 if east else 316
        tx,ty0=s.pos(X,Y)
        elbow=1917 if east else 403
        if abs(ty-ty0)>82:elbow+=(-1 if east else 1)*min(99,abs(ty-ty0)*.27)
        p.lines([(sx,ty-6),(elbow,ty-6),(elbow+(-32 if east else 32),ty0),(tx,ty0)],ink,3)
        p.lines([(sx,ty-6),(elbow,ty-6),(elbow+(-32 if east else 32),ty0),(tx,ty0)],c,1.05)
        p.ring(tx,ty0,4.35,c)
        p.text(x,ty-16,room,16,c,font=en,spacing=.55)
        p.text(x,ty+18,title,26,white,font=song,bold=True,w=255)
        p.text(x,ty+51,one,17,paper,w=251);p.text(x,ty+78,two,17,paper,w=251)
    for row in [
    (0,291,-10,164,'西塔长刃','01   /   +164 H','锚入北脊的八角石包铁墩。','东塔低 6 H，刃尖不对称。'),
    (1,342,9,158,'高廊   +2','R1-10   ·   R1-11','北桁上弦标高 +152 H。','双铆平桁跨 32 H，北退 20 H。',gold),
    (0,463,0,143.3,'铅晶总槽','R1-14   /   +136 H','倒钟腹径 6.8 H，槽高 11 H。','四总管绕至西脚的冷封盲板。',gold),
    (1,542,24,128,'断轿东臂','R1-07   /   X +25','门廊以东没有路。','断缆下挂轿顶，滑梭泊于西侧。',red),
    (0,655,-2.25,123,'回井受台','R1-01   /   Z 0','南沿自北脊悬挑，侧撑 45°。','轴心留空，正对穹顶破口。'),
    (1,808,13,97,'玄武岩北脊','Z +12   /   +23 H','岩芯后退，竖井前置。','贯穿岩体的实线为背面岩纹。'),
    (0,998,0,78,'去程与归程','G12   /   136 H','坠落穿洞，升台沿同轴返回。','动盘直径 4.5 H，破洞 5.2 H。',gold),
    (1,1152,2.25,60,'三根受力链','G12   /   X 0','北侧藏链槽配合顶端分绳轮。','破顶三截断链悬在通道外。'),
    (0,1305,-30,16,'西脊风口','S04   /   +16 H','沿挑煤坡上行，东向跃出。','顺谷风抵旧堂西脊。',jade),
    (1,1354,30,15,'最高悬吊天车','G10   /   S03','塔脚过载断双锁，长臂落平。','乘龙从臂尖滑至东檐。',gold),
    (0,1448,-7,23,'北钟楼   +1','R2-24   ·   R2-26','西塔后部的制动抱瓦。','钟鸣松闸，长梯垂到破廊。'),
    (1,1496,54,9,'铸钟栈桥   0','R4-20   /   +3 H','未铭钟悬在试音坑上方。','东侧转过税关抵校阅台。'),
    (0,1584,-2.6,8.6,'秤砣堂   +1','R2-01   /   ±0 H','扁穹夹在前后错开的塔脚间。','主拱坐落在两侧渠墩上。',gold),
    (1,1637,19,0,'同高的桥座','G09   /   S02','教堂东口与西端桥枢同高。','净跨 12 H，检修床道低 4 H。',gold),
    (0,1722,-66,-14,'崖街与旧教区   0','R3-09   /   −14 H','旧茶栈在改衣阁下方。','两个门面间的裂墙通向密窖。'),
    (1,1772,57,-10,'铁桥关','R4-07   ·   R4-23','制动塔在校阅台下。','破闸后才可用斜轨和天车。'),
    (0,1854,-55,-19,'圣殓司账簿密窖','G03   /   R5-09','沿西崖采光井下到洗墨柜。','拔鞘后只剩壁镜与冷光。'),
    (1,1905,26,-23,'淹骨渠   −1','R5-19   /   −23 H','东厂回水接冷却闸。','水轮下方压力管直灌炉厂。',jade),
    (0,1989,-39,-23,'高位排烟副井','R3-23   /   −25 H','由底层鼓风井折上查烟吊笼。','主阀拔出披风后烟道结霜。',gold),
    (1,2041,48,-29.5,'煤铁斜轨','S05   /   45°','上下车止沿 X 各向外移 10.5 H。','轨长 67.88 H，直达下炉厂。',gold),
    (0,2122,-29,-29,'沉水收容院','G05   /   R5-08','吊索厅俯临中段骨龛。','药篮渡到东井，三环留在井底。',jade),
    (1,2173,0,-40,'中央配重吊井','G04   /   S01','干套筒绕开冷却水上接祭坛。','顶栅与三条防坠短锁分开操作。'),
    (0,2256,-2,-59,'下炉厂与矿索道   −2','R6-30   /   −59 H','旧蒸汽主炉和井盘同轴。','供汽管沿套筒外肋进入风琴。',gold),
    (1,2306,40,-42.6,'外崖矿骡古道','R6-06   /   Z −20 H','南坡沿山体回折，坡道不用梯。','东上铸钟坊，西回饮马槽。',jade),
    (0,2396,-60,-82,'西崖旧矿古梯','G08   /   S06','−86 H 到 −14 H，竖升 72 H。','破古岩后从书架背面穿出。',gold),
    (1,2439,17,-82,'冷窑   −3','G06   /   R7-05','龟裂铁板下 14 H 即废灰沟。','磷焰半径 5.2 H，近骨先亮。',jade),
    (0,2529,0,-99,'母晶裂谷','G07   /   −99 H','断桥在净风袋内侧。','再破矿封，古道才可反穿。')]:note(*row)
    for y,title,sub in [(720,'吊井上行  ·  136 H','返回受台'),(950,'孤峰北脊','玄武岩'),(1275,'坠落轴','Z 0')]:
        sign=1 if y==950 else -1
        p.text(1160+sign*232,y,title,22,white,'middle',song,True)
        p.text(1160+sign*232,y+32,sub,16,fog,'middle')
    p.text(394,2631,'西     W',17,gold);p.text(1930,2631,'E     东',17,gold,'end')
    p.text(1160,2631,'横轴  X   /   H                     纵轴  Y   /   H                     图面上方为高处',18,paper,'middle')
    for i in range(4):p.rect(62+83.5*i,2726,83.5,9,paper if i%2==0 else mesh,paper,.8)
    for i in (0,1,2,4):p.text(62+83.5*i,2713,str(i*10),17,paper,'middle',en)
    p.text(423,2735,'H',17,paper)
    for i,(c,t) in enumerate([(gold,'运输与承重'),(jade,'回水与通行'),(red,'停摆与断裂'),(paper,'石皮与钢骨')]):
        x=604+i*254;p.line(x,2730,x+43,2730,c,3);p.text(x+56,2737,t,19,paper)
    p.text(2258,2738,'层号标示功能，尺规标示实际高差。',18,fog,'end')
    p.foot('正投影沿 Z 叠合。锚点按原门槛标高，崖线、岩层、支座和后退尺寸为施工前提案。','C2   ×   D2     /     BELL PIT     •     01')
    p.save(SURVEY/'B01_全城垂直剖面.svg')
if __name__=='__main__':world()
